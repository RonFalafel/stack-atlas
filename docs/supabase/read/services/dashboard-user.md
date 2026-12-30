# Dashboard user

Someone who opens the dashboard. The gateway asks for one shared user name and password; there are no personal accounts.

- Where: Clients
- Aliases: admin, developer
- Proof: supabase/docker/volumes/api/envoy/lds.template.yaml:826@e62ad28740

## Sends

- `GET / (basic auth)` (http) to [api-gw](api-gw.md), live. Every path that is not an API path is the dashboard.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:783-786@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:826@e62ad28740`
- `https://{your domain}/ (basic auth)` (https) to [tls-proxy](tls-proxy.md), partial. With a proxy, the dashboard has your domain too. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/docker-compose.caddy.yml:18@e62ad28740`, `supabase/docker/volumes/proxy/caddy/Caddyfile:9-15@e62ad28740`
