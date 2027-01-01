"""Token-efficient, zero-dependency MCP server for consul-mcp."""
from __future__ import annotations
import argparse, json, logging, os, ssl, sys, urllib.parse, urllib.request
from pathlib import Path
from typing import Any
from consul_mcp.http_transport import serve_http
from consul_mcp.oauth_pkce import TokenStore, is_token_expired, login_with_pkce

logger = logging.getLogger("consul_mcp")
TOOLS: list[dict[str, Any]] = [
    {
        "name": "consul_leader",
        "description": "Get Consul Raft leader and peers status",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "consul_services",
        "description": "List catalog services or inspect service health",
        "inputSchema": {
            "type": "object",
            "properties": {
                "service": {
                    "type": "string"
                }
            },
            "required": []
        }
    },
    {
        "name": "consul_nodes",
        "description": "List Consul catalog nodes and members",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "consul_kv",
        "description": "Read, write, or delete Consul KV keys (delete requires confirm=true)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get",
                        "put",
                        "delete"
                    ]
                },
                "key": {
                    "type": "string"
                },
                "value": {
                    "type": "string"
                },
                "confirm": {
                    "type": "boolean",
                    "default": False
                }
            },
            "required": [
                "action",
                "key"
            ]
        }
    },
    {
        "name": "consul_health",
        "description": "Query Consul health checks by state (any, passing, warning, critical)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "state": {
                    "type": "string",
                    "enum": [
                        "any",
                        "passing",
                        "warning",
                        "critical"
                    ],
                    "default": "any"
                }
            }
        }
    },
    {
        "name": "consul_datacenters",
        "description": "List known Consul datacenters",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "consul_oauth",
        "description": "Manage optional OAuth 2.1 + PKCE SSO (status, login, logout)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "status",
                        "login",
                        "logout"
                    ]
                }
            },
            "required": [
                "action"
            ]
        }
    }
]

def _oauth_token_store() -> TokenStore:
    c = os.environ.get("CONSUL_OAUTH_TOKEN_FILE", "").strip()
    return TokenStore(Path(c).expanduser() if c else Path.home() / ".config" / "consul-mcp" / "oauth_token.json")

def _get_config() -> tuple[str, dict[str, str], ssl.SSLContext]:
    base_url = os.environ.get("CONSUL_URL", "http://127.0.0.1:8500").strip().rstrip("/")
    if not (base_url.startswith("https://") or base_url.startswith("http://")):
        raise ValueError("CONSUL_URL must start with https:// or http://")
    verify = os.environ.get("CONSUL_VERIFY_SSL", "true").strip().lower() not in ("0", "false", "no")
    ctx = ssl.create_default_context()
    if not verify:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    tok = os.environ.get("CONSUL_HTTP_TOKEN", "").strip()
    otok = os.environ.get("CONSUL_OAUTH_TOKEN", "").strip()
    if otok:
        headers["Authorization"] = f"Bearer {otok}"
    elif tok:
        headers["Authorization"] = f"Bearer {tok}"
    else:
        cached = _oauth_token_store().load()
        if cached and cached.get("access_token") and not is_token_expired(cached):
            headers["Authorization"] = f"Bearer {cached['access_token']}"
    return base_url, headers, ctx

def _api_request(path: str, method: str = "GET", payload: Any = None) -> Any:
    base_url, headers, ctx = _get_config()
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)  # nosec B310
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:  # nosec B310
        raw = resp.read().decode("utf-8").strip()
        return json.loads(raw) if raw else {}

def _dispatch_tool(name: str, args: dict[str, Any]) -> Any:
    if name == "consul_leader":
        return {"leader": _api_request("/v1/status/leader"), "peers": _api_request("/v1/status/peers")}
    if name == "consul_services":
        svc = str(args.get("service") or "").strip()
        return _api_request(f"/v1/health/service/{svc}") if svc else _api_request("/v1/catalog/services")
    if name == "consul_nodes":
        return _api_request("/v1/catalog/nodes")
    if name == "consul_kv":
        act, key = args["action"], str(args["key"]).strip().lstrip("/")
        if act == "get":
            return _api_request(f"/v1/kv/{key}")
        if act == "put":
            return _api_request(f"/v1/kv/{key}", method="PUT", payload=args.get("value", ""))
        if act == "delete":
            if not args.get("confirm"):
                raise ValueError("KV delete requires confirm=true")
            return _api_request(f"/v1/kv/{key}", method="DELETE")
        raise ValueError(f"Unknown kv action: {act}")
    if name == "consul_health":
        st = str(args.get("state") or "any").strip()
        return _api_request(f"/v1/health/state/{st}")
    if name == "consul_datacenters":
        return _api_request("/v1/catalog/datacenters")
    if name == "consul_oauth":
        act = args["action"]
        store = _oauth_token_store()
        if act == "status":
            tok = store.load()
            return {"has_cached_token": bool(tok and tok.get("access_token")), "expired": is_token_expired(tok) if tok else True}
        if act == "logout":
            store.clear()
            return {"logged_out": True}
        if act == "login":
            tok = login_with_pkce(auth_url=os.environ["CONSUL_OAUTH_AUTH_URL"], token_url=os.environ["CONSUL_OAUTH_TOKEN_URL"], client_id=os.environ["CONSUL_OAUTH_CLIENT_ID"], store=store)
            return {"logged_in": True, "expires_in": tok.get("expires_in")}
        raise ValueError(f"Unknown oauth action: {act}")
    raise ValueError(f"Unknown tool: {name}")

def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id, method = req.get("id"), req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "consul-mcp", "version": "0.1.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params", {})
        try:
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(_dispatch_tool(p.get("name", ""), p.get("arguments", {})), indent=2)}]}}
        except Exception as exc:
            logger.exception("Tool failed")
            return {"jsonrpc": "2.0", "id": req_id, "result": {"isError": True, "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}]}}
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

def main() -> None:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--http", action="store_true")
    parser.add_argument("--host", default=os.environ.get("MCP_HTTP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MCP_HTTP_PORT", "8000")))
    args, _ = parser.parse_known_args()
    logging.basicConfig(stream=sys.stderr, level=getattr(logging, os.environ.get("LOG_LEVEL", "WARNING").upper(), logging.WARNING))
    if args.http or os.environ.get("MCP_TRANSPORT", "").strip().lower() == "http":
        serve_http(server_name="consul-mcp", tools_count=len(TOOLS), rpc_handler=handle_rpc_request, host=args.host, port=args.port)
        return
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_rpc_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
