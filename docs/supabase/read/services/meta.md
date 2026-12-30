# postgres-meta

An HTTP API over the database for the dashboard: lists and changes tables, roles and policies, runs SQL, and generates TypeScript types.

- Where: Supabase containers / Dashboard
- Repo: postgres-meta
- Runs: supabase/postgres-meta:v1.1.1, port 8080
- Aliases: pg-meta, supabase-meta
- Proof: supabase/docker/docker-compose.yml:451@e62ad28740, postgres-meta/src/server/routes/index.ts:73@125e267b69

## Gets

- `/pg/*` (http) from [api-gw](api-gw.md), off. Open only to the service role key. The route is open, but nothing in these repos calls it. Studio goes to postgres-meta directly.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:669-674@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:186-187@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:1373@e62ad28740`
- `POST /query, GET /generators/typescript` (http) from [studio](studio.md), live. The table editor, the SQL editor and the policy pages all become SQL here. The connection string travels encrypted in a header, with a key that both containers know.
  - Proof: `supabase/apps/studio/lib/api/self-hosted/query.ts:37@e62ad28740`, `supabase/apps/studio/lib/api/self-hosted/generate-types.ts:40@e62ad28740`, `supabase/docker/docker-compose.yml:36@e62ad28740`, `postgres-meta/src/server/routes/index.ts:30@125e267b69`, `postgres-meta/src/server/routes/query.ts:27@125e267b69`
  - Example, Request: `POST http://meta:8080/query` {"query": "select count(*) from public.todos"}
  - Example, Answer: `200 OK` [{"count": 42}]

## Sends

- `pg_catalog, and any SQL from the dashboard` (sql) to [db](db.md), live. A new connection for each request, as the user postgres.
  - Proof: `postgres-meta/src/lib/db.ts:110@125e267b69`, `postgres-meta/src/lib/db.ts:51@125e267b69`, `supabase/docker/docker-compose.yml:474@e62ad28740`, `supabase/docker/docker-compose.yml:43@e62ad28740`
