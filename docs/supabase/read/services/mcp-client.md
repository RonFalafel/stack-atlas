# AI assistant

A coding assistant that could run SQL through the dashboard's MCP server. The gateway refuses it until someone allows their own address.

- Where: Clients
- Aliases: MCP client, Cursor, Claude
- Proof: supabase/docker/volumes/api/envoy/lds.template.yaml:753@e62ad28740

## Sends

- `POST /mcp` (http) to [api-gw](api-gw.md), off. The gateway refuses everybody until you allow an address in lds.template.yaml.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:731-734@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:753-762@e62ad28740`
