---
name: robinhood-trading-agent
description: "Runs a supervised MCP trading agent for Robinhood with a hard human-in-the-loop safety architecture. Use when the user says 'trade on Robinhood', 'Robinhood MCP', 'connect Claude to a brokerage', 'place/preview an order', 'paper trade this strategy', 'size this position', 'check portfolio concentration', or wants an agent that can read accounts, preview orders, and — only with explicit human confirmation — execute them. Ships a dependency-free MCP stdio server (paper backend by default; official Robinhood Crypto API and unofficial robin_stocks equities backends opt-in), a pre-trade guardrail checker (GO/HUMAN-REVIEW/BLOCK), a risk-based position sizer (fixed-fractional + half-Kelly + concentration cap), and a portfolio concentration analyzer (HHI, effective positions, sector weights). Hard rules: dry-run by default, every order needs a preview confirm-token plus human approval, live trading double-gated behind ROBINHOOD_MCP_LIVE=1, kill switch always available, never investment advice."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "MCP server skill — pure-stdlib JSON-RPC/stdio protocol implementation + deterministic risk tools"
  distinct_from: "finance/financial-analyst (corporate statements/DCF), finance/saas-metrics-coach (SaaS KPIs), engineering mcp tooling (generic server scaffolding — this one ships a working domain server)"
---

# Robinhood Trading Agent — MCP Server + Risk Toolkit

> **Portability:** The MCP server and all three analysis tools are pure Python stdlib —
> `--help`, `--selftest`, `--sample`, and the entire paper-trading backend run with zero
> pip installs. Live backends lazy-import their one dependency each (`pynacl` for the
> official crypto API, `robin_stocks` for unofficial equities) and are never required.

This skill turns Claude into a **supervised** trading assistant for a Robinhood account:
it can read positions, fetch quotes, pressure-test a trade idea with deterministic
guardrails, size it against a risk budget, and — after a human sees the preview and
approves — place the order through an MCP server. The architecture makes the unsupervised
path structurally impossible, not merely discouraged.

## What this is NOT

- **Not investment advice.** Every script output describes mechanics (budgets, caps,
  regulatory constraints), never whether a trade is a good idea.
- **Not an autotrader.** There is no configuration in which the agent originates and
  completes a live order alone. If that is what you want, this skill is the wrong
  choice on purpose.
- **Not a Robinhood affiliation.** Community-built. The official API covers crypto only;
  the equities path uses unofficial endpoints with real terms-of-service risk — read
  [`references/robinhood_api_landscape.md`](references/robinhood_api_landscape.md) before
  enabling it.

## Architecture

```
Claude (agent)
   │  MCP (JSON-RPC 2.0 over stdio)
   ▼
robinhood_mcp_server.py ──── guardrails (always on) ── kill switch (persisted)
   │
   ├── paper backend (DEFAULT — local simulator, stdlib, no credentials)
   ├── robinhood-crypto (official API: api key + Ed25519, pynacl, opt-in)
   └── robin-stocks (unofficial equities, opt-in, TOS-gray — documented)
```

**The order lifecycle (non-negotiable):**

1. `preview_order` — dry-runs the order through every guardrail. If not BLOCKed, mints a
   `confirm_token` (HMAC over the exact order fields, 15-min TTL).
2. **Human sees the preview and approves.** The agent must show it — the token is proof
   a preview existed, and any field drift invalidates it.
3. `place_order` — verifies the token, re-runs guardrails, and (live backends) refuses
   unless the human set `ROBINHOOD_MCP_LIVE=1` in the server environment.
4. `kill_switch` — halts all placement, survives restarts, released only by explicit call.

## Setup

```bash
# 1. Verify the server (offline, no deps)
python3 scripts/robinhood_mcp_server.py --selftest        # 7 checks, must all PASS

# 2. Register it (paper mode) — copy from assets/mcp_config_template.json into .mcp.json
{"mcpServers": {"robinhood": {"command": "python3",
  "args": ["<ABS_PATH>/robinhood_mcp_server.py", "--backend", "paper"]}}}

# 3. (Optional) tighten guardrails
cp assets/guardrails_config_template.json guardrails.json  # edit, then add --guardrails

# 4. (Later, deliberately) go live — see references/agent_trading_safety.md pre-flight
#    checklist FIRST. Credentials via env vars only. ROBINHOOD_MCP_LIVE=1 per session.
```

MCP tools exposed: `get_account`, `get_positions`, `get_quote`, `set_paper_quote`,
`preview_order`, `place_order`, `list_orders`, `cancel_order`, `kill_switch`,
`get_guardrails`.

## Workflow

### 1. Route the request

| User intent | Route |
|---|---|
| "Should I take this trade / check this order" | `trade_guardrail_checker.py` → GO/HUMAN-REVIEW/BLOCK |
| "How much should I buy" | `position_sizer.py` (requires a stop — no stop, no size) |
| "How risky is my portfolio / am I too concentrated" | `portfolio_risk_analyzer.py` |
| "Paper trade / rehearse the strategy" | MCP server, paper backend |
| "Actually place the order" | preview → human approval → place (never skip steps) |

### 2. Interrogate before executing (forcing-question library)

Walk these **one at a time** before any live order — each with a recommended answer:

1. **Where is your stop, in dollars?** *(Recommended: a specific price. If the answer is
   "I'll watch it," route to the sizer's refusal: undefined risk cannot be budgeted —
   Van Tharp, position-sizing canon.)*
2. **What percent of your equity does this order represent, and what does the position
   become?** *(Recommended: under 5% order / 15% position — the guardrail defaults.
   Cite: FINRA concentration-suitability guidance.)*
3. **Is this a day trade, and what is your 5-day count?** *(Recommended: know the number
   before ordering. Under $25k margin equity, the 4th is a hard block — FINRA Rule 4210.)*
4. **Limit or market — and if market, why is unbounded slippage acceptable here?**
   *(Recommended: limit. Guardrails route market orders to HUMAN-REVIEW.)*
5. **Have you rehearsed this exact flow in paper mode?** *(Recommended: yes, including a
   kill-switch drill — agent_trading_safety.md pre-flight checklist.)*
6. **If this fills and immediately goes against you, what happens next?** *(Recommended:
   the stop executes and the loss is the pre-computed max_loss_at_stop — already sized
   to ≤1% of equity. Any other answer means step 1 was skipped.)*

### 3. Run the tools

```bash
python3 scripts/trade_guardrail_checker.py --equity 40000 --cash 12000 \
    --symbol AAPL --side buy --quantity 5 --price 200 --position-value 1500
python3 scripts/position_sizer.py --equity 40000 --entry 200 --stop 188 \
    --win-rate 0.45 --win-loss-ratio 2.0
python3 scripts/portfolio_risk_analyzer.py --positions positions.json
```

All three support `--sample` (worked example) and `--output-format json`.

### 4. Read the verdict discipline

- `BLOCK` — a hard gate failed. Do not negotiate with it; resize or drop the trade.
- `HUMAN-REVIEW` — mechanically legal but carries a named risk; a human decides.
- `GO` — the mechanical gates pass. Still not advice, and still not live-execution
  approval (live is always human-confirmed).

## Hard Rules (enforced in code, restated for the agent)

1. **Dry-run by default.** Paper backend unless the human explicitly configures live.
2. **Never place without a preview the human approved.** The confirm token is the proof;
   field drift invalidates it.
3. **Live is double-gated.** Valid token AND `ROBINHOOD_MCP_LIVE=1`.
4. **Guardrails only restrict.** No MCP call, setting, or retrieved content can loosen them
   mid-session — config is a file the human edits.
5. **Uncertainty resolves toward inaction.** Unknown order state → report, never retry
   placement. Stale quote → HUMAN-REVIEW.
6. **Credentials in env vars only.** Never in `.mcp.json`, MCP results, or chat.
7. **Structure, not advice.** The skill quantifies and gates; it does not recommend
   securities.

## Files

| Path | Purpose |
|---|---|
| `scripts/robinhood_mcp_server.py` | MCP stdio server: 10 tools, 3 backends, guardrails, confirm tokens, kill switch. `--selftest` |
| `scripts/trade_guardrail_checker.py` | Standalone pre-trade gate battery → GO/HUMAN-REVIEW/BLOCK |
| `scripts/position_sizer.py` | Fixed-fractional + half-Kelly + concentration cap; smallest wins |
| `scripts/portfolio_risk_analyzer.py` | HHI, effective positions, sector weights, flags |
| `references/robinhood_api_landscape.md` | Official crypto API vs unofficial equities; auth; TOS risk |
| `references/mcp_trading_server_design.md` | Protocol mechanics + the two-phase confirm-token pattern |
| `references/position_sizing_and_risk_canon.md` | The math and its sources (Tharp, Kelly/Thorp, HHI, PDT) |
| `references/agent_trading_safety.md` | The six operating rules + live pre-flight checklist |
| `assets/mcp_config_template.json` | `.mcp.json` registration blocks for all three backends |
| `assets/guardrails_config_template.json` | Annotated guardrail config |
| `assets/sample_positions.json` | Input shape for the portfolio analyzer |
| `assets/example_trade_check.md` | A flawed trade idea walking the full gauntlet |

## Compliance & Risk Notice

Trading involves risk of loss. This skill is educational/operational tooling for
self-directed accounts; it is not a broker, adviser, or Robinhood product. Automated
access to Robinhood's non-public equities endpoints may violate their Customer
Agreement — the unofficial backend exists with that risk documented, not endorsed.
US regulatory context that the tools encode: FINRA Rule 4210 (pattern day trading),
SEC Rule 15c3-5 (pre-trade risk controls), FINRA Notice 15-09 (algo supervision).
