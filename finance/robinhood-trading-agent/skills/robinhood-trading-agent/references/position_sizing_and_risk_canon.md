# Position Sizing & Risk Canon — The Math Behind the Tools

The three analysis tools in this skill are opinionated. This document states the opinions
and where they come from, so a user can disagree with the *thresholds* while trusting the
*mechanics*.

## 1. Fixed-fractional risk (the 1% rule)

Risk a fixed fraction of equity per trade, measured **to the stop**, not by notional:

```
quantity = (equity × risk_pct) / (entry − stop)
```

- Van Tharp (*Trade Your Way to Financial Freedom*) popularized position sizing as the
  dominant driver of trading outcomes — more than entry signals. His base case: risk
  0.5–1% of equity per position.
- The corollary the sizer enforces: **no stop, no size.** A position without a defined
  exit has undefined risk, and undefined risk cannot be budgeted. The tool refuses
  rather than guessing.
- Why 1% default: at 1% risk, a 10-trade losing streak draws down ~9.6%; at 5% risk the
  same streak draws down ~40%, which requires a +67% recovery. Drawdown asymmetry
  (need `x/(1−x)` gain to recover an `x` loss) is the whole argument.

## 2. Kelly, and why we halve it

Kelly (1956) gives the growth-optimal bet fraction for a binary edge:

```
f* = W − (1 − W) / R        (W = win rate, R = avg win / avg loss)
```

- Full Kelly is a *ceiling*, not a target. Estimation error in W and R is large in
  trading, and overbetting Kelly is catastrophic while underbetting merely slows growth
  (the growth curve is asymmetric around f*). Ed Thorp — who actually used Kelly at
  scale — practiced and recommended **half-Kelly** for exactly this reason.
- Negative f* means the edge is negative: the correct size is zero, and the sizer says
  so explicitly instead of printing a small number.
- MacLean, Thorp & Ziemba's *The Kelly Capital Growth Investment Criterion* collects the
  formal results; Poundstone's *Fortune's Formula* is the accessible history.

## 3. Concentration: HHI and effective positions

The portfolio analyzer scores concentration with the Herfindahl-Hirschman Index over
position weights: `HHI = Σ wᵢ²`, and reports **effective N = 1/HHI**.

- HHI > 0.25 is the DOJ/FTC "highly concentrated" merger screen; applied to a portfolio
  it means the book behaves like fewer than 4 independent positions.
- Ten tickers can be two bets: five correlated AI names are one factor. The
  `sector` field exists so the analyzer can say that out loud. (Statman's classic
  result: most idiosyncratic-risk reduction is achieved by ~20–30 uncorrelated names;
  Evans & Archer put the knee of the curve even earlier.)
- The 15% single-position cap default mirrors common RIA concentration-risk thresholds
  (FINRA guidance flags concentrated positions as a suitability concern; 10–20% is the
  usual review band).

## 4. The PDT rule (why the checker keeps mentioning $25,000)

FINRA Rule 4210 defines a **pattern day trader**: 4+ day trades within 5 business days
in a *margin* account (where day trades are >6% of total trades). PDTs must maintain
$25,000 minimum equity or the account is restricted to closing trades for 90 days.

- Robinhood accounts default to margin ("Robinhood Instant"), so the rule bites most
  users. Cash accounts escape PDT but are bound by settlement (T+1 since May 2024) —
  freeriding violations replace PDT as the trap.
- The guardrail checker treats the 4th day trade under $25k as a **hard block** and any
  sub-$25k equity as a standing warning, because the broker-side restriction is worse
  than the missed trade.

## 5. Risk-of-ruin framing

For a fixed fractional bet f with win rate W, ruin probability falls exponentially as f
shrinks — the practical content of Ralph Vince's and Perry Kaufman's treatments. The
sizing stack (risk budget ∧ half-Kelly ∧ concentration cap, take the minimum) means each
constraint can only make the position *smaller*. That monotonicity is the design
guarantee: adding information never increases the recommended size.

## Sources

1. Van Tharp, *Trade Your Way to Financial Freedom* (2nd ed., 2006) — position sizing as the dominant variable; the risk-per-trade model
2. Kelly, J.L., "A New Interpretation of Information Rate," *Bell System Technical Journal* (1956)
3. MacLean, Thorp & Ziemba (eds.), *The Kelly Capital Growth Investment Criterion* (2011); Thorp's half-Kelly practice
4. Poundstone, *Fortune's Formula* (2005) — Kelly overbetting history
5. FINRA Rule 4210 + FINRA.org day-trading margin requirements — pattern-day-trader definition and $25,000 minimum
6. DOJ/FTC Horizontal Merger Guidelines — HHI concentration thresholds (0.15 / 0.25)
7. Statman, "How Many Stocks Make a Diversified Portfolio?" *JFQA* (1987); Evans & Archer (1968)
8. SEC investor.gov — margin account, T+1 settlement (2024), and freeriding guidance
