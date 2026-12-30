# Realtime

Keeps the WebSockets of the apps. It sends them changed rows, messages from other clients (broadcast) and who is online (presence). The container's name matters: Realtime reads its tenant, realtime-dev, from the host name.

- Where: Supabase containers / App services
- Repo: realtime
- Runs: supabase/realtime:v2.190.20, port 4000
- Aliases: realtime-dev.supabase-realtime
- Proof: supabase/docker/docker-compose.yml:301@e62ad28740, realtime/lib/realtime_web/endpoint.ex:14@03579cd5d2, supabase/docker/docker-compose.yml:303@e62ad28740

## Gets

- `START_REPLICATION realtime.messages` (replication) from [db](db.md), live. Rows that you put into realtime.messages, for example in a trigger, go out as broadcasts. realtime comes and takes it.
  - Proof: `realtime/lib/realtime/tenants/replication_connection.ex:82@03579cd5d2`, `realtime/lib/realtime/tenants/replication_connection.ex:343@03579cd5d2`, `realtime/lib/realtime/tenants/replication_connection.ex:366@03579cd5d2`
- `GET /socket/websocket (phx_join)` (websocket) from [api-gw](api-gw.md), live. The gateway sets the host to realtime-dev.supabase-realtime, because Realtime finds its tenant in the host name.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:650-657@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:88-89@e62ad28740`, `realtime/lib/realtime_web/endpoint.ex:14@03579cd5d2`, `realtime/lib/realtime_web/channels/user_socket.ex:204@03579cd5d2`
- `POST /api/broadcast/{topic}/events/{event}` (http) from [api-gw](api-gw.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:631-636@e62ad28740`, `realtime/lib/realtime_web/router.ex:131@03579cd5d2`

## Sends

- `realtime.subscription` (sql) to [db](db.md), live. One row per listener, with its filter and the claims of its token, so that Postgres can check its rights for each change.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/subscriptions.ex:115@03579cd5d2`
- `_realtime.tenants, _realtime.extensions` (sql) to [db](db.md), live. At the start it writes a tenant, realtime-dev, that points back at the same database.
  - Proof: `realtime/priv/repo/seeds.exs:48@03579cd5d2`, `realtime/run.sh:49@03579cd5d2`, `supabase/docker/docker-compose.yml:327@e62ad28740`
- `realtime.list_changes()` (sql) to [db](db.md), live. Realtime asks for new changes every 100 ms. The function reads the write-ahead log and answers with the changed rows and who may see each.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/replications.ex:123-124@03579cd5d2`, `realtime/lib/extensions/postgres_cdc_rls/replications.ex:139@03579cd5d2`, `realtime/priv/repo/seeds.exs:41@03579cd5d2`
  - Example, One row that comes back: `realtime.list_changes()` {"type": "INSERT", "schema": "public", "table": "todos", "record": {"id": 8, "title": "Call the bank", "done": false}, "commit_timestamp": "2026-01-05T09:12:44Z", "subscription_ids": ["aaaaaaaa-1111-4222-8333-bbbbbbbbbbbb"]}
- `postgres_changes, broadcast, presence_diff` (websocket) to [api-gw](api-gw.md), live. Back on the same socket that the app opened.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/fastlane_sender.ex:88@03579cd5d2`, `realtime/lib/extensions/postgres_cdc_rls/fastlane_sender.ex:67@03579cd5d2`, `realtime/lib/realtime_web/channels/realtime_channel/fastlane_sender.ex:211@03579cd5d2`
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:36@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
