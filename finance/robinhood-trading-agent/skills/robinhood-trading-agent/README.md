# robinhood-trading-agent (skill)

Supervised MCP trading agent for Robinhood. See [SKILL.md](SKILL.md) for the full
contract: architecture, order lifecycle (preview → human approval → confirm-token →
place), forcing questions, hard rules, and file map.

```bash
python3 scripts/robinhood_mcp_server.py --selftest     # 7 offline checks
python3 scripts/trade_guardrail_checker.py --sample
python3 scripts/position_sizer.py --sample
python3 scripts/portfolio_risk_analyzer.py --sample
```

Paper backend by default. Live backends are opt-in, double-gated
(`ROBINHOOD_MCP_LIVE=1` + per-order human confirmation), and documented — including the
terms-of-service risk of the unofficial equities path — in `references/`.
