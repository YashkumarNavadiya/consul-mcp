import json, os
from pathlib import Path
from unittest.mock import patch
from consul_mcp.oauth_pkce import TokenStore
from consul_mcp.server import TOOLS, handle_rpc_request

def test_ping_and_oauth(tmp_path: Path):
    assert handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "ping"})["result"] == {}
    assert len(handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]) == len(TOOLS)
    tf = tmp_path / "oauth.json"
    TokenStore(tf).save({"access_token": "tok", "expires_in": 3600})
    with patch.dict(os.environ, {"CONSUL_OAUTH_TOKEN_FILE": str(tf)}, clear=False):
        r = handle_rpc_request({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "consul_oauth", "arguments": {"action": "status"}}})
    assert json.loads(r["result"]["content"][0]["text"])["has_cached_token"] is True
