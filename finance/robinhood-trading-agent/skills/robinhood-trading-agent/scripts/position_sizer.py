#!/usr/bin/env python3
"""position_sizer.py — Risk-based position sizing: fixed-fractional, stop-anchored, Kelly-capped.

Answers the only sizing question that matters: "how many shares/units can I buy so that if my
stop is hit, I lose no more than X% of the account?" — then caps the answer against a Kelly
estimate and a max-position concentration limit, and takes the SMALLEST of the three.

Method (deterministic):
  1. Fixed-fractional (Van Tharp): risk_budget = equity × risk_pct (default 1%).
     qty_risk = risk_budget / (entry − stop).  Requires a real stop — refuses without one.
  2. Kelly cap (optional, needs win_rate + win_loss_ratio): f* = W − (1−W)/R.
     Uses HALF-Kelly (full Kelly overbets under parameter error — Thorp's practice).
     qty_kelly = (equity × half_kelly) / entry.  Negative Kelly → edge is negative → size 0.
  3. Concentration cap: qty_cap = (equity × max_position_pct) / entry (default 15%).

Final size = floor to lot of min(qty_risk, qty_kelly, qty_cap). Also reports risk-of-ruin
inputs so the human sees WHY the number is what it is.

NO LLM CALLS. Pure arithmetic.

Usage:
    python position_sizer.py --equity 40000 --entry 200 --stop 188
    python position_sizer.py --equity 40000 --entry 200 --stop 188 --win-rate 0.45 --win-loss-ratio 2.0
    python position_sizer.py --sample
    python position_sizer.py --sample --output-format json
"""

import argparse
import json
import math
import sys
from typing import Any, Dict, Optional


def size_position(equity: float, entry: float, stop: float, risk_pct: float = 1.0,
                  max_position_pct: float = 15.0, win_rate: Optional[float] = None,
                  win_loss_ratio: Optional[float] = None,
                  fractional: bool = False) -> Dict[str, Any]:
    if equity <= 0 or entry <= 0:
        raise ValueError("equity and entry must be positive")
    if stop <= 0 or stop >= entry:
        raise ValueError("stop must be positive and below entry (long-side sizing) — "
                         "no stop means no position size; that is the discipline")

    risk_per_unit = entry - stop
    risk_budget = equity * risk_pct / 100.0
    qty_risk = risk_budget / risk_per_unit

    qty_cap = (equity * max_position_pct / 100.0) / entry

    kelly: Dict[str, Any] = {"applied": False}
    qty_kelly = math.inf
    if win_rate is not None and win_loss_ratio is not None:
        if not 0 < win_rate < 1 or win_loss_ratio <= 0:
            raise ValueError("win_rate must be in (0,1) and win_loss_ratio > 0")
        f_star = win_rate - (1 - win_rate) / win_loss_ratio
        half = max(0.0, f_star / 2.0)
        qty_kelly = (equity * half) / entry
        kelly = {"applied": True, "full_kelly_fraction": round(f_star, 4),
                 "half_kelly_fraction": round(half, 4),
                 "note": ("edge is NEGATIVE — Kelly says the correct size is zero"
                          if f_star <= 0 else
                          "half-Kelly used deliberately; full Kelly overbets under estimate error")}

    raw = min(qty_risk, qty_kelly, qty_cap)
    qty = round(raw, 6) if fractional else float(math.floor(raw))
    binding = {qty_risk: "fixed-fractional risk budget", qty_cap: "max-position concentration cap",
               qty_kelly: "half-Kelly edge cap"}[min(qty_risk, qty_kelly, qty_cap)]

    notional = qty * entry
    max_loss = qty * risk_per_unit
    return {
        "inputs": {"equity": equity, "entry": entry, "stop": stop, "risk_pct": risk_pct,
                   "max_position_pct": max_position_pct},
        "candidates": {
            "qty_fixed_fractional": round(qty_risk, 4),
            "qty_concentration_cap": round(qty_cap, 4),
            "qty_half_kelly": None if qty_kelly is math.inf else round(qty_kelly, 4)},
        "kelly": kelly,
        "recommended_quantity": qty,
        "binding_constraint": binding,
        "notional": round(notional, 2),
        "notional_pct_of_equity": round(100.0 * notional / equity, 2),
        "max_loss_at_stop": round(max_loss, 2),
        "max_loss_pct_of_equity": round(100.0 * max_loss / equity, 3),
        "note": ("Size is an output of risk, not conviction. If the number feels too small, "
                 "the stop is too wide or the account is too small for the idea — do not "
                 "widen the risk budget to fix that."),
    }


def render_human(r: Dict[str, Any]) -> str:
    lines = [
        f"RECOMMENDED SIZE: {r['recommended_quantity']:g} units "
        f"(binding: {r['binding_constraint']})",
        f"  entry {r['inputs']['entry']} | stop {r['inputs']['stop']} | "
        f"equity {r['inputs']['equity']:,.0f}",
        f"  notional {r['notional']:,.2f} ({r['notional_pct_of_equity']}% of equity)",
        f"  max loss at stop {r['max_loss_at_stop']:,.2f} "
        f"({r['max_loss_pct_of_equity']}% of equity)",
        "",
        "Candidates (smallest wins):",
        f"  fixed-fractional : {r['candidates']['qty_fixed_fractional']:g}",
        f"  concentration cap: {r['candidates']['qty_concentration_cap']:g}",
    ]
    if r["candidates"]["qty_half_kelly"] is not None:
        lines.append(f"  half-Kelly       : {r['candidates']['qty_half_kelly']:g}  "
                     f"(f*={r['kelly']['full_kelly_fraction']})")
        lines.append(f"  kelly note: {r['kelly']['note']}")
    lines.extend(["", r["note"]])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Risk-based position sizing (fixed-fractional + Kelly cap + concentration cap)")
    parser.add_argument("--equity", type=float, help="account equity ($)")
    parser.add_argument("--entry", type=float, help="entry price")
    parser.add_argument("--stop", type=float, help="stop-loss price (required — no stop, no size)")
    parser.add_argument("--risk-pct", type=float, default=1.0,
                        help="account %% risked if the stop is hit (default 1.0)")
    parser.add_argument("--max-position-pct", type=float, default=15.0,
                        help="max position as %% of equity (default 15)")
    parser.add_argument("--win-rate", type=float, help="historical win rate 0-1 (enables Kelly cap)")
    parser.add_argument("--win-loss-ratio", type=float, help="avg win / avg loss (enables Kelly cap)")
    parser.add_argument("--fractional", action="store_true",
                        help="allow fractional units (crypto / fractional shares)")
    parser.add_argument("--sample", action="store_true", help="run a worked example")
    parser.add_argument("--output-format", choices=["human", "json"], default="human")
    args = parser.parse_args()

    if args.sample:
        result = size_position(equity=40000, entry=200.0, stop=188.0, risk_pct=1.0,
                               win_rate=0.45, win_loss_ratio=2.0)
    else:
        if args.equity is None or args.entry is None or args.stop is None:
            parser.error("--equity, --entry and --stop are required (or use --sample)")
        try:
            result = size_position(args.equity, args.entry, args.stop, args.risk_pct,
                                   args.max_position_pct, args.win_rate, args.win_loss_ratio,
                                   args.fractional)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    if args.output_format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_human(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
