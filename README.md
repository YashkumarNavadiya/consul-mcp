# consul-mcp

[![consul-mcp MCP server](https://mcprush.com/badge/consul-mcp/card.svg)](https://mcprush.com/to/consul-mcp?ref=badge)

Zero-dependency MCP server for HashiCorp Consul KV, services, and health checks.

## Quickstart

```bash
pip install consul-mcp
consul-mcp           # stdio (default)
consul-mcp --http    # Streamable HTTP on 127.0.0.1:8000/mcp
```

## Tools (7)

- `consul_leader` — Get Consul Raft leader and peers status
- `consul_services` — List catalog services or inspect service health
- `consul_nodes` — List Consul catalog nodes and members
- `consul_kv` — Read, write, or delete Consul KV keys (delete requires confirm=true)
- `consul_health` — Query Consul health checks by state (any, passing, warning, critical)
- `consul_datacenters` — List known Consul datacenters
- `consul_oauth` — Manage optional OAuth 2.1 + PKCE SSO (status, login, logout)

## Environment Variables

- `CONSUL_URL`: Base URL (default http://127.0.0.1:8500)
- `CONSUL_HTTP_TOKEN`: Default API token for consul-mcp
- `CONSUL_VERIFY_SSL`: Verify TLS certificates (default true)
- `CONSUL_OAUTH_CLIENT_ID`: OAuth 2.1 + PKCE client ID
- `CONSUL_OAUTH_AUTH_URL`: OAuth 2.1 authorization URL
- `CONSUL_OAUTH_TOKEN_URL`: OAuth 2.1 token URL
- `CONSUL_OAUTH_TOKEN`: Direct OAuth Bearer token

<!-- mcp-name: io.github.YashkumarNavadiya/consul-mcp -->
