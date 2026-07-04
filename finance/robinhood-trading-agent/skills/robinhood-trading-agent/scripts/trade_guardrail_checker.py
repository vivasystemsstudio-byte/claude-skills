#!/usr/bin/env python3
"""trade_guardrail_checker.py — Pre-trade checklist → GO / HUMAN-REVIEW / BLOCK.

Runs the same deterministic gate battery the MCP server enforces, as a standalone CLI so
a proposed trade can be interrogated BEFORE anything touches a brokerage — in chat, in CI,
or in a journal workflow. A trade must clear every hard gate; soft findings route to a
named human, never to silence.

Hard gates (any failure → BLOCK):
  G1  order notional ≤ max_order_pct_of_equity        (default 5% of equity)
  G2  resulting position ≤ max_position_pct_of_equity (default 15% of equity)
  G3  buys fully covered by settled cash               (no margin assumptions)
  G4  symbol clears blocklist / allowlist
  G5  daily order count below max_daily_orders         (default 10)
  G6  PDT: if margin equity < $25,000 and this would be the 4th day trade in 5
      sessions → hard block (FINRA Rule 4210 pattern-day-trader restriction)

Soft gates (any finding → HUMAN-REVIEW):
  S1  market order where limit is available (slippage exposure)
  S2  equity below the PDT threshold at all (day-trade budget awareness)
  S3  order placed against a stale/absent quote
  S4  live-account flag set (live trades ALWAYS require a human, even when clean)

NO LLM CALLS. Pure threshold logic.

Usage:
    python trade_guardrail_checker.py --equity 40000 --cash 12000 --symbol AAPL \
        --side buy --quantity 5 --price 200 --position-value 1500
    python trade_guardrail_checker.py --sample
    python trade_guardrail_checker.py --sample --output-format json
"""

import argparse
import json
import sys
from typing import Any, Dict, List

DEFAULTS = {
    "max_order_pct_of_equity": 5.0,
    "max_position_pct_of_equity": 15.0,
    "max_daily_orders": 10,
    "pdt_equity_threshold": 25000.0,
}


def check_trade(equity: float, cash: float, symbol: str, side: str, quantity: float,
                price: float, position_value: float = 0.0, orders_today: int = 0,
                day_trades_5d: int = 0, is_day_trade: bool = False,
                order_type: str = "limit", quote_is_stale: bool = False,
                live_account: bool = False, allowlist: List[str] = None,
                blocklist: List[str] = None, config: Dict[str, float] = None) -> Dict[str, Any]:
    cfg = dict(DEFAULTS)
    cfg.update(config or {})
    symbol = symbol.upper()
    notional = quantity * price
    blocks: List[str] = []
    reviews: List[str] = []

    if notional <= 0:
        blocks.append("G1: order notional is zero — quantity and price must both be positive")
    elif equity > 0:
        order_pct = 100.0 * notional / equity
        if order_pct > cfg["max_order_pct_of_equity"]:
            blocks.append(f"G1: order is {order_pct:.1f}% of equity "
                          f"(max {cfg['max_order_pct_of_equity']}%) — size down or split")
        if side == "buy":
            post_pct = 100.0 * (position_value + notional) / equity
            if post_pct > cfg["max_position_pct_of_equity"]:
                blocks.append(f"G2: resulting {symbol} position would be {post_pct:.1f}% of "
                              f"equity (max {cfg['max_position_pct_of_equity']}%) — "
                              "concentration risk")
    if side == "buy" and notional > cash:
        blocks.append(f"G3: insufficient settled cash (need {notional:,.2f}, have {cash:,.2f})")
    if blocklist and symbol in [s.upper() for s in blocklist]:
        blocks.append(f"G4: {symbol} is on the blocklist")
    if allowlist and symbol not in [s.upper() for s in allowlist]:
        blocks.append(f"G4: {symbol} is not on the allowlist")
    if orders_today >= cfg["max_daily_orders"]:
        blocks.append(f"G5: daily order cap reached ({cfg['max_daily_orders']}) — "
                      "overtrading circuit breaker")
    below_pdt = 0 < equity < cfg["pdt_equity_threshold"]
    if below_pdt and is_day_trade and day_trades_5d >= 3:
        blocks.append(f"G6: 4th day trade in 5 sessions with equity below "
                      f"${cfg['pdt_equity_threshold']:,.0f} — FINRA pattern-day-trader "
                      "restriction (margin accounts)")

    if order_type == "market":
        reviews.append("S1: market order — prefer a limit; slippage is unbounded on thin books")
    if below_pdt:
        reviews.append(f"S2: equity below ${cfg['pdt_equity_threshold']:,.0f} — "
                       f"day-trade budget is limited ({day_trades_5d}/3 used in last 5 sessions)")
    if quote_is_stale:
        reviews.append("S3: quote is stale or absent — refresh before sizing against it")
    if live_account:
        reviews.append("S4: LIVE account — this checker never green-lights live execution; "
                       "a human must approve the specific order")

    verdict = "BLOCK" if blocks else ("HUMAN-REVIEW" if reviews else "GO")
    return {
        "verdict": verdict,
        "order": {"symbol": symbol, "side": side, "quantity": quantity, "price": price,
                  "notional": round(notional, 2), "order_type": order_type},
        "hard_blocks": blocks,
        "human_review": reviews,
        "note": ("GO means the mechanical gates pass. It is not investment advice, and for a "
                 "live account it is still not an execution approval — S4 applies."),
    }


def render_human(result: Dict[str, Any]) -> str:
    lines = [f"VERDICT: {result['verdict']}",
             f"Order: {result['order']['side']} {result['order']['quantity']} "
             f"{result['order']['symbol']} @ {result['order']['price']} "
             f"({result['order']['order_type']}, notional {result['order']['notional']:,.2f})", ""]
    if result["hard_blocks"]:
        lines.append("Hard blocks:")
        lines.extend(f"  ✗ {b}" for b in result["hard_blocks"])
    if result["human_review"]:
        lines.append("Human review:")
        lines.extend(f"  ⚠ {r}" for r in result["human_review"])
    if not result["hard_blocks"] and not result["human_review"]:
        lines.append("  ✓ all gates clear")
    lines.extend(["", result["note"]])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-trade guardrail checker → GO/HUMAN-REVIEW/BLOCK")
    parser.add_argument("--equity", type=float, help="total account equity ($)")
    parser.add_argument("--cash", type=float, default=0.0, help="settled cash ($)")
    parser.add_argument("--symbol", help="ticker / crypto pair")
    parser.add_argument("--side", choices=["buy", "sell"], default="buy")
    parser.add_argument("--quantity", type=float, default=0.0)
    parser.add_argument("--price", type=float, default=0.0, help="limit price or current mark")
    parser.add_argument("--position-value", type=float, default=0.0,
                        help="current $ value already held in this symbol")
    parser.add_argument("--orders-today", type=int, default=0)
    parser.add_argument("--day-trades-5d", type=int, default=0,
                        help="day trades in the last 5 sessions")
    parser.add_argument("--is-day-trade", action="store_true",
                        help="this order would open+close (or close a same-day open)")
    parser.add_argument("--order-type", choices=["limit", "market"], default="limit")
    parser.add_argument("--quote-stale", action="store_true")
    parser.add_argument("--live-account", action="store_true")
    parser.add_argument("--allowlist", default="", help="comma-separated symbols")
    parser.add_argument("--blocklist", default="", help="comma-separated symbols")
    parser.add_argument("--config", help="path to guardrails JSON overriding defaults")
    parser.add_argument("--sample", action="store_true", help="run a worked example")
    parser.add_argument("--output-format", choices=["human", "json"], default="human")
    args = parser.parse_args()

    if args.sample:
        result = check_trade(equity=18000, cash=2500, symbol="TSLA", side="buy", quantity=8,
                             price=250, position_value=1200, orders_today=2, day_trades_5d=2,
                             is_day_trade=True, order_type="market", live_account=True)
    else:
        if not args.symbol or args.equity is None:
            parser.error("--equity and --symbol are required (or use --sample)")
        config = None
        if args.config:
            with open(args.config, "r", encoding="utf-8") as fh:
                config = json.load(fh)
        result = check_trade(
            equity=args.equity, cash=args.cash, symbol=args.symbol, side=args.side,
            quantity=args.quantity, price=args.price, position_value=args.position_value,
            orders_today=args.orders_today, day_trades_5d=args.day_trades_5d,
            is_day_trade=args.is_day_trade, order_type=args.order_type,
            quote_is_stale=args.quote_stale, live_account=args.live_account,
            allowlist=[s for s in args.allowlist.split(",") if s.strip()],
            blocklist=[s for s in args.blocklist.split(",") if s.strip()], config=config)

    if args.output_format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_human(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
