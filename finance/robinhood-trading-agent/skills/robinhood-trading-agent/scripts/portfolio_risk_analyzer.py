#!/usr/bin/env python3
"""portfolio_risk_analyzer.py — Concentration and exposure analysis for a Robinhood portfolio.

Takes a positions JSON (see assets/sample_positions.json — the shape `get_positions` returns,
or hand-written) and reports the things a self-directed account most often gets wrong:

  - Position weights + top-1 / top-3 concentration
  - Herfindahl-Hirschman Index (HHI) of position weights (>0.25 = concentrated by the
    DOJ/FTC merger-screen convention, applied here to portfolio weights)
  - Effective number of positions (1/HHI) — 10 tickers can behave like 2
  - Sector concentration (when a `sector` field is present)
  - Cash buffer %, unrealized P/L per position
  - Flags: any position > max_position_pct, HHI over threshold, cash under floor,
    single-sector dominance

Verdict: DIVERSIFIED / CONCENTRATED / HIGH-CONCENTRATION — a description of structure,
not investment advice.

Input shape (list or {"positions": [...], "cash": N}):
  [{"symbol": "AAPL", "quantity": 10, "mark": 200.0, "avg_cost": 150.0, "sector": "tech"}, ...]

NO LLM CALLS. Pure arithmetic.

Usage:
    python portfolio_risk_analyzer.py --positions positions.json
    python portfolio_risk_analyzer.py --sample
    python portfolio_risk_analyzer.py --sample --output-format json
"""

import argparse
import json
import sys
from typing import Any, Dict, List

SAMPLE = {
    "cash": 1800.0,
    "positions": [
        {"symbol": "NVDA", "quantity": 30, "mark": 172.0, "avg_cost": 118.0, "sector": "tech"},
        {"symbol": "AAPL", "quantity": 12, "mark": 205.0, "avg_cost": 176.0, "sector": "tech"},
        {"symbol": "TSLA", "quantity": 6, "mark": 248.0, "avg_cost": 291.0, "sector": "auto"},
        {"symbol": "JPM", "quantity": 4, "mark": 262.0, "avg_cost": 231.0, "sector": "financials"},
        {"symbol": "BTC-USD", "quantity": 0.05, "mark": 96000.0, "avg_cost": 61000.0,
         "sector": "crypto"},
    ],
}


def analyze(cash: float, positions: List[Dict[str, Any]], max_position_pct: float = 15.0,
            hhi_threshold: float = 0.25, min_cash_pct: float = 5.0) -> Dict[str, Any]:
    rows = []
    for p in positions:
        mark = float(p.get("mark") or p.get("price") or 0)
        qty = float(p.get("quantity") or p.get("qty") or 0)
        value = qty * mark
        cost = qty * float(p.get("avg_cost") or mark)
        rows.append({"symbol": str(p["symbol"]).upper(), "value": value,
                     "unrealized_pl": value - cost,
                     "unrealized_pl_pct": (100.0 * (value - cost) / cost) if cost else 0.0,
                     "sector": str(p.get("sector", "unclassified")).lower()})
    invested = sum(r["value"] for r in rows)
    equity = invested + cash
    if equity <= 0:
        raise ValueError("portfolio has no value — nothing to analyze")

    for r in rows:
        r["weight_pct"] = 100.0 * r["value"] / equity
    rows.sort(key=lambda r: -r["value"])

    weights = [r["value"] / invested for r in rows] if invested else []
    hhi = sum(w * w for w in weights)
    effective_n = (1.0 / hhi) if hhi else 0.0
    cash_pct = 100.0 * cash / equity
    top1 = rows[0]["weight_pct"] if rows else 0.0
    top3 = sum(r["weight_pct"] for r in rows[:3])

    sectors: Dict[str, float] = {}
    for r in rows:
        sectors[r["sector"]] = sectors.get(r["sector"], 0.0) + r["weight_pct"]
    top_sector = max(sectors.items(), key=lambda kv: kv[1]) if sectors else ("n/a", 0.0)

    flags: List[str] = []
    for r in rows:
        if r["weight_pct"] > max_position_pct:
            flags.append(f"{r['symbol']} is {r['weight_pct']:.1f}% of equity "
                         f"(cap {max_position_pct}%)")
    if hhi > hhi_threshold:
        flags.append(f"HHI {hhi:.3f} exceeds {hhi_threshold} — portfolio behaves like "
                     f"~{effective_n:.1f} positions")
    if cash_pct < min_cash_pct:
        flags.append(f"cash buffer {cash_pct:.1f}% is under the {min_cash_pct}% floor")
    if top_sector[1] > 50.0:
        flags.append(f"sector '{top_sector[0]}' is {top_sector[1]:.1f}% of equity")

    verdict = ("HIGH-CONCENTRATION" if top1 > 2 * max_position_pct or hhi > 2 * hhi_threshold
               else "CONCENTRATED" if flags else "DIVERSIFIED")

    return {
        "verdict": verdict,
        "equity": round(equity, 2),
        "cash": round(cash, 2),
        "cash_pct": round(cash_pct, 2),
        "position_count": len(rows),
        "effective_position_count": round(effective_n, 2),
        "hhi": round(hhi, 4),
        "top1_weight_pct": round(top1, 2),
        "top3_weight_pct": round(top3, 2),
        "sector_weights_pct": {k: round(v, 2) for k, v in
                               sorted(sectors.items(), key=lambda kv: -kv[1])},
        "positions": [{**r, "value": round(r["value"], 2),
                       "weight_pct": round(r["weight_pct"], 2),
                       "unrealized_pl": round(r["unrealized_pl"], 2),
                       "unrealized_pl_pct": round(r["unrealized_pl_pct"], 2)} for r in rows],
        "flags": flags,
        "note": ("Structural description, not investment advice. A concentrated book is a "
                 "choice — the analyzer's job is to make sure it is a CONSCIOUS one."),
    }


def render_human(r: Dict[str, Any]) -> str:
    lines = [f"VERDICT: {r['verdict']}",
             f"Equity {r['equity']:,.2f} | cash {r['cash_pct']}% | "
             f"{r['position_count']} positions (effective {r['effective_position_count']}) | "
             f"HHI {r['hhi']}",
             f"Top-1 {r['top1_weight_pct']}% | top-3 {r['top3_weight_pct']}%", "", "Positions:"]
    for p in r["positions"]:
        lines.append(f"  {p['symbol']:<8} {p['weight_pct']:>6.2f}%  value {p['value']:>12,.2f}  "
                     f"P/L {p['unrealized_pl']:>+10,.2f} ({p['unrealized_pl_pct']:+.1f}%)  "
                     f"[{p['sector']}]")
    lines.append("")
    lines.append("Sectors: " + ", ".join(f"{k} {v}%" for k, v in r["sector_weights_pct"].items()))
    if r["flags"]:
        lines.append("\nFlags:")
        lines.extend(f"  ⚠ {f}" for f in r["flags"])
    lines.extend(["", r["note"]])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Portfolio concentration & exposure analyzer")
    parser.add_argument("--positions", help="path to positions JSON "
                        "(list, or {'positions': [...], 'cash': N})")
    parser.add_argument("--cash", type=float, default=None,
                        help="settled cash $ (overrides file value)")
    parser.add_argument("--max-position-pct", type=float, default=15.0)
    parser.add_argument("--hhi-threshold", type=float, default=0.25)
    parser.add_argument("--min-cash-pct", type=float, default=5.0)
    parser.add_argument("--sample", action="store_true", help="run the bundled sample portfolio")
    parser.add_argument("--output-format", choices=["human", "json"], default="human")
    args = parser.parse_args()

    if args.sample:
        data: Any = SAMPLE
    else:
        if not args.positions:
            parser.error("--positions is required (or use --sample)")
        with open(args.positions, "r", encoding="utf-8") as fh:
            data = json.load(fh)

    if isinstance(data, list):
        positions, cash = data, args.cash or 0.0
    else:
        positions = data.get("positions", [])
        cash = args.cash if args.cash is not None else float(data.get("cash", 0.0))

    try:
        result = analyze(cash, positions, args.max_position_pct, args.hhi_threshold,
                         args.min_cash_pct)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.output_format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_human(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
