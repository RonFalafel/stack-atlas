# Vector

Reads what the containers print, through the Docker socket, and sends it to Logflare. Seven containers have a route. What Studio, postgres-meta, Supavisor and imgproxy print is read and then dropped.

- Where: Supabase containers / Logs (optional)
- Runs: timberio/vector:0.62.0, only with docker-compose.logs.yml
- Aliases: supabase-vector
- Proof: supabase/docker/docker-compose.logs.yml:75@e62ad28740, supabase/docker/volumes/logs/vector.yml:33-39@e62ad28740

## Gets

- `stdout of the container` (docker logs) from [api-gw](api-gw.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:33@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [auth](auth.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:34@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [rest](rest.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:35@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [realtime](realtime.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:36@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [storage](storage.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:37@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [functions](functions.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:38@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `stdout of the container` (docker logs) from [db](db.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:39@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`

## Sends

- `POST /api/logs?source_name={source}` (http) to [analytics](analytics.md), partial. One source per service, such as gotrue.logs.prod for Auth. The gateway's log goes to cloudflare.logs.prod, a name from the hosted platform. Only with docker-compose.logs.yml.
  - Proof: `supabase/docker/volumes/logs/vector.yml:238@e62ad28740`, `logflare/lib/logflare_web/router.ex:598-603@c2868618d8`, `supabase/docker/volumes/logs/vector.yml:332@e62ad28740`
  - Example, Request: `POST /api/logs?source_name=gotrue.logs.prod` [{"project": "default", "appname": "supabase-auth", "event_message": "{\"level\":\"info\",\"msg\":\"request completed\",\"path\":\"/token\",\"status\":200}", "timestamp": "2026-01-05T09:12:44Z"}]
