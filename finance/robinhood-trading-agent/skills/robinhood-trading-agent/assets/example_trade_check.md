# Worked Example — A Trade Idea Walks the Full Gauntlet

The idea: "Buy TSLA, I have about $18k in the account, thinking 8 shares at market."
Here is what the skill actually does with that, end to end.

## Step 1 — Guardrail check (before anything touches a broker)

```bash
python3 scripts/trade_guardrail_checker.py --equity 18000 --cash 2500 \
  --symbol TSLA --side buy --quantity 8 --price 250 --position-value 1200 \
  --orders-today 2 --day-trades-5d 2 --is-day-trade --order-type market --live-account
```

Output (abridged):

```
VERDICT: BLOCK
Hard blocks:
  ✗ G1: order is 11.1% of equity (max 5.0%) — size down or split
  ✗ G2: resulting TSLA position would be 17.8% of equity (max 15.0%)
Human review:
  ⚠ S1: market order — prefer a limit
  ⚠ S2: equity below $25,000 — day-trade budget limited (2/3 used)
  ⚠ S4: LIVE account — a human must approve the specific order
```

Two hard failures. The conversation now has numbers instead of vibes.

## Step 2 — Size it properly (risk-first, not conviction-first)

The user defines a stop at $235 and accepts the default 1% risk budget:

```bash
python3 scripts/position_sizer.py --equity 18000 --entry 250 --stop 235
```

```
RECOMMENDED SIZE: 10 units (binding: concentration cap → then risk budget)
  max loss at stop 150.00 (0.83% of equity)
```

Fixed-fractional allows 12 shares (180 / 15); after the existing $1,200 TSLA position the
15% concentration cap allows ~6 more. **The sized order becomes 4–6 shares with a limit,
not 8 at market.**

## Step 3 — Preview through the MCP server (paper backend)

Agent calls `preview_order {symbol: TSLA, side: buy, quantity: 5, order_type: limit,
limit_price: 249.50}`. Guardrails pass (order = 6.9%... under caps with the resized
quantity), verdict `HUMAN-REVIEW` (sub-$25k equity warning always surfaces), and the
response carries a `confirm_token` plus the instruction to show the human.

## Step 4 — Human approves; agent places

Only now: `place_order {…same fields…, confirm_token: "1751…7f3a"}`. The token binds
those exact fields — if the agent "helpfully" bumps quantity to 6, the HMAC fails and the
order is refused with instructions to re-preview.

## Step 5 — What would have happened on a live backend

Identical flow, plus: placement refused unless the human had set `ROBINHOOD_MCP_LIVE=1`
in the server environment. And if anything felt wrong mid-session:
`kill_switch {engage: true, reason: "stepping away"}` halts all placement until a human
releases it.

**The point:** the original idea (8 TSLA at market, day-trade #3, on margin equity under
$25k) had four separate problems. Every one was caught by a deterministic gate before an
order existed.
