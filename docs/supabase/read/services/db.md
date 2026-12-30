# Postgres

Your tables, and a schema for each service: auth, storage, realtime. Each service logs in with its own database user. Row level security here is what protects the data, whichever way a request comes in.

- Where: Data
- Runs: supabase/postgres:17.6.1.136, port 5432 inside only
- Aliases: supabase-db, database, postgres
- Proof: supabase/docker/docker-compose.yml:524@e62ad28740, supabase/docker/volumes/db/roles.sql:4-8@e62ad28740

## Gets

- `auth.users, auth.identities, auth.sessions, auth.refresh_tokens` (sql) from [auth](auth.md), live. Its own schema, with its own database user, supabase_auth_admin.
  - Proof: `auth/internal/storage/dial.go:41@7912aac23d`, `auth/internal/api/signup.go:396@7912aac23d`, `supabase/docker/docker-compose.yml:143@e62ad28740`
- `select {hook}(event)` (sql) from [auth](auth.md), partial. Calls a function of yours in the database, for example to add a claim to each token. Off until you remove the comment signs in the compose file.
  - Proof: `auth/internal/hooks/hookspgfunc/hookspgfunc.go:97@7912aac23d`, `supabase/docker/docker-compose.yml:250@e62ad28740`
- `SUPABASE_DB_URL` (postgres) from [functions](functions.md), partial. Skips the gateway and row level security. Every function gets the address. Whether it uses it is up to your code.
  - Proof: `supabase/docker/docker-compose.yml:509@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:441@e62ad28740`
- `pg_catalog, and any SQL from the dashboard` (sql) from [meta](meta.md), live. A new connection for each request, as the user postgres.
  - Proof: `postgres-meta/src/lib/db.ts:110@125e267b69`, `postgres-meta/src/lib/db.ts:51@125e267b69`, `supabase/docker/docker-compose.yml:474@e62ad28740`, `supabase/docker/docker-compose.yml:43@e62ad28740`
- `one transaction: set role and claims, then the query` (sql) from [rest](rest.md), live. It logs in as authenticator, which may do nothing, and becomes anon, authenticated or service_role for this one transaction.
  - Proof: `postgrest/src/library/PostgREST/MainTx.hs:95@833d873959`, `postgrest/src/library/PostgREST/Query/PreQuery.hs:55@833d873959`, `supabase/docker/docker-compose.yml:281@e62ad28740`
  - Example, What Postgres gets (shortened): `as authenticator` BEGIN READ ONLY;
select set_config('search_path', '"public"', true),
       set_config('role', 'authenticated', true),
       set_config('request.jwt.claims', '{"sub":"11111111-…","role":"authenticated"}', true);
select id, title from public.todos where done = false;
COMMIT;
- `realtime.subscription` (sql) from [realtime](realtime.md), live. One row per listener, with its filter and the claims of its token, so that Postgres can check its rights for each change.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/subscriptions.ex:115@03579cd5d2`
- `_realtime.tenants, _realtime.extensions` (sql) from [realtime](realtime.md), live. At the start it writes a tenant, realtime-dev, that points back at the same database.
  - Proof: `realtime/priv/repo/seeds.exs:48@03579cd5d2`, `realtime/run.sh:49@03579cd5d2`, `supabase/docker/docker-compose.yml:327@e62ad28740`
- `realtime.list_changes()` (sql) from [realtime](realtime.md), live. Realtime asks for new changes every 100 ms. The function reads the write-ahead log and answers with the changed rows and who may see each.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/replications.ex:123-124@03579cd5d2`, `realtime/lib/extensions/postgres_cdc_rls/replications.ex:139@03579cd5d2`, `realtime/priv/repo/seeds.exs:41@03579cd5d2`
  - Example, One row that comes back: `realtime.list_changes()` {"type": "INSERT", "schema": "public", "table": "todos", "record": {"id": 8, "title": "Call the bank", "done": false}, "commit_timestamp": "2026-01-05T09:12:44Z", "subscription_ids": ["aaaaaaaa-1111-4222-8333-bbbbbbbbbbbb"]}
- `storage.objects, storage.buckets` (sql) from [storage](storage.md), live. Before the bytes are written it tries the insert as the user and rolls it back. That is the permission check. After the upload it writes the real row.
  - Proof: `storage/src/storage/uploader.ts:98@4b969ca624`, `storage/src/storage/uploader.ts:342@4b969ca624`, `storage/src/storage/database/pg.ts:1580@4b969ca624`, `supabase/docker/docker-compose.yml:398@e62ad28740`
- `db:5432` (postgres) from [pgbouncer](pgbouncer.md), partial. Only with docker-compose.pgbouncer.yml.
  - Proof: `supabase/docker/docker-compose.pgbouncer.yml:44@e62ad28740`
- `db:5432` (postgres) from [supavisor](supavisor.md), live. 
  - Proof: `supavisor/lib/supavisor/db_handler.ex:323@a51e2e3549`, `supabase/docker/volumes/pooler/pooler.exs:11@e62ad28740`
- `pgbouncer.get_auth()` (sql) from [supavisor](supavisor.md), live. Supavisor has no passwords of its own. It asks for the hash of whoever connects.
  - Proof: `supavisor/lib/supavisor/auth_query.ex:107@a51e2e3549`, `supabase/docker/volumes/pooler/pooler.exs:15@e62ad28740`

## Sends

- `LISTEN pgrst` (notify) to [rest](rest.md), live. PostgREST keeps the list of tables in memory. After a change of the schema, a message on this channel makes it read the list again. Who sends it is a trigger in the supabase/postgres image, whose code is not in these repos. rest comes and takes it.
  - Proof: `postgrest/src/library/PostgREST/AppState/Reload.hs:273@833d873959`, `postgrest/src/library/PostgREST/AppState/Reload.hs:301@833d873959`, `postgrest/src/library/PostgREST/Config.hs:301@833d873959`
- `START_REPLICATION realtime.messages` (replication) to [realtime](realtime.md), live. Rows that you put into realtime.messages, for example in a trigger, go out as broadcasts. realtime comes and takes it.
  - Proof: `realtime/lib/realtime/tenants/replication_connection.ex:82@03579cd5d2`, `realtime/lib/realtime/tenants/replication_connection.ex:343@03579cd5d2`, `realtime/lib/realtime/tenants/replication_connection.ex:366@03579cd5d2`
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:39@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
- `supabase_functions.http_request()` (webhook) to [webhook-receiver](webhook-receiver.md), partial. A trigger on your table. The pg_net extension sends the request, and the trigger gets only a request id back, not the answer. Only for tables where you create a webhook.
  - Proof: `supabase/docker/volumes/db/webhooks.sql:69@e62ad28740`, `supabase/docker/volumes/db/webhooks.sql:77-81@e62ad28740`, `supabase/docker/volumes/db/webhooks.sql:84@e62ad28740`
