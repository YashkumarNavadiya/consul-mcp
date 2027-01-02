# consul-mcp

[![Consul MCP server](https://mcprush.com/badge/yashkumarnavadiya-consul-mcp/card.svg)](https://mcprush.com/to/yashkumarnavadiya-consul-mcp?ref=badge)
[![PyPI](https://img.shields.io/pypi/v/consul-mcp.svg)](https://pypi.org/project/consul-mcp/) [![CI](https://github.com/YashkumarNavadiya/consul-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/YashkumarNavadiya/consul-mcp/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![MCP Registry](https://img.shields.io/badge/MCP_Registry-Published-38bdf8.svg)](https://registry.modelcontextprotocol.io/)

Zero-dependency MCP server for HashiCorp Consul KV, services, and health checks.

## Highlights

- **Zero runtime dependencies** — pure Python standard library (`urllib`, `json`, `subprocess`, `ssl`), minimal supply-chain footprint.
- **Token-efficient output** — compact structured JSON responses designed to conserve LLM context.
- **Dual transport** — `stdio` (default for desktop clients) and `--http` (Streamable HTTP on `127.0.0.1:8000/mcp`).
- **Token-first + optional Enterprise SSO** — works immediately with static API tokens, with optional OAuth 2.1 + PKCE (`0600` local token cache).

## Quickstart & Client Configuration

### Claude Desktop / Cursor / VS Code (`uvx`)

```json
{
  "mcpServers": {
    "consul": {
      "command": "uvx",
      "args": [
        "consul-mcp"
      ],
      "env": {
        "CONSUL_HTTP_TOKEN": "your-consul-http-token",
        "CONSUL_URL": "your-consul-url"
      }
    }
  }
}
```

### CLI Usage (`pip` / `pipx`)

```bash
pip install consul-mcp
consul-mcp           # stdio (default)
consul-mcp --http    # Streamable HTTP on 127.0.0.1:8000/mcp
```

## Tools (7)

| Tool | Description | Parameters |
|---|---|---|
| `consul_leader` | Get Consul Raft leader and peers status | — |
| `consul_services` | List catalog services or inspect service health | `service` |
| `consul_nodes` | List Consul catalog nodes and members | — |
| `consul_kv` | Read, write, or delete Consul KV keys (delete requires confirm=true) | `action`*, `key`*, `value`, `confirm` |
| `consul_health` | Query Consul health checks by state (any, passing, warning, critical) | `state` |
| `consul_datacenters` | List known Consul datacenters | — |
| `consul_oauth` | Manage optional OAuth 2.1 + PKCE SSO (status, login, logout) | `action`* |

*Parameters marked with `*` are required.*

## Environment Variables

| Variable | Required | Secret | Description |
|---|---|---|---|
| `CONSUL_URL` | No | No | Base URL (default http://127.0.0.1:8500) |
| `CONSUL_HTTP_TOKEN` | No | Yes | Default API token for consul-mcp |
| `CONSUL_VERIFY_SSL` | No | No | Verify TLS certificates (default true) |
| `CONSUL_OAUTH_CLIENT_ID` | No | No | OAuth 2.1 + PKCE client ID |
| `CONSUL_OAUTH_AUTH_URL` | No | No | OAuth 2.1 authorization URL |
| `CONSUL_OAUTH_TOKEN_URL` | No | No | OAuth 2.1 token URL |
| `CONSUL_OAUTH_TOKEN` | No | Yes | Direct OAuth Bearer token |

## Enterprise SSO (OAuth 2.1 + PKCE) — Optional

Static API key / token auth remains the **default** — if you configure your standard API token env var, no OAuth setup is required.

For enterprise SSO (Okta, Microsoft Entra ID, Google Workspace, Ping, or native OIDC), configure:

```bash
export CONSUL_OAUTH_CLIENT_ID="your-public-client-id"
export CONSUL_OAUTH_AUTH_URL="https://sso.example.com/oauth2/authorize"
export CONSUL_OAUTH_TOKEN_URL="https://sso.example.com/oauth2/token"
export CONSUL_OAUTH_SCOPE="openid profile email"  # optional
```

Then invoke the `consul_oauth` tool with `{"action": "login"}` to complete browser PKCE login (tokens are cached locally with `0600` permissions and auto-refreshed), or pass a gateway-issued token via `CONSUL_OAUTH_TOKEN`.

## Security & License

- Scanned with `bandit` and tested with `pytest` on every commit via GitHub Actions CI.
- Dependabot vulnerability alerts and automated security updates enabled.
- **License:** MIT — see [LICENSE](LICENSE).

<!-- mcp-name: io.github.YashkumarNavadiya/consul-mcp -->
