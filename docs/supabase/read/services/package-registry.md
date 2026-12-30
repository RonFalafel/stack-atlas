# JSR and npm

Where Deno gets the packages that a function imports. Even the main function needs one (jose), so the container needs the internet the first time it starts.

- Where: Outside
- Aliases: jsr, npm
- Proof: supabase/docker/volumes/functions/main/index.ts:1@e62ad28740

## Gets

- `GET jsr.io, GET registry.npmjs.org` (http) from [functions](functions.md), live. Asked once. After that the packages are kept in a Docker volume.
  - Proof: `supabase/docker/volumes/functions/main/index.ts:1@e62ad28740`, `supabase/docker/volumes/functions/deno.jsonc:4@e62ad28740`, `edge-runtime/crates/deno_facade/jsr.rs:27@d40020c6de`, `edge-runtime/deno/args/mod.rs:60@d40020c6de`, `supabase/docker/docker-compose.yml:488@e62ad28740`
