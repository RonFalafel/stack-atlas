# Edge Functions

Runs your own functions in Deno. A main function gets every request, checks the token when FUNCTIONS_VERIFY_JWT is on, and starts a separate worker with 256 MB for the function in the path.

- Where: Supabase containers / App services
- Repo: edge-runtime
- Runs: supabase/edge-runtime:v1.82.0, port 9000
- Aliases: edge-runtime, supabase-edge-functions, deno
- Proof: supabase/docker/docker-compose.yml:481@e62ad28740, supabase/docker/volumes/functions/main/index.ts:455@e62ad28740, edge-runtime/cli/src/flags.rs:127@d40020c6de

## Gets

- `/home/deno/functions/{function}` (file) from [function-files](function-files.md), live. Read when a worker starts. functions comes and takes it.
  - Proof: `supabase/docker/docker-compose.yml:487@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:397@e62ad28740`
- `POST /{function}` (http) from [api-gw](api-gw.md), live. The gateway waits up to 410 seconds. A new sb_ key arrives as the header sb-api-key, which the main function removes before your code runs.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:412-419@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:154-155@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:340@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:467@e62ad28740`

## Sends

- `GET jsr.io, GET registry.npmjs.org` (http) to [package-registry](package-registry.md), live. Asked once. After that the packages are kept in a Docker volume.
  - Proof: `supabase/docker/volumes/functions/main/index.ts:1@e62ad28740`, `supabase/docker/volumes/functions/deno.jsonc:4@e62ad28740`, `edge-runtime/crates/deno_facade/jsr.rs:27@d40020c6de`, `edge-runtime/deno/args/mod.rs:60@d40020c6de`, `supabase/docker/docker-compose.yml:488@e62ad28740`
- `SUPABASE_URL: /rest/v1, /auth/v1, /storage/v1` (http) to [api-gw](api-gw.md), partial. Inside a function, supabase-js works as in the app: back in through the front door. Every function gets the address and the keys. Whether it uses them is up to your code.
  - Proof: `supabase/docker/docker-compose.yml:501@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:441@e62ad28740`
- `SUPABASE_DB_URL` (postgres) to [db](db.md), partial. Skips the gateway and row level security. Every function gets the address. Whether it uses it is up to your code.
  - Proof: `supabase/docker/docker-compose.yml:509@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:441@e62ad28740`
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:38@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
