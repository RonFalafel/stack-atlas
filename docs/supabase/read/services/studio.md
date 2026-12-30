# Studio

The web dashboard: table editor, SQL editor, users, buckets, logs. Its server side does the work: SQL goes through postgres-meta, everything else through the gateway with the service role key. Saved SQL snippets are files in volumes/snippets.

- Where: Supabase containers / Dashboard
- Repo: supabase
- Runs: supabase/studio:2026.12.21, port 3000
- Aliases: supabase-studio, dashboard
- Proof: supabase/docker/docker-compose.yml:15@e62ad28740, supabase/docker/docker-compose.yml:68@e62ad28740, supabase/apps/studio/lib/api/snippets.utils.ts:378@e62ad28740

## Gets

- `/* (all other paths)` (http) from [tls-proxy](tls-proxy.md), partial. The dashboard is reached directly here, not through the gateway. The proxy asks for the password instead. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/volumes/proxy/caddy/Caddyfile:14@e62ad28740`, `supabase/docker/volumes/proxy/caddy/Caddyfile:9@e62ad28740`
- `/* (all other paths)` (http) from [api-gw](api-gw.md), live. Whatever no other rule wants.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:783-786@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:219-220@e62ad28740`
- `POST /api/mcp` (http) from [api-gw](api-gw.md), off. Refused at the gateway until you allow an address.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:734@e62ad28740`, `supabase/apps/studio/routes/api/mcp/index.ts:39@e62ad28740`
- `/app/edge-functions` (file) from [function-files](function-files.md), live. studio comes and takes it.
  - Proof: `supabase/docker/docker-compose.yml:69@e62ad28740`, `supabase/apps/studio/lib/api/self-hosted/functions/fileSystemStore.ts:40@e62ad28740`

## Sends

- `POST /query, GET /generators/typescript` (http) to [meta](meta.md), live. The table editor, the SQL editor and the policy pages all become SQL here. The connection string travels encrypted in a header, with a key that both containers know.
  - Proof: `supabase/apps/studio/lib/api/self-hosted/query.ts:37@e62ad28740`, `supabase/apps/studio/lib/api/self-hosted/generate-types.ts:40@e62ad28740`, `supabase/docker/docker-compose.yml:36@e62ad28740`, `postgres-meta/src/server/routes/index.ts:30@125e267b69`, `postgres-meta/src/server/routes/query.ts:27@125e267b69`
  - Example, Request: `POST http://meta:8080/query` {"query": "select count(*) from public.todos"}
  - Example, Answer: `200 OK` [{"count": 42}]
- `/auth/v1/admin/users, /storage/v1/bucket, /rest/v1/, /graphql/v1, /functions/v1/{function}` (http) to [api-gw](api-gw.md), live. Studio is a client like your app, only with the service role key, which passes every rule.
  - Proof: `supabase/apps/studio/lib/api/self-hosted-admin.ts:19@e62ad28740`, `supabase/apps/studio/routes/api/platform/auth/$ref/users/index.ts:13@e62ad28740`, `supabase/apps/studio/routes/api/platform/storage/$ref/buckets/index.ts:53@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/api/rest.ts:9@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/api/graphql.ts:13@e62ad28740`, `supabase/apps/studio/routes/api/edge-functions/test.ts:65@e62ad28740`, `supabase/docker/docker-compose.yml:54@e62ad28740`
- `GET /api/endpoints/query/logs.all` (http) to [analytics](analytics.md), partial. The log pages of the dashboard ask with SQL in the BigQuery dialect, and get log lines back. Only with docker-compose.logs.yml.
  - Proof: `supabase/apps/studio/lib/api/self-hosted/logs.ts:35@e62ad28740`, `logflare/lib/logflare_web/router.ex:560@c2868618d8`, `supabase/docker/docker-compose.logs.yml:16@e62ad28740`
- `POST /api/backends, POST /api/rules` (http) to [analytics](analytics.md), partial. Sends a copy of the logs to a place of your choice. Only with docker-compose.logs.yml.
  - Proof: `supabase/apps/studio/routes/api/platform/projects/$ref/analytics/log-drains.ts:56@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/analytics/log-drains.ts:67@e62ad28740`, `logflare/lib/logflare_web/router.ex:513@c2868618d8`
- `language model call (Vercel AI SDK)` (http) to [openai](openai.md), partial. Only when OPENAI_API_KEY is set.
  - Proof: `supabase/apps/studio/lib/ai/model.ts:66@e62ad28740`, `supabase/apps/studio/routes/api/ai/sql/generate-v4.ts:135@e62ad28740`
