# Your app

A web or mobile app with the supabase-js library. The library has one client per service, and all of them send to one address, the gateway, with the API key and the user's token.

- Where: Clients
- Repo: supabase-js
- Aliases: supabase-js, browser, mobile app
- Proof: supabase-js/packages/core/supabase-js/src/SupabaseClient.ts:328-332@1da566e46d, supabase-js/packages/core/supabase-js/src/SupabaseClient.ts:405@1da566e46d

## Gets

- `postgres_changes, broadcast, presence_diff` (websocket) from [api-gw](api-gw.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:650-656@e62ad28740`, `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:262@1da566e46d`
  - Example, Message on the socket: `postgres_changes realtime:todos` {"ids": [4711], "data": {"type": "INSERT", "schema": "public", "table": "todos", "record": {"id": 8, "title": "Call the bank", "done": false}, "commit_timestamp": "2026-01-05T09:12:44Z"}}

## Sends

- `GET /rest/v1/{table}, POST /rest/v1/{table}, POST /rest/v1/rpc/{function}` (http) to [api-gw](api-gw.md), live. supabase.from('todos').select() becomes one HTTP request. The filters are in the URL. The gateway answers 401 when the API key is missing or wrong.
  - Proof: `supabase-js/packages/core/postgrest-js/src/PostgrestBuilder.ts:273@1da566e46d`, `supabase-js/packages/core/supabase-js/src/lib/fetch.ts:103@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:533-538@e62ad28740`
  - Example, In the app: `supabase-js` await supabase
  .from('todos')
  .select('id, title')
  .eq('done', false)
  - Example, Request: `GET /rest/v1/todos?select=id%2Ctitle&done=eq.false` apikey: <publishable key>
Authorization: Bearer <the user's JWT>
  - Example, Answer: `200 OK` [{"id": 7, "title": "Water the plants"}]
- `POST /auth/v1/signup, POST /auth/v1/token, GET /auth/v1/verify, GET /auth/v1/user` (http) to [api-gw](api-gw.md), live. Sign-up, sign-in, refresh of the session, and the link from the confirmation mail. The link works without an API key, because a mail client can't send one.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:1046@1da566e46d`, `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:1243@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:64-67@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:480-485@e62ad28740`
  - Example, Request: `POST /auth/v1/signup` {"email": "ada at example.com", "password": "<password>", "data": {"first_name": "Ada"}}
  - Example, Answer, mail not confirmed yet: `200 OK` {"id": "11111111-2222-4333-8444-555555555555", "role": "authenticated", "confirmation_sent_at": "2026-01-05T09:00:00Z"}
- `GET /realtime/v1/websocket (phx_join)` (websocket) to [api-gw](api-gw.md), live. One WebSocket for all channels. The app joins a channel and says which tables and which rows it wants to hear about.
  - Proof: `supabase-js/packages/core/realtime-js/src/phoenix/socketAdapter.ts:23@1da566e46d`, `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:441@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:650-655@e62ad28740`
  - Example, Message on the socket: `phx_join realtime:todos` {"config": {"postgres_changes": [{"event": "INSERT", "schema": "public", "table": "todos"}], "private": false}, "access_token": "<the user's JWT>"}
- `POST /realtime/v1/api/broadcast/{topic}/events/{event}` (http) to [api-gw](api-gw.md), live. Sends one message to a channel with a plain request, for code that has no open socket.
  - Proof: `supabase-js/packages/core/realtime-js/src/RealtimeChannel.ts:972@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:631-636@e62ad28740`
- `POST /storage/v1/object/{bucket}/{path}, GET /storage/v1/object/public/{bucket}/{path}` (http) to [api-gw](api-gw.md), live. The gateway does not check the API key here. Storage checks the token itself, so that public files and signed links work without one.
  - Proof: `supabase-js/packages/core/storage-js/src/packages/StorageFileApi.ts:139-141@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
  - Example, Request: `POST /storage/v1/object/avatars/ada/cat.png` Authorization: Bearer <the user's JWT>
content-type: image/png
x-upsert: false

<the bytes>
  - Example, Answer: `200 OK` {"Id": "99999999-8888-4777-8666-555555555555", "Key": "avatars/ada/cat.png"}
- `GET /storage/v1/render/image/public/{bucket}/{path}` (http) to [api-gw](api-gw.md), live. The same file, with a width, height or quality in the URL.
  - Proof: `supabase-js/packages/core/storage-js/src/packages/StorageFileApi.ts:1108@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:452-455@e62ad28740`
- `POST /functions/v1/{function}` (http) to [api-gw](api-gw.md), live. supabase.functions.invoke('hello'). CORS and the token are left to the function's side.
  - Proof: `supabase-js/packages/core/functions-js/src/FunctionsClient.ts:284@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:412-417@e62ad28740`
- `GET /auth/v1/authorize, GET /auth/v1/callback` (http) to [api-gw](api-gw.md), partial. The browser is sent to the provider, and the provider sends it back to /callback. Both pass without an API key. Off until you set up a provider.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:4900@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:122-125@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:93-96@e62ad28740`
- `GET /auth/v1/.well-known/jwks.json` (http) to [api-gw](api-gw.md), partial. getClaims() checks a token inside the app, with the public key from here, so it needs no call for each check. Only after you turn on GOTRUE_JWT_KEYS. With the default shared secret, getClaims() asks /user instead.
  - Proof: `supabase-js/packages/core/auth-js/src/GoTrueClient.ts:6666@1da566e46d`, `supabase/docker/volumes/api/envoy/lds.template.yaml:151-154@e62ad28740`
- `https://{your domain}/*` (https) to [tls-proxy](tls-proxy.md), partial. With a proxy the app uses your domain, and the gateway opens no port of its own. Only with docker-compose.caddy.yml or docker-compose.nginx.yml.
  - Proof: `supabase/docker/docker-compose.caddy.yml:18@e62ad28740`, `supabase/docker/docker-compose.caddy.yml:7@e62ad28740`
