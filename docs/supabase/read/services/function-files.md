# Function code

The folder on the host with your functions, one folder each. To deploy one, put it here. The dashboard can read it but not write to it.

- Where: Data
- Aliases: /home/deno/functions
- Proof: supabase/docker/docker-compose.yml:487@e62ad28740, supabase/docker/docker-compose.yml:69@e62ad28740

## Sends

- `/home/deno/functions/{function}` (file) to [functions](functions.md), live. Read when a worker starts. functions comes and takes it.
  - Proof: `supabase/docker/docker-compose.yml:487@e62ad28740`, `supabase/docker/volumes/functions/main/index.ts:397@e62ad28740`
- `/app/edge-functions` (file) to [studio](studio.md), live. studio comes and takes it.
  - Proof: `supabase/docker/docker-compose.yml:69@e62ad28740`, `supabase/apps/studio/lib/api/self-hosted/functions/fileSystemStore.ts:40@e62ad28740`
