---
name: "cs-trade-check"
description: "/cs:trade-check — pressure-test a single trade idea in 60 seconds: guardrail gates (GO/HUMAN-REVIEW/BLOCK), risk-based position size (no stop, no size), and the resulting portfolio concentration. Pure arithmetic, no broker connection needed, never advice."
---

# /cs:trade-check — One Trade, All the Gates

**Command:** `/cs:trade-check <idea>` — e.g. `/cs:trade-check buy 8 TSLA at market, ~$18k account`

Runs a single trade idea through the full deterministic gauntlet WITHOUT touching any
brokerage — pure local arithmetic. This is the standalone version of what the MCP
server's `preview_order` enforces.

## Inputs Collected (asked one at a time if missing)

1. Account equity and settled cash
2. Symbol, side, quantity (or "size it for me"), limit price or current mark
3. **Stop price** — required for sizing; "no stop" → the sizer refuses by design
4. Existing position value in the symbol
5. Day-trade count over the last 5 sessions + whether this is a day trade
6. Live account or paper

## What Runs

```bash
python3 scripts/trade_guardrail_checker.py --equity ... --symbol ... --side ... \
    --quantity ... --price ... --position-value ... --day-trades-5d ... [--live-account]
python3 scripts/position_sizer.py --equity ... --entry ... --stop ... \
    [--win-rate ... --win-loss-ratio ...]
python3 scripts/portfolio_risk_analyzer.py --positions positions.json   # if positions provided
```

## Output Digest

- **Verdict:** GO / HUMAN-REVIEW / BLOCK with every failed gate named (G1-G6, S1-S4)
- **Right-sized quantity:** min(fixed-fractional, half-Kelly, concentration cap) with the
  binding constraint identified and max-loss-at-stop in dollars and % of equity
- **Post-trade concentration:** top-1 weight, HHI, effective position count, new flags
- **Next step:** if the user wants to execute, route to `/cs:robinhood` for the
  supervised preview → approve → place flow. This command never executes anything.

## Worked Example

See `assets/example_trade_check.md` — a flawed idea (8 TSLA at market, day-trade #3,
sub-$25k margin equity) caught by four independent gates and resized to a defensible
order.
