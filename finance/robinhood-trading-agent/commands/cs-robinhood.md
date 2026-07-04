---
name: "cs-robinhood"
description: "/cs:robinhood — supervised Robinhood trading session. Sets up or connects to the robinhood-trading-agent MCP server (paper backend by default), walks the 6 forcing questions on any trade idea, runs deterministic guardrails and risk-based sizing, and executes only the preview → human-approval → confirm-token path. Never auto-trades, never advises."
---

# /cs:robinhood — Supervised Trading Session

**Command:** `/cs:robinhood`

Puts the `cs-robinhood-trader` persona in charge of a trading workflow against the
`robinhood-trading-agent` MCP server.

## When to Run

- "Connect Claude to my Robinhood account" / "set up the Robinhood MCP server"
- "Paper trade this strategy" / "rehearse this before I do it live"
- "Check this order" / "how much should I buy" / "place this order" (supervised)
- "How concentrated is my portfolio?"

## When NOT to Run

- You want an autotrader or unattended execution. This command's whole design is that it
  cannot do that.
- You want a buy/sell recommendation. The tools gate and size; they do not advise.
- Corporate financial analysis → `/cs:finance` skills (financial-analyst).

## What Happens

1. **Session state check** — `get_guardrails` (backend, live gate, kill switch, order
   count). First run: verify with `robinhood_mcp_server.py --selftest`, register from
   `assets/mcp_config_template.json`, paper backend.
2. **For any trade idea** — the 6 forcing questions, one at a time (stop, order % of
   equity, day-trade count, limit-vs-market, paper rehearsal, adverse-fill plan), each
   with a recommended answer.
3. **Deterministic gates** — `trade_guardrail_checker.py` (GO/HUMAN-REVIEW/BLOCK) and
   `position_sizer.py` (fixed-fractional ∧ half-Kelly ∧ concentration cap — smallest wins).
4. **Execution, only on the supervised path** — `preview_order` → full preview shown to
   you → your explicit approval → `place_order` with the confirm token. Live backends
   additionally require `ROBINHOOD_MCP_LIVE=1` that you set yourself, after the
   pre-flight checklist in `references/agent_trading_safety.md`.
5. **Post-fill** — `portfolio_risk_analyzer.py` re-run; new concentration flags surfaced.

## Guarantees

- BLOCK verdicts are final for that order shape — the agent helps restructure, never
  argues the gate down.
- No order without a human-approved preview. No live order without the env gate.
- `kill_switch` is always one call away and persists until you release it.
