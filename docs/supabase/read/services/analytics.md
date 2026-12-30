# Logflare

Keeps the logs and answers the questions of the dashboard's log pages. Without its compose file the dashboard hides those pages.

- Where: Supabase containers / Logs (optional)
- Repo: logflare
- Runs: supabase/logflare:1.56.0, port 4000, only with docker-compose.logs.yml
- Aliases: analytics, supabase-analytics
- Proof: supabase/docker/docker-compose.logs.yml:19@e62ad28740, supabase/docker/docker-compose.yml:63@e62ad28740

## Gets

- `GET /api/endpoints/query/logs.all` (http) from [studio](studio.md), partial. The log pages of the dashboard ask with SQL in the BigQuery dialect, and get log lines back. Only with docker-compose.logs.yml.
  - Proof: `supabase/apps/studio/lib/api/self-hosted/logs.ts:35@e62ad28740`, `logflare/lib/logflare_web/router.ex:560@c2868618d8`, `supabase/docker/docker-compose.logs.yml:16@e62ad28740`
- `POST /api/backends, POST /api/rules` (http) from [studio](studio.md), partial. Sends a copy of the logs to a place of your choice. Only with docker-compose.logs.yml.
  - Proof: `supabase/apps/studio/routes/api/platform/projects/$ref/analytics/log-drains.ts:56@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/analytics/log-drains.ts:67@e62ad28740`, `logflare/lib/logflare_web/router.ex:513@c2868618d8`
- `POST /api/logs?source_name={source}` (http) from [vector](vector.md), partial. One source per service, such as gotrue.logs.prod for Auth. The gateway's log goes to cloudflare.logs.prod, a name from the hosted platform. Only with docker-compose.logs.yml.
  - Proof: `supabase/docker/volumes/logs/vector.yml:238@e62ad28740`, `logflare/lib/logflare_web/router.ex:598-603@c2868618d8`, `supabase/docker/volumes/logs/vector.yml:332@e62ad28740`
  - Example, Request: `POST /api/logs?source_name=gotrue.logs.prod` [{"project": "default", "appname": "supabase-auth", "event_message": "{\"level\":\"info\",\"msg\":\"request completed\",\"path\":\"/token\",\"status\":200}", "timestamp": "2026-01-05T09:12:44Z"}]

## Sends

- `_analytics.log_events_{source token}` (sql) to [internal-db](internal-db.md), partial. Only with docker-compose.logs.yml. BigQuery can take its place.
  - Proof: `logflare/lib/logflare/backends/adaptor/postgres_adaptor/pg_repo.ex:103@c2868618d8`, `logflare/lib/logflare/backends/adaptor/postgres_adaptor/pg_repo.ex:50@c2868618d8`, `supabase/docker/docker-compose.logs.yml:64@e62ad28740`, `supabase/docker/docker-compose.logs.yml:43@e62ad28740`
