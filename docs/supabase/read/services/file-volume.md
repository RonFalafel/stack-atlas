# File folder

The folder on the host with the uploaded files. Storage and imgproxy both mount it.

- Where: Data
- Aliases: /var/lib/storage
- Proof: supabase/docker/docker-compose.yml:421@e62ad28740, supabase/docker/docker-compose.yml:428@e62ad28740

## Gets

- `write and read {bucket}/{path}/{version}` (file) from [storage](storage.md), live. Every upload is a new version of the file, in its own file on the disk.
  - Proof: `storage/src/storage/backend/file.ts:226@4b969ca624`, `storage/src/storage/backend/file.ts:181@4b969ca624`, `supabase/docker/docker-compose.yml:403@e62ad28740`, `supabase/docker/docker-compose.yml:421@e62ad28740`

## Sends

- `local:///var/lib/storage/…` (file) to [imgproxy](imgproxy.md), live. imgproxy comes and takes it.
  - Proof: `storage/src/storage/backend/file.ts:774@4b969ca624`, `supabase/docker/docker-compose.yml:428@e62ad28740`, `supabase/docker/docker-compose.yml:441@e62ad28740`
