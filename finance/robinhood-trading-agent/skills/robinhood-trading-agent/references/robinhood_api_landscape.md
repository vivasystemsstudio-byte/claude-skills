# The Robinhood API Landscape — What Is Official, What Is Not, and What That Means

The single most important fact about building against Robinhood: **there is exactly one
official, documented, key-based API — and it covers crypto only.** Everything touching
equities or options goes through Robinhood's *private* app endpoints via unofficial
wrappers, which works but sits in a different risk category. This document maps the
territory so the choice of backend is a conscious one.

## 1. Official: the Robinhood Crypto Trading API

- Launched publicly in 2024 for US Robinhood Crypto customers. Base URL
  `https://trading.robinhood.com`, documented at **docs.robinhood.com/crypto/trading**.
- **Auth:** API key (created in the Robinhood API credentials portal) + **Ed25519
  signature**. Each request signs `api_key + timestamp + path + method + body` with the
  private key generated at credential-creation time; the signature travels base64-encoded
  in `x-signature`, alongside `x-api-key` and `x-timestamp`. Timestamps expire in ~30
  seconds — clock skew is the #1 integration failure.
- **Surface:** account (`/api/v1/crypto/trading/accounts/`), holdings (`.../holdings/`),
  orders (`.../orders/`, market/limit/stop-limit/stop-loss, GTC), and market data
  (`/api/v1/crypto/marketdata/best_bid_ask/`, `.../estimated_price/`).
- **Rate limits:** published as ~100 requests/minute per account (burst caveats apply);
  429 responses carry standard retry semantics.
- The bundled MCP server's `robinhood-crypto` backend implements this scheme (lazy
  `pynacl` import). Verify request shapes against the live docs before trading — the API
  is young and fields have shifted between doc revisions.

## 2. Unofficial: equities/options via private endpoints

- Robinhood's stock/options API (`api.robinhood.com`) is the same one the mobile app
  uses. It has **never been publicly documented or supported**; the community reference
  is Sanko's *Unofficial Documentation of Robinhood Trade's Private API*.
- The dominant wrapper is **`robin_stocks`** (Python, ~1.7k+ GitHub stars, actively
  maintained; jmfernandes/robin_stocks). Login is username/password + MFA/device
  approval; it stores a token pickle locally. `pyrh` is the older alternative.
- **Terms-of-service risk is real:** Robinhood's Customer Agreement restricts automated
  access to its non-public interfaces, and the company has historically throttled or
  challenged (device checks, forced re-auth) accounts with bot-like patterns. Nobody can
  promise an account won't be flagged. Treat the `robin-stocks` backend as
  **read-mostly, low-frequency, personal-use** — and know you are outside the supported
  lane.
- Practical failure modes: silent HTML challenge pages instead of JSON (login flow
  changes ship without notice), sherlock-style device approval loops, and stale token
  pickles. Wrap every call with the assumption it can start failing on any given Tuesday.

## 3. What Robinhood does NOT offer

- No official equities/options REST API for retail (unlike Alpaca, IBKR, Tradier,
  E*TRADE, Schwab — all of which publish real trading APIs).
- No sandbox/paper environment on either the official crypto API or the private
  endpoints. **This is why the MCP server ships a local paper backend as the default** —
  the only safe rehearsal space is one you own.
- No websocket market-data feed for retail API users; polling `best_bid_ask` is the
  crypto-side reality.

## 4. Credential hygiene (non-negotiable)

- Credentials live in **environment variables only** (`ROBINHOOD_API_KEY`,
  `ROBINHOOD_PRIVATE_KEY_B64`, `ROBINHOOD_USERNAME`, `ROBINHOOD_PASSWORD`). Never in
  `.mcp.json`, never in the repo, never in chat context where a model can echo them.
- The Ed25519 private key is generated client-side and Robinhood stores only the public
  key — if the seed leaks, revoke the credential in the portal; there is no
  server-side reset that preserves it.
- Scope keys minimally: the credentials portal lets you disable trading permissions on a
  key — a **read-only key is the right default** until the human explicitly upgrades.

## 5. Decision table

| Need | Backend | Risk posture |
|---|---|---|
| Rehearse strategy, demo, CI | `paper` (default) | None — local, stdlib |
| Live crypto trading | `robinhood-crypto` | Supported, documented, signed |
| Equities read/trade | `robin-stocks` | Unsupported, TOS-gray, can break anytime |
| Equities with a real API | Consider Alpaca/IBKR instead | Out of scope for this skill |

## Sources

1. Robinhood Crypto Trading API documentation — docs.robinhood.com/crypto/trading (auth, endpoints, rate limits)
2. Robinhood, "Introducing the Robinhood Crypto Trading API" — newsroom announcement, 2024
3. jmfernandes/robin_stocks — GitHub repository and documentation (robin-stocks.readthedocs.io)
4. Sanko, *Unofficial Documentation of Robinhood Trade's Private API* — github.com/sanko/Robinhood
5. Robinhood Financial Customer Agreement — automated-access and non-public-interface provisions
6. Ed25519 signatures — Bernstein et al., "High-speed high-security signatures" (ed25519.cr.yp.to); PyNaCl documentation
7. Alpaca Markets API documentation — the contrast case: what a supported retail equities API looks like
