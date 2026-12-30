# TLS proxy

Adds HTTPS with a certificate in front of the gateway. API paths go to the gateway, everything else goes straight to the dashboard.

- Where: Supabase containers / Front door
- Repo: supabase
- Runs: only with docker-compose.caddy.yml or docker-compose.nginx.yml
- Aliases: caddy, nginx
- Proof: supabase/docker/docker-compose.caddy.yml:12@e62ad28740, supabase/docker/docker-compose.nginx.yml:12@e62ad28740

## Gets

- `https://{your domain}/*` (https) from [app](app.md), partial. With a proxy the app uses your domain, and the gateway opens no port of its own. Only with docker-compose.caddy.yml or docker-compose.nginx.yml.
  - Proof: `supabase/docker/docker-compose.caddy.yml:18@e62ad28740`, `supabase/docker/docker-compose.caddy.yml:7@e62ad28740`
- `https://{your domain}/ (basic auth)` (https) from [dashboard-user](dashboard-user.md), partial. With a proxy, the dashboard has your domain too. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/docker-compose.caddy.yml:18@e62ad28740`, `supabase/docker/volumes/proxy/caddy/Caddyfile:9-15@e62ad28740`

## Sends

- `/auth/v1, /rest/v1, /graphql/v1, /realtime/v1, /storage/v1, /functions/v1, /mcp, /sso` (http) to [api-gw](api-gw.md), partial. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/volumes/proxy/caddy/Caddyfile:5@e62ad28740`, `supabase/docker/volumes/proxy/nginx/supabase-nginx.conf.tpl:48@e62ad28740`
- `/* (all other paths)` (http) to [studio](studio.md), partial. The dashboard is reached directly here, not through the gateway. The proxy asks for the password instead. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/volumes/proxy/caddy/Caddyfile:14@e62ad28740`, `supabase/docker/volumes/proxy/caddy/Caddyfile:9@e62ad28740`
