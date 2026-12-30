# PostgREST

Turns an HTTP request into one SQL statement and the answer into JSON. It has no rules of its own: it switches to the user's database role, and the row level security in Postgres decides which rows come back.

- Where: Supabase containers / App services
- Repo: postgrest
- Runs: postgrest/postgrest:v14.18, port 3000
- Aliases: postgrest, data API, supabase-rest
- Proof: supabase/docker/docker-compose.yml:267@e62ad28740, postgrest/src/library/PostgREST/Query/PreQuery.hs:55@833d873959

## Gets

- `LISTEN pgrst` (notify) from [db](db.md), live. PostgREST keeps the list of tables in memory. After a change of the schema, a message on this channel makes it read the list again. Who sends it is a trigger in the supabase/postgres image, whose code is not in these repos. rest comes and takes it.
  - Proof: `postgrest/src/library/PostgREST/AppState/Reload.hs:273@833d873959`, `postgrest/src/library/PostgREST/AppState/Reload.hs:301@833d873959`, `postgrest/src/library/PostgREST/Config.hs:301@833d873959`
- `GET /{table}, POST /{table}, POST /rpc/{function}` (http) from [api-gw](api-gw.md), live. /rest/v1/ becomes /. The list of all tables, at exactly /rest/v1/, is open only to the service role key.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:51-52@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:533-538@e62ad28740`, `postgrest/src/library/PostgREST/App.hs:163@833d873959`, `supabase/docker/volumes/api/envoy/lds.template.yaml:498-503@e62ad28740`
- `POST /rpc/graphql` (http) from [api-gw](api-gw.md), live. /graphql/v1 is not a service of its own. It becomes a call of the function graphql in the schema graphql_public. The function comes from the pg_graphql extension in the Postgres image, whose code is not in these repos.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:551-556@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:565@e62ad28740`

## Sends

- `one transaction: set role and claims, then the query` (sql) to [db](db.md), live. It logs in as authenticator, which may do nothing, and becomes anon, authenticated or service_role for this one transaction.
  - Proof: `postgrest/src/library/PostgREST/MainTx.hs:95@833d873959`, `postgrest/src/library/PostgREST/Query/PreQuery.hs:55@833d873959`, `supabase/docker/docker-compose.yml:281@e62ad28740`
  - Example, What Postgres gets (shortened): `as authenticator` BEGIN READ ONLY;
select set_config('search_path', '"public"', true),
       set_config('role', 'authenticated', true),
       set_config('request.jwt.claims', '{"sub":"11111111-…","role":"authenticated"}', true);
select id, title from public.todos where done = false;
COMMIT;
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:35@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
