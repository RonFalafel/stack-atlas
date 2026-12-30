# API gateway

The one address of the whole stack. It checks the API key, turns a new sb_ key into the token that the services understand, cuts the prefix (/rest/v1) and passes the request on. Kong can take its place with docker-compose.kong.yml.

- Where: Supabase containers / Front door
- Repo: supabase
- Runs: envoyproxy/envoy:v1.39.6, port 8000
- Aliases: envoy, kong, supabase-envoy
- Proof: supabase/docker/docker-compose.yml:73@e62ad28740, supabase/docker/volumes/api/envoy/lds.template.yaml:907@e62ad28740, supabase/docker/volumes/api/envoy/lds.template.yaml:975@e62ad28740

## Gets

- `SUPABASE_URL: /rest/v1, /auth/v1, /storage/v1` (http) from [functions](functions.md), partial. Inside a function, supabase-js works as in the app: back in through the front door. Every function gets the address and the keys. Whether it uses them is up to your code.
  - Proof: `supabase/docker/docker-compose.yml:501@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:441@e62ad28740`
- `postgres_changes, broadcast, presence_diff` (websocket) from [realtime](realtime.md), live. Back on the same socket that the app opened.
  - Proof: `realtime/lib/extensions/postgres_cdc_rls/fastlane_sender.ex:88@03579cd5d2`, `realtime/lib/extensions/postgres_cdc_rls/fastlane_sender.ex:67@03579cd5d2`, `realtime/lib/realtime_web/channels/realtime_channel/fastlane_sender.ex:211@03579cd5d2`
- `GET /rest/v1/{table}, POST /rest/v1/{table}, POST /rest/v1/rpc/{function}` (http) from [app](app.md), live. supabase.from('todos').select() becomes one HTTP request. The filters are in the URL. The gateway answers 401 when the API key is missing or wrong.
  - Proof: `supabase-js/packages/core/postgrest-js/src/PostgrestBuilder.ts:273@1da566e46d`, `supabase-js/packages/core/supabase-js/src/lib/fetch.ts:103@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:533-538@e62ad28740`
  - Example, In the app: `supabase-js` await supabase
  .from('todos')
  .select('id, title')
  .eq('done', false)
  - Example, Request: `GET /rest/v1/todos?select=id%2Ctitle&done=eq.false` apikey: <publishable key>
Authorization: Bearer <the user's JWT>
  - Example, Answer: `200 OK` [{"id": 7, "title": "Water the plants"}]
- `POST /auth/v1/signup, POST /auth/v1/token, GET /auth/v1/verify, GET /auth/v1/user` (http) from [app](app.md), live. Sign-up, sign-in, refresh of the session, and the link from the confirmation mail. The link works without an API key, because a mail client can't send one.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:1046@1da566e46d`, `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:1243@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:64-67@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:480-485@e62ad28740`
  - Example, Request: `POST /auth/v1/signup` {"email": "ada at example.com", "password": "<password>", "data": {"first_name": "Ada"}}
  - Example, Answer, mail not confirmed yet: `200 OK` {"id": "11111111-2222-4333-8444-555555555555", "role": "authenticated", "confirmation_sent_at": "2026-01-05T09:00:00Z"}
- `GET /realtime/v1/websocket (phx_join)` (websocket) from [app](app.md), live. One WebSocket for all channels. The app joins a channel and says which tables and which rows it wants to hear about.
  - Proof: `supabase-js/packages/core/realtime-js/src/phoenix/socketAdapter.ts:23@1da566e46d`, `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:441@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:650-655@e62ad28740`
  - Example, Message on the socket: `phx_join realtime:todos` {"config": {"postgres_changes": [{"event": "INSERT", "schema": "public", "table": "todos"}], "private": false}, "access_token": "<the user's JWT>"}
- `POST /realtime/v1/api/broadcast/{topic}/events/{event}` (http) from [app](app.md), live. Sends one message to a channel with a plain request, for code that has no open socket.
  - Proof: `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:972@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:631-636@e62ad28740`
- `POST /storage/v1/object/{bucket}/{path}, GET /storage/v1/object/public/{bucket}/{path}` (http) from [app](app.md), live. The gateway does not check the API key here. Storage checks the token itself, so that public files and signed links work without one.
  - Proof: `supabase-js/packages/core/storage-js/src/packages/StorageFileApi.ts:139-141@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
  - Example, Request: `POST /storage/v1/object/avatars/ada/cat.png` Authorization: Bearer <the user's JWT>
content-type: image/png
x-upsert: false

<the bytes>
  - Example, Answer: `200 OK` {"Id": "99999999-8888-4777-8666-555555555555", "Key": "avatars/ada/cat.png"}
- `GET /storage/v1/render/image/public/{bucket}/{path}` (http) from [app](app.md), live. The same file, with a width, height or quality in the URL.
  - Proof: `supabase-js/packages/core/storage-js/src/packages/StorageFileApi.ts:1108@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
- `POST /functions/v1/{function}` (http) from [app](app.md), live. supabase.functions.invoke('hello'). CORS and the token are left to the function's side.
  - Proof: `supabase-js/packages/core/functions-js/src/FunctionsClient.ts:284@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:412-417@e62ad28740`
- `GET /auth/v1/authorize, GET /auth/v1/callback` (http) from [app](app.md), partial. The browser is sent to the provider, and the provider sends it back to /callback. Both pass without an API key. Off until you set up a provider.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:4900@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:122-125@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:93-96@e62ad28740`
- `GET /auth/v1/.well-known/jwks.json` (http) from [app](app.md), partial. getClaims() checks a token inside the app, with the public key from here, so it needs no call for each check. Only after you turn on GOTRUE_JWT_KEYS. With the default shared secret, getClaims() asks /user instead.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:6666@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:151-154@e62ad28740`
- `/auth/v1, /rest/v1, /graphql/v1, /realtime/v1, /storage/v1, /functions/v1, /mcp, /sso` (http) from [tls-proxy](tls-proxy.md), partial. Only with the Caddy or nginx compose file.
  - Proof: `supabase/docker/volumes/proxy/caddy/Caddyfile:5@e62ad28740`, `supabase/docker/volumes/proxy/nginx/supabase-nginx.conf.tpl:48@e62ad28740`
- `GET / (basic auth)` (http) from [dashboard-user](dashboard-user.md), live. Every path that is not an API path is the dashboard.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:783-786@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:826@e62ad28740`
- `/storage/v1/s3` (s3) from [s3-client](s3-client.md), live. Lists, uploads and downloads with S3 signatures.
  - Proof: `supabase/docker/tests/test-s3.sh:27@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
- `POST /mcp` (http) from [mcp-client](mcp-client.md), off. The gateway refuses everybody until you allow an address in lds.template.yaml.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:731-734@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:753-762@e62ad28740`
- `/auth/v1/admin/users, /storage/v1/bucket, /rest/v1/, /graphql/v1, /functions/v1/{function}` (http) from [studio](studio.md), live. Studio is a client like your app, only with the service role key, which passes every rule.
  - Proof: `supabase/apps/studio/lib/api/self-hosted-admin.ts:19@e62ad28740`, `supabase/apps/studio/routes/api/platform/auth/$ref/users/index.ts:13@e62ad28740`, `supabase/apps/studio/routes/api/platform/storage/$ref/buckets/index.ts:53@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/api/rest.ts:9@e62ad28740`, `supabase/apps/studio/routes/api/platform/projects/$ref/api/graphql.ts:13@e62ad28740`, `supabase/apps/studio/routes/api/edge-functions/test.ts:65@e62ad28740`, `supabase/docker/docker-compose.yml:54@e62ad28740`

## Sends

- `POST /signup, POST /token, GET /verify, GET /user` (http) to [auth](auth.md), live. /auth/v1/ becomes /. The links that come from a mail or from a sign-in provider pass without a key, all else needs one.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:480-485@e62ad28740`, `auth/internal/api/api.go:232@7912aac23d`, `auth/internal/api/api.go:271@7912aac23d`, `auth/internal/api/api.go:273@7912aac23d`
- `GET /authorize, GET /callback` (http) to [auth](auth.md), partial. Off until you set up a provider.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:93-96@e62ad28740`, `auth/internal/api/api.go:229@7912aac23d`, `auth/internal/api/api.go:213@7912aac23d`
- `GET /.well-known/jwks.json` (http) to [auth](auth.md), partial. Without GOTRUE_JWT_KEYS there is no public key to give.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:151-154@e62ad28740`, `auth/internal/api/api.go:206@7912aac23d`, `supabase/docker/docker-compose.yml:164@e62ad28740`
- `GET /{table}, POST /{table}, POST /rpc/{function}` (http) to [rest](rest.md), live. /rest/v1/ becomes /. The list of all tables, at exactly /rest/v1/, is open only to the service role key.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:51-52@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:533-538@e62ad28740`, `postgrest/src/library/PostgREST/App.hs:163@833d873959`, `supabase/docker/volumes/api/envoy/lds.template.yaml:498-503@e62ad28740`
- `POST /rpc/graphql` (http) to [rest](rest.md), live. /graphql/v1 is not a service of its own. It becomes a call of the function graphql in the schema graphql_public. The function comes from the pg_graphql extension in the Postgres image, whose code is not in these repos.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:551-556@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:565@e62ad28740`
- `GET /socket/websocket (phx_join)` (websocket) to [realtime](realtime.md), live. The gateway sets the host to realtime-dev.supabase-realtime, because Realtime finds its tenant in the host name.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:650-657@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:88-89@e62ad28740`, `realtime/lib/realtime_web/endpoint.ex:14@03579cd5d2`, `realtime/lib/realtime_web/channels/user_socket.ex:204@03579cd5d2`
- `POST /api/broadcast/{topic}/events/{event}` (http) to [realtime](realtime.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:631-636@e62ad28740`, `realtime/lib/realtime_web/router.ex:131@03579cd5d2`
- `POST /object/{bucket}/{path}, GET /render/image/{bucket}/{path}` (http) to [storage](storage.md), live. /storage/v1/ becomes /. The original prefix goes along in X-Forwarded-Prefix, so that Storage can build correct links.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:452-461@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:121-122@e62ad28740`, `storage/src/http/routes/object/createObject.ts:67@4b969ca624`, `storage/src/app.ts:103@4b969ca624`
- `/s3` (s3) to [storage](storage.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:452-461@e62ad28740`, `storage/src/app.ts:104@4b969ca624`
- `POST /{function}` (http) to [functions](functions.md), live. The gateway waits up to 410 seconds. A new sb_ key arrives as the header sb-api-key, which the main function removes before your code runs.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:412-419@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:154-155@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:340@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:467@e62ad28740`
- `/* (all other paths)` (http) to [studio](studio.md), live. Whatever no other rule wants.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:783-786@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:219-220@e62ad28740`
- `POST /api/mcp` (http) to [studio](studio.md), off. Refused at the gateway until you allow an address.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:734@e62ad28740`, `supabase/apps/studio/routes/api/mcp/index.ts:39@e62ad28740`
- `/pg/*` (http) to [meta](meta.md), off. Open only to the service role key. The route is open, but nothing in these repos calls it. Studio goes to postgres-meta directly.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:669-674@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:186-187@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:1373@e62ad28740`
- `postgres_changes, broadcast, presence_diff` (websocket) to [app](app.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:650-656@e62ad28740`, `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:262@1da566e46d`
  - Example, Message on the socket: `postgres_changes realtime:todos` {"ids": [4711], "data": {"type": "INSERT", "schema": "public", "table": "todos", "record": {"id": 8, "title": "Call the bank", "done": false}, "commit_timestamp": "2026-01-05T09:12:44Z"}}
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:33@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
