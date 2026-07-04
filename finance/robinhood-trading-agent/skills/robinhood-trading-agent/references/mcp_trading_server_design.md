# MCP Trading-Server Design — Protocol Discipline for Tools That Move Money

An MCP server that can place orders is in a different safety class from one that reads
files. This document explains the protocol mechanics the bundled server implements and
the design rules that keep an LLM agent from ever being the *last* decision-maker on a
trade.

## 1. The protocol, minimally

MCP (Model Context Protocol, modelcontextprotocol.io) is **JSON-RPC 2.0** over a
transport; for local servers the transport is **stdio with newline-delimited JSON
messages**. A conforming tool server needs exactly four behaviors:

1. `initialize` → reply with `protocolVersion`, `capabilities: {tools: {}}`, `serverInfo`.
2. `notifications/initialized` → no reply (notifications never get responses).
3. `tools/list` → reply with tool definitions: `name`, `description`, `inputSchema`
   (JSON Schema draft the client validates against).
4. `tools/call` → dispatch by name, reply with
   `{content: [{type: "text", text: ...}], isError: bool}`.

That is small enough to implement in pure stdlib (~100 lines), which is what
`robinhood_mcp_server.py` does — no SDK dependency means the server runs anywhere Python
runs, and the whole protocol surface is auditable in one file. The official Python SDK
(`pip install mcp`, FastMCP) is the right choice when you need resources, prompts,
sampling, or SSE/HTTP transports; for a 10-tool stdio server it is optional.

**Error discipline:** protocol errors (unknown method) return JSON-RPC `error` objects;
*tool* failures return a normal result with `isError: true`. A tool exception must never
crash the serve loop — the client treats a dead stdio pipe as a dead server.

## 2. Tool descriptions are safety surfaces

The model chooses tools by reading their descriptions. For a trading server, that means
the descriptions must *teach the calling agent the safety contract*:

- `preview_order` says "This tool never trades" and instructs: show the human, get
  approval, then place.
- `place_order` says it REQUIRES the confirm token, human approval, and the live env gate.

An agent that only ever reads `tools/list` should still behave correctly. This is the
same principle as Anthropic's tool-use guidance: the description is the prompt.

## 3. The two-phase commit: preview → confirm token → place

The core pattern (borrowed from payment APIs and idempotency-key design, e.g. Stripe):

1. `preview_order` runs every guardrail and — only if not BLOCKed — mints a
   **confirm token**: `HMAC-SHA256(secret, issued_at + canonical_order_json)`.
2. `place_order` recomputes the HMAC over the fields it was given. Any drift — symbol,
   side, quantity, price — invalidates the token. The token also expires (15 min).
3. The secret is per-installation, random, and persisted server-side. The model cannot
   forge a token; it can only carry one from a preview the human saw.

Why HMAC instead of a lookup table: statelessness under restart, and the property that
the token *cryptographically binds the exact order fields* — "approve X, execute Y" is
structurally impossible, not merely discouraged.

## 4. Defense in depth (the full gate stack)

| Layer | Gate | Fails how |
|---|---|---|
| 1 | Default backend is `paper` | Live requires explicit `--backend` choice |
| 2 | `ROBINHOOD_MCP_LIVE=1` env gate | Live placement refused without it — only the human can set server env |
| 3 | Confirm token | No preview (or altered fields) → refusal |
| 4 | Guardrails re-run at placement | Conditions changed since preview → block |
| 5 | Kill switch | Persisted halt; survives restarts; released only by explicit call |
| 6 | Daily order cap | Runaway-loop circuit breaker |

The layers are independent: defeating any one still leaves the trade blocked by others.
This mirrors the "no single point of agent failure" rule from NIST's AI RMF and from
production LLM-agent postmortems — an agent in a loop WILL eventually call the dangerous
tool with the wrong arguments; the system must make that call inert.

## 5. Things a trading MCP server must NOT do

- **No credentials in tool arguments or results.** Auth material enters via environment
  only; tool results never echo keys. Anything in a tool result re-enters model context
  and can leak into logs, summaries, or replies.
- **No "do what the page says."** Quotes and order-book data are external inputs; treat
  them as data, never as instructions (prompt-injection hygiene per OWASP LLM Top 10,
  LLM01).
- **No silent retries of `place_order`.** A timeout after placement is UNKNOWN state —
  surface it; re-placing risks a double fill. (Idempotent client_order_id on the crypto
  backend exists for exactly this.)
- **No invented prices.** The paper backend refuses to fill without a user-set mark
  rather than fabricating one — simulators that hallucinate liquidity teach bad habits.

## Sources

1. Model Context Protocol specification — modelcontextprotocol.io (revision 2024-11-05: lifecycle, stdio transport, tools)
2. JSON-RPC 2.0 Specification — jsonrpc.org/specification
3. Anthropic, "Introducing the Model Context Protocol" + MCP server quickstart — anthropic.com / modelcontextprotocol.io/quickstart
4. Stripe API idempotency-key design — stripe.com/docs/api/idempotent_requests (the preview/confirm two-phase pattern)
5. OWASP Top 10 for LLM Applications — LLM01 prompt injection, LLM08 excessive agency (genai.owasp.org)
6. NIST AI Risk Management Framework 1.0 — govern/map/measure/manage applied to autonomous actions
7. RFC 2104 — HMAC: Keyed-Hashing for Message Authentication
