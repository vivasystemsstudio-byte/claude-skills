# Robinhood Trading Agent — MCP Server + Risk Toolkit

A Claude Code plugin that turns Claude into a **supervised** trading assistant for
Robinhood: a dependency-free MCP stdio server (paper trading by default, official
Robinhood Crypto API and unofficial equities backends opt-in) plus three stdlib risk
tools. The safety architecture makes unattended trading structurally impossible: every
order needs a previewed confirm-token **and** explicit human approval, live backends are
double-gated behind `ROBINHOOD_MCP_LIVE=1`, and a persisted kill switch halts everything.

## Quick Start

```bash
# verify the server — offline, zero pip installs
python3 skills/robinhood-trading-agent/scripts/robinhood_mcp_server.py --selftest

# register in .mcp.json (paper backend)
{"mcpServers": {"robinhood": {"command": "python3",
  "args": ["<ABS_PATH>/robinhood_mcp_server.py", "--backend", "paper"]}}}
```

Then talk to it: `get_account`, `get_positions`, `get_quote`, `preview_order` →
(human approves) → `place_order`, `kill_switch`, and more — 10 MCP tools total.

## What's Inside

| Component | What it does |
|---|---|
| `scripts/robinhood_mcp_server.py` | Pure-stdlib MCP server (JSON-RPC 2.0/stdio). 3 backends: `paper` (default), `robinhood-crypto` (official API, lazy `pynacl`), `robin-stocks` (unofficial equities, lazy import, TOS risk documented) |
| `scripts/trade_guardrail_checker.py` | Pre-trade gates → GO/HUMAN-REVIEW/BLOCK (order %, concentration, cash, PDT, caps, allow/blocklists) |
| `scripts/position_sizer.py` | Fixed-fractional + half-Kelly + concentration cap — smallest wins; refuses without a stop |
| `scripts/portfolio_risk_analyzer.py` | HHI, effective position count, sector weights, concentration flags |
| `references/` (4 docs) | API landscape & TOS reality, MCP trading-server design, position-sizing canon, agent trading safety rules |
| `assets/` (4 files) | `.mcp.json` templates, annotated guardrails config, sample positions, worked example |
| `agents/cs-robinhood-trader.md` | The supervised-operator persona |
| `commands/` | `/cs:robinhood` (full session), `/cs:trade-check` (one idea, all gates, no broker) |

## Hard Rules

1. Dry-run (paper) by default — going live is a deliberate multi-step act
2. No order without a preview the human approved (HMAC confirm-token binds exact fields)
3. Live placement refused without `ROBINHOOD_MCP_LIVE=1` set by the human
4. Guardrails only restrict; nothing in-session can loosen them
5. Unknown order state → report and stop, never retry
6. Credentials in environment variables only
7. Structure, never investment advice

## Risk Notice

Trading involves risk of loss. This is community tooling for self-directed accounts —
not a broker, adviser, or Robinhood product. The unofficial equities backend uses
Robinhood's non-public endpoints; read
`skills/robinhood-trading-agent/references/robinhood_api_landscape.md` for the
terms-of-service risk before enabling it.
