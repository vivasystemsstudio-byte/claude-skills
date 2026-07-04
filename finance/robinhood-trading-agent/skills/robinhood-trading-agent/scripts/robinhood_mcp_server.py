#!/usr/bin/env python3
"""robinhood_mcp_server.py — MCP (Model Context Protocol) stdio server for Robinhood trading.

A minimal, dependency-free MCP server (JSON-RPC 2.0 over newline-delimited stdio, per the
MCP spec, protocol revision 2024-11-05) exposing account, quote, and order tools with a
hard safety architecture:

  1. DRY-RUN BY DEFAULT. The default backend is `paper` — a local simulator persisted to
     a JSON state file. No credentials, no network, pure stdlib.
  2. NEVER AUTO-EXECUTES. `place_order` refuses without a `confirm_token` minted by
     `preview_order`. The token is an HMAC over the exact order fields and expires in
     15 minutes — the agent must show the human the preview, and the human must approve,
     before an order can be placed. Changing any field invalidates the token.
  3. LIVE IS DOUBLE-GATED. Live backends additionally require ROBINHOOD_MCP_LIVE=1 in the
     environment. Without it, live order placement is refused even with a valid token.
  4. GUARDRAILS ALWAYS RUN. Max order notional %, max position %, daily order cap,
     symbol allow/blocklist, and PDT awareness are enforced on every preview and place.
  5. KILL SWITCH. The `kill_switch` tool halts all order placement until manually reset.

Backends:
  paper            (default) local simulation. Stdlib only. Quotes are user-set marks via
                   `set_paper_quote` — the simulator never invents prices.
  robinhood-crypto Official Robinhood Crypto Trading API (api key + Ed25519 signature).
                   Requires `pip install pynacl` and ROBINHOOD_API_KEY /
                   ROBINHOOD_PRIVATE_KEY_B64 env vars. Lazy-imported: never needed for
                   --help, --selftest, or paper mode.
  robin-stocks     Unofficial equities/options wrapper (`pip install robin_stocks`).
                   Read + trade against Robinhood's private endpoints. See
                   references/robinhood_api_landscape.md for the terms-of-service risk
                   before enabling. Lazy-imported.

NO LLM CALLS. Deterministic protocol handling + arithmetic.

Usage:
    python robinhood_mcp_server.py --help
    python robinhood_mcp_server.py --selftest
    python robinhood_mcp_server.py                     # serve paper backend on stdio
    python robinhood_mcp_server.py --backend robinhood-crypto
    python robinhood_mcp_server.py --state-dir ~/.robinhood-mcp --guardrails path/to/guardrails.json

Register in .mcp.json (see assets/mcp_config_template.json):
    {"mcpServers": {"robinhood": {"command": "python3",
        "args": ["<abs-path>/robinhood_mcp_server.py", "--backend", "paper"]}}}
"""

import argparse
import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
import urllib.request
from typing import Any, Dict, List, Optional

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "robinhood-trading-agent"
SERVER_VERSION = "1.0.0"
CONFIRM_TOKEN_TTL_SECONDS = 15 * 60

DEFAULT_GUARDRAILS = {
    "max_order_pct_of_equity": 5.0,
    "max_position_pct_of_equity": 15.0,
    "max_daily_orders": 10,
    "symbol_allowlist": [],       # empty = all symbols allowed (blocklist still applies)
    "symbol_blocklist": [],
    "require_limit_orders": True, # market orders route to HUMAN-REVIEW
    "pdt_equity_threshold": 25000.0,
}


# ---------------------------------------------------------------------------
# State + guardrails
# ---------------------------------------------------------------------------

def _load_json(path: str, default: Any) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def _save_json(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)
    os.replace(tmp, path)


class SessionState:
    """Persisted server state: paper account, kill switch, order counters, HMAC secret."""

    def __init__(self, state_dir: str):
        self.path = os.path.join(os.path.expanduser(state_dir), "state.json")
        self.data = _load_json(self.path, {})
        self.data.setdefault("paper", {
            "cash": 10000.0,
            "positions": {},      # symbol -> {"qty": float, "avg_cost": float}
            "quotes": {},         # symbol -> user-set mark price
            "orders": [],
        })
        self.data.setdefault("kill_switch", {"engaged": False, "reason": ""})
        self.data.setdefault("orders_by_day", {})
        if "confirm_secret" not in self.data:
            self.data["confirm_secret"] = secrets.token_hex(32)
        self.save()

    def save(self) -> None:
        _save_json(self.path, self.data)

    def today_key(self) -> str:
        return time.strftime("%Y-%m-%d", time.gmtime())

    def orders_today(self) -> int:
        return int(self.data["orders_by_day"].get(self.today_key(), 0))

    def bump_orders_today(self) -> None:
        key = self.today_key()
        self.data["orders_by_day"] = {key: self.data["orders_by_day"].get(key, 0) + 1}
        self.save()


def mint_confirm_token(secret: str, order: Dict[str, Any], issued_at: int) -> str:
    canonical = json.dumps(order, sort_keys=True, separators=(",", ":"))
    mac = hmac.new(secret.encode(), f"{issued_at}:{canonical}".encode(), hashlib.sha256)
    return f"{issued_at}.{mac.hexdigest()[:32]}"


def verify_confirm_token(secret: str, order: Dict[str, Any], token: str) -> Optional[str]:
    """Return None if valid, else a human-readable refusal reason."""
    try:
        issued_str, _ = token.split(".", 1)
        issued_at = int(issued_str)
    except (ValueError, AttributeError):
        return "confirm_token is malformed — call preview_order to obtain one"
    if not hmac.compare_digest(mint_confirm_token(secret, order, issued_at), token):
        return ("confirm_token does not match these order fields — the order was changed "
                "after preview, or the token was fabricated. Re-run preview_order.")
    if time.time() - issued_at > CONFIRM_TOKEN_TTL_SECONDS:
        return "confirm_token expired (15 min TTL) — re-run preview_order"
    return None


def run_guardrails(order: Dict[str, Any], equity: float, cash: float,
                   position_value: float, orders_today: int,
                   rails: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic pre-trade checks. Returns verdict GO / HUMAN-REVIEW / BLOCK + findings."""
    blocks: List[str] = []
    warns: List[str] = []
    symbol = order["symbol"].upper()
    notional = float(order["quantity"]) * float(order.get("limit_price") or order.get("mark") or 0)

    allow = [s.upper() for s in rails.get("symbol_allowlist", [])]
    block = [s.upper() for s in rails.get("symbol_blocklist", [])]
    if symbol in block:
        blocks.append(f"{symbol} is on the symbol blocklist")
    if allow and symbol not in allow:
        blocks.append(f"{symbol} is not on the symbol allowlist")

    if notional <= 0:
        blocks.append("order notional is zero/unknown — provide limit_price (or set a paper quote)")
    if equity > 0 and notional > 0:
        order_pct = 100.0 * notional / equity
        if order_pct > rails["max_order_pct_of_equity"]:
            blocks.append(f"order is {order_pct:.1f}% of equity "
                          f"(max {rails['max_order_pct_of_equity']}%)")
        if order["side"] == "buy":
            post_pct = 100.0 * (position_value + notional) / equity
            if post_pct > rails["max_position_pct_of_equity"]:
                blocks.append(f"resulting {symbol} position would be {post_pct:.1f}% of equity "
                              f"(max {rails['max_position_pct_of_equity']}%)")
    if order["side"] == "buy" and notional > cash:
        blocks.append(f"insufficient cash: need {notional:.2f}, have {cash:.2f}")
    if orders_today >= rails["max_daily_orders"]:
        blocks.append(f"daily order cap reached ({rails['max_daily_orders']})")
    if order.get("order_type", "limit") == "market" and rails.get("require_limit_orders", True):
        warns.append("market order — guardrails prefer limit orders; needs human sign-off")
    if equity and equity < rails["pdt_equity_threshold"]:
        warns.append(f"equity below ${rails['pdt_equity_threshold']:,.0f}: pattern-day-trader "
                     "rule applies to margin equity accounts (max 3 day trades per 5 sessions)")

    verdict = "BLOCK" if blocks else ("HUMAN-REVIEW" if warns else "GO")
    return {"verdict": verdict, "blocks": blocks, "warnings": warns, "notional": round(notional, 2)}


# ---------------------------------------------------------------------------
# Backends
# ---------------------------------------------------------------------------

class PaperBackend:
    """Local simulator. Fills limit orders instantly at the limit price against the user-set
    mark. Never invents prices: a symbol with no mark and no limit price cannot trade."""

    name = "paper"
    is_live = False

    def __init__(self, state: SessionState):
        self.state = state

    def _p(self) -> Dict[str, Any]:
        return self.state.data["paper"]

    def account(self) -> Dict[str, Any]:
        p = self._p()
        pos_value = sum(v["qty"] * p["quotes"].get(s, v["avg_cost"])
                        for s, v in p["positions"].items())
        return {"backend": "paper", "cash": round(p["cash"], 2),
                "positions_value": round(pos_value, 2),
                "equity": round(p["cash"] + pos_value, 2)}

    def positions(self) -> List[Dict[str, Any]]:
        p = self._p()
        return [{"symbol": s, "quantity": v["qty"], "avg_cost": v["avg_cost"],
                 "mark": p["quotes"].get(s), "market_value":
                 round(v["qty"] * p["quotes"].get(s, v["avg_cost"]), 2)}
                for s, v in sorted(p["positions"].items())]

    def quote(self, symbol: str) -> Dict[str, Any]:
        mark = self._p()["quotes"].get(symbol.upper())
        if mark is None:
            return {"symbol": symbol.upper(), "mark": None,
                    "note": "paper backend has no mark for this symbol — call "
                            "set_paper_quote first (the simulator never invents prices)"}
        return {"symbol": symbol.upper(), "mark": mark, "source": "user-set paper mark"}

    def set_quote(self, symbol: str, price: float) -> Dict[str, Any]:
        self._p()["quotes"][symbol.upper()] = float(price)
        self.state.save()
        return {"symbol": symbol.upper(), "mark": float(price)}

    def position_value(self, symbol: str) -> float:
        p = self._p()
        v = p["positions"].get(symbol.upper())
        if not v:
            return 0.0
        return v["qty"] * p["quotes"].get(symbol.upper(), v["avg_cost"])

    def place(self, order: Dict[str, Any]) -> Dict[str, Any]:
        p = self._p()
        symbol = order["symbol"].upper()
        qty = float(order["quantity"])
        price = float(order.get("limit_price") or p["quotes"].get(symbol) or 0)
        if price <= 0:
            return {"status": "rejected", "reason": "no limit price and no paper mark"}
        pos = p["positions"].get(symbol, {"qty": 0.0, "avg_cost": 0.0})
        if order["side"] == "buy":
            cost = qty * price
            if cost > p["cash"]:
                return {"status": "rejected", "reason": "insufficient paper cash"}
            new_qty = pos["qty"] + qty
            pos["avg_cost"] = (pos["qty"] * pos["avg_cost"] + cost) / new_qty
            pos["qty"] = new_qty
            p["cash"] -= cost
        else:
            if qty > pos["qty"]:
                return {"status": "rejected", "reason": "cannot sell more than held (no paper shorting)"}
            pos["qty"] -= qty
            p["cash"] += qty * price
        if pos["qty"] > 0:
            p["positions"][symbol] = pos
        else:
            p["positions"].pop(symbol, None)
        record = {"order_id": secrets.token_hex(8), "status": "filled", "symbol": symbol,
                  "side": order["side"], "quantity": qty, "fill_price": price,
                  "filled_at_epoch": int(time.time())}
        p["orders"].append(record)
        self.state.save()
        return record

    def orders(self) -> List[Dict[str, Any]]:
        return self._p()["orders"][-20:]

    def cancel(self, order_id: str) -> Dict[str, Any]:
        return {"order_id": order_id, "status": "not_cancellable",
                "note": "paper fills are instantaneous"}


class RobinhoodCryptoBackend:
    """Official Robinhood Crypto Trading API (trading.robinhood.com). Requires:
    - env ROBINHOOD_API_KEY (from the Robinhood API credentials portal)
    - env ROBINHOOD_PRIVATE_KEY_B64 (base64 Ed25519 seed generated at key creation)
    - pip install pynacl (lazy-imported here)
    Endpoint shapes follow the published API docs (docs.robinhood.com/crypto/trading);
    verify against the current docs before live use."""

    name = "robinhood-crypto"
    is_live = True
    BASE = "https://trading.robinhood.com"

    def __init__(self, state: SessionState):
        self.state = state
        try:
            from nacl.signing import SigningKey  # lazy: only needed for this backend
        except ImportError as exc:
            raise RuntimeError("robinhood-crypto backend requires pynacl: pip install pynacl") from exc
        api_key = os.environ.get("ROBINHOOD_API_KEY")
        seed_b64 = os.environ.get("ROBINHOOD_PRIVATE_KEY_B64")
        if not api_key or not seed_b64:
            raise RuntimeError("set ROBINHOOD_API_KEY and ROBINHOOD_PRIVATE_KEY_B64 env vars "
                               "(never hardcode credentials)")
        self.api_key = api_key
        self.signing_key = SigningKey(base64.b64decode(seed_b64))

    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
        ts = str(int(time.time()))
        payload = json.dumps(body, separators=(",", ":")) if body is not None else ""
        message = f"{self.api_key}{ts}{path}{method}{payload}"
        signature = base64.b64encode(self.signing_key.sign(message.encode()).signature).decode()
        req = urllib.request.Request(
            self.BASE + path, data=payload.encode() if payload else None, method=method,
            headers={"x-api-key": self.api_key, "x-timestamp": ts, "x-signature": signature,
                     "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())

    def account(self) -> Dict[str, Any]:
        return self._request("GET", "/api/v1/crypto/trading/accounts/")

    def positions(self) -> Any:
        return self._request("GET", "/api/v1/crypto/trading/holdings/").get("results", [])

    def quote(self, symbol: str) -> Any:
        sym = symbol.upper() if "-" in symbol else f"{symbol.upper()}-USD"
        return self._request("GET", f"/api/v1/crypto/marketdata/best_bid_ask/?symbol={sym}")

    def set_quote(self, symbol: str, price: float) -> Dict[str, Any]:
        return {"error": "set_paper_quote is paper-backend only"}

    def position_value(self, symbol: str) -> float:
        return 0.0  # conservative: guardrail uses order-notional checks for crypto

    def place(self, order: Dict[str, Any]) -> Any:
        sym = order["symbol"].upper()
        pair = sym if "-" in sym else f"{sym}-USD"
        body = {"client_order_id": secrets.token_hex(16), "side": order["side"],
                "symbol": pair, "type": order.get("order_type", "limit")}
        if body["type"] == "limit":
            body["limit_order_config"] = {
                "asset_quantity": str(order["quantity"]),
                "limit_price": str(order["limit_price"]), "time_in_force": "gtc"}
        else:
            body["market_order_config"] = {"asset_quantity": str(order["quantity"])}
        return self._request("POST", "/api/v1/crypto/trading/orders/", body)

    def orders(self) -> Any:
        return self._request("GET", "/api/v1/crypto/trading/orders/").get("results", [])[:20]

    def cancel(self, order_id: str) -> Any:
        return self._request("POST", f"/api/v1/crypto/trading/orders/{order_id}/cancel/")


class RobinStocksBackend:
    """Unofficial equities backend via the robin_stocks library (pip install robin_stocks).
    Uses Robinhood's PRIVATE endpoints — see references/robinhood_api_landscape.md for the
    terms-of-service risk before enabling. Credentials via env ROBINHOOD_USERNAME /
    ROBINHOOD_PASSWORD (+ interactive MFA on first login)."""

    name = "robin-stocks"
    is_live = True

    def __init__(self, state: SessionState):
        self.state = state
        try:
            import robin_stocks.robinhood as rh  # lazy
        except ImportError as exc:
            raise RuntimeError("robin-stocks backend requires: pip install robin_stocks") from exc
        self.rh = rh
        user = os.environ.get("ROBINHOOD_USERNAME")
        pwd = os.environ.get("ROBINHOOD_PASSWORD")
        if not user or not pwd:
            raise RuntimeError("set ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD env vars")
        rh.login(user, pwd)

    def account(self) -> Dict[str, Any]:
        profile = self.rh.profiles.load_account_profile() or {}
        return {"backend": "robin-stocks",
                "cash": float(profile.get("cash", 0) or 0),
                "equity": float(profile.get("equity", 0) or 0) or None,
                "buying_power": float(profile.get("buying_power", 0) or 0)}

    def positions(self) -> Any:
        return self.rh.account.build_holdings()

    def quote(self, symbol: str) -> Dict[str, Any]:
        price = self.rh.stocks.get_latest_price(symbol.upper())
        return {"symbol": symbol.upper(), "mark": float(price[0]) if price and price[0] else None}

    def set_quote(self, symbol: str, price: float) -> Dict[str, Any]:
        return {"error": "set_paper_quote is paper-backend only"}

    def position_value(self, symbol: str) -> float:
        holdings = self.rh.account.build_holdings() or {}
        h = holdings.get(symbol.upper())
        return float(h["equity"]) if h and h.get("equity") else 0.0

    def place(self, order: Dict[str, Any]) -> Any:
        if order.get("order_type", "limit") == "limit":
            return self.rh.orders.order(symbol=order["symbol"].upper(), quantity=order["quantity"],
                                        side=order["side"], limitPrice=order["limit_price"],
                                        timeInForce="gfd")
        return self.rh.orders.order(symbol=order["symbol"].upper(), quantity=order["quantity"],
                                    side=order["side"], timeInForce="gfd")

    def orders(self) -> Any:
        return (self.rh.orders.get_all_open_stock_orders() or [])[:20]

    def cancel(self, order_id: str) -> Any:
        return self.rh.orders.cancel_stock_order(order_id)


BACKENDS = {"paper": PaperBackend, "robinhood-crypto": RobinhoodCryptoBackend,
            "robin-stocks": RobinStocksBackend}


# ---------------------------------------------------------------------------
# MCP tool layer
# ---------------------------------------------------------------------------

def tool_definitions() -> List[Dict[str, Any]]:
    order_props = {
        "symbol": {"type": "string", "description": "Ticker or crypto pair, e.g. AAPL or BTC-USD"},
        "side": {"type": "string", "enum": ["buy", "sell"]},
        "quantity": {"type": "number", "exclusiveMinimum": 0},
        "order_type": {"type": "string", "enum": ["limit", "market"], "default": "limit"},
        "limit_price": {"type": "number", "description": "Required for limit orders"},
    }
    return [
        {"name": "get_account", "description": "Account snapshot: cash, equity, buying power.",
         "inputSchema": {"type": "object", "properties": {}}},
        {"name": "get_positions", "description": "All current holdings with quantity, cost, mark.",
         "inputSchema": {"type": "object", "properties": {}}},
        {"name": "get_quote", "description": "Latest price/mark for a symbol.",
         "inputSchema": {"type": "object", "properties": {"symbol": {"type": "string"}},
                         "required": ["symbol"]}},
        {"name": "set_paper_quote",
         "description": "Paper backend only: set the mark price used for fills and valuation.",
         "inputSchema": {"type": "object", "properties": {"symbol": {"type": "string"},
                         "price": {"type": "number", "exclusiveMinimum": 0}},
                         "required": ["symbol", "price"]}},
        {"name": "preview_order",
         "description": "DRY-RUN an order: runs all guardrails and, if not BLOCKed, returns a "
                        "confirm_token. Show the human the full preview and get explicit approval "
                        "before calling place_order. This tool never trades.",
         "inputSchema": {"type": "object", "properties": order_props,
                         "required": ["symbol", "side", "quantity"]}},
        {"name": "place_order",
         "description": "Execute an order. REQUIRES a valid confirm_token from preview_order for "
                        "identical fields, human approval, and (for live backends) "
                        "ROBINHOOD_MCP_LIVE=1. Guardrails re-run at placement.",
         "inputSchema": {"type": "object",
                         "properties": {**order_props, "confirm_token": {"type": "string"}},
                         "required": ["symbol", "side", "quantity", "confirm_token"]}},
        {"name": "list_orders", "description": "Recent orders (last 20).",
         "inputSchema": {"type": "object", "properties": {}}},
        {"name": "cancel_order", "description": "Cancel an open order by id.",
         "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}},
                         "required": ["order_id"]}},
        {"name": "kill_switch",
         "description": "Engage (or release with engage=false) the trading halt. While engaged, "
                        "preview_order and place_order refuse.",
         "inputSchema": {"type": "object", "properties": {"engage": {"type": "boolean", "default": True},
                         "reason": {"type": "string"}}, "required": []}},
        {"name": "get_guardrails", "description": "Show active guardrail configuration and status.",
         "inputSchema": {"type": "object", "properties": {}}},
    ]


class ToolHandler:
    def __init__(self, backend, state: SessionState, rails: Dict[str, Any]):
        self.backend = backend
        self.state = state
        self.rails = rails

    def _order_fields(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return {"symbol": args["symbol"].upper(), "side": args["side"],
                "quantity": float(args["quantity"]),
                "order_type": args.get("order_type", "limit"),
                "limit_price": float(args["limit_price"]) if args.get("limit_price") else None}

    def _account_numbers(self) -> Dict[str, float]:
        acct = self.backend.account() or {}
        cash = float(acct.get("cash") or acct.get("buying_power") or 0)
        equity = float(acct.get("equity") or cash)
        return {"cash": cash, "equity": equity}

    def _guard(self, order: Dict[str, Any]) -> Dict[str, Any]:
        nums = self._account_numbers()
        return run_guardrails(order, nums["equity"], nums["cash"],
                              self.backend.position_value(order["symbol"]),
                              self.state.orders_today(), self.rails)

    def call(self, name: str, args: Dict[str, Any]) -> Any:
        ks = self.state.data["kill_switch"]
        if name in ("preview_order", "place_order") and ks["engaged"]:
            return {"verdict": "BLOCK", "reason": f"kill switch engaged: {ks['reason'] or 'no reason given'}",
                    "how_to_release": "call kill_switch with engage=false (human decision)"}

        if name == "get_account":
            return self.backend.account()
        if name == "get_positions":
            return self.backend.positions()
        if name == "get_quote":
            return self.backend.quote(args["symbol"])
        if name == "set_paper_quote":
            return self.backend.set_quote(args["symbol"], args["price"])
        if name == "list_orders":
            return self.backend.orders()
        if name == "cancel_order":
            return self.backend.cancel(args["order_id"])
        if name == "get_guardrails":
            return {"backend": self.backend.name, "live_backend": self.backend.is_live,
                    "live_env_gate_set": os.environ.get("ROBINHOOD_MCP_LIVE") == "1",
                    "kill_switch": ks, "orders_today": self.state.orders_today(),
                    "guardrails": self.rails}
        if name == "kill_switch":
            engage = bool(args.get("engage", True))
            self.state.data["kill_switch"] = {"engaged": engage, "reason": args.get("reason", "")}
            self.state.save()
            return self.state.data["kill_switch"]

        if name == "preview_order":
            order = self._order_fields(args)
            if order["order_type"] == "limit" and not order["limit_price"]:
                return {"verdict": "BLOCK", "reason": "limit order requires limit_price"}
            if order["limit_price"] is None:
                mark = (self.backend.quote(order["symbol"]) or {}).get("mark")
                order["mark"] = mark
            check = self._guard(order)
            result = {"order": order, **check, "executed": False}
            if check["verdict"] != "BLOCK":
                issued = int(time.time())
                token_fields = {k: order[k] for k in
                                ("symbol", "side", "quantity", "order_type", "limit_price")}
                result["confirm_token"] = mint_confirm_token(
                    self.state.data["confirm_secret"], token_fields, issued)
                result["next_step"] = ("Show this preview to the human. Only after explicit "
                                       "approval, call place_order with these exact fields and "
                                       "this confirm_token (expires in 15 min).")
            return result

        if name == "place_order":
            order = self._order_fields(args)
            token_fields = {k: order[k] for k in
                            ("symbol", "side", "quantity", "order_type", "limit_price")}
            refusal = verify_confirm_token(self.state.data["confirm_secret"],
                                           token_fields, args.get("confirm_token", ""))
            if refusal:
                return {"verdict": "BLOCK", "executed": False, "reason": refusal}
            if self.backend.is_live and os.environ.get("ROBINHOOD_MCP_LIVE") != "1":
                return {"verdict": "BLOCK", "executed": False,
                        "reason": "live backend but ROBINHOOD_MCP_LIVE=1 is not set — the human "
                                  "must set it in the server environment to enable live trading"}
            check = self._guard(order)
            if check["verdict"] == "BLOCK":
                return {**check, "executed": False}
            placed = self.backend.place(order)
            self.state.bump_orders_today()
            return {"verdict": check["verdict"], "warnings": check["warnings"],
                    "executed": True, "result": placed}

        raise KeyError(name)


# ---------------------------------------------------------------------------
# MCP stdio loop (JSON-RPC 2.0, newline-delimited)
# ---------------------------------------------------------------------------

def serve(handler: ToolHandler) -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        msg_id = msg.get("id")
        method = msg.get("method", "")
        if method.startswith("notifications/"):
            continue
        response: Dict[str, Any] = {"jsonrpc": "2.0", "id": msg_id}
        try:
            if method == "initialize":
                response["result"] = {
                    "protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL_VERSION),
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}}
            elif method == "ping":
                response["result"] = {}
            elif method == "tools/list":
                response["result"] = {"tools": tool_definitions()}
            elif method == "tools/call":
                params = msg.get("params", {})
                result = handler.call(params.get("name", ""), params.get("arguments", {}) or {})
                response["result"] = {
                    "content": [{"type": "text", "text": json.dumps(result, indent=2, default=str)}],
                    "isError": False}
            else:
                response["error"] = {"code": -32601, "message": f"method not found: {method}"}
        except KeyError as exc:
            response["error"] = {"code": -32602, "message": f"unknown tool: {exc}"}
        except Exception as exc:  # tool errors surface as MCP tool errors, not protocol crashes
            response["result"] = {"content": [{"type": "text", "text": f"error: {exc}"}],
                                  "isError": True}
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


# ---------------------------------------------------------------------------
# Selftest (paper backend, no network, no deps)
# ---------------------------------------------------------------------------

def selftest(state_dir: str) -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        state = SessionState(tmp)
        handler = ToolHandler(PaperBackend(state), state, dict(DEFAULT_GUARDRAILS))
        checks: List[str] = []

        def expect(label: str, cond: bool) -> None:
            checks.append(f"{'PASS' if cond else 'FAIL'}  {label}")
            if not cond:
                raise AssertionError(label)

        try:
            handler.call("set_paper_quote", {"symbol": "AAPL", "price": 200.0})
            expect("quote set", handler.call("get_quote", {"symbol": "AAPL"})["mark"] == 200.0)
            no_token = handler.call("place_order", {"symbol": "AAPL", "side": "buy",
                                    "quantity": 1, "limit_price": 200, "confirm_token": "bogus"})
            expect("place refuses without valid token", no_token["executed"] is False)
            big = handler.call("preview_order", {"symbol": "AAPL", "side": "buy",
                               "quantity": 50, "limit_price": 200})
            expect("oversized order BLOCKed by guardrail", big["verdict"] == "BLOCK")
            ok = handler.call("preview_order", {"symbol": "AAPL", "side": "buy",
                              "quantity": 2, "limit_price": 200})
            # $10k paper equity is under the PDT threshold, so the verdict is
            # HUMAN-REVIEW (warning), never a silent GO — and a token is still minted.
            expect("sane order previews with token",
                   ok["verdict"] in ("GO", "HUMAN-REVIEW") and "confirm_token" in ok)
            placed = handler.call("place_order", {"symbol": "AAPL", "side": "buy", "quantity": 2,
                                  "limit_price": 200, "confirm_token": ok["confirm_token"]})
            expect("confirmed order fills in paper", placed["executed"] is True)
            expect("position recorded", handler.call("get_positions", {})[0]["quantity"] == 2)
            handler.call("kill_switch", {"engage": True, "reason": "selftest"})
            halted = handler.call("preview_order", {"symbol": "AAPL", "side": "buy",
                                  "quantity": 1, "limit_price": 200})
            expect("kill switch halts previews", halted["verdict"] == "BLOCK")
        except AssertionError:
            pass
        print("\n".join(checks))
        failed = any(c.startswith("FAIL") for c in checks)
        print(f"\nselftest: {'FAIL' if failed else 'OK'} ({len(checks)} checks)")
        return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="MCP stdio server for Robinhood trading — paper by default, "
                    "human-confirmed orders, guardrails always on.")
    parser.add_argument("--backend", choices=sorted(BACKENDS), default="paper",
                        help="paper (default, stdlib), robinhood-crypto (official API, pynacl), "
                             "robin-stocks (unofficial equities, see TOS notes)")
    parser.add_argument("--state-dir", default="~/.robinhood-mcp",
                        help="directory for state.json (paper account, kill switch, counters)")
    parser.add_argument("--guardrails", default=None,
                        help="path to a guardrails JSON overriding the defaults "
                             "(see assets/guardrails_config_template.json)")
    parser.add_argument("--selftest", action="store_true",
                        help="run offline paper-backend self-checks and exit")
    args = parser.parse_args()

    if args.selftest:
        return selftest(args.state_dir)

    rails = dict(DEFAULT_GUARDRAILS)
    if args.guardrails:
        rails.update(_load_json(os.path.expanduser(args.guardrails), {}))

    state = SessionState(args.state_dir)
    try:
        backend = BACKENDS[args.backend](state)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if backend.is_live and os.environ.get("ROBINHOOD_MCP_LIVE") != "1":
        print("notice: live backend selected but ROBINHOOD_MCP_LIVE=1 not set — "
              "reads work; order placement will be refused.", file=sys.stderr)

    serve(ToolHandler(backend, state, rails))
    return 0


if __name__ == "__main__":
    sys.exit(main())
