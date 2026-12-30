# imgproxy

Makes a smaller or converted copy of an image each time one is asked for. Only Storage talks to it.

- Where: Supabase containers / App services
- Runs: ghcr.io/imgproxy/imgproxy:v4.0.25, port 5001
- Aliases: supabase-imgproxy
- Proof: supabase/docker/docker-compose.yml:423@e62ad28740

## Gets

- `GET /public/{size}/plain/{file}` (http) from [storage](storage.md), live. Storage sends no image, only the path of it. imgproxy opens the file by itself.
  - Proof: `storage/src/storage/renderer/image.ts:268@4b969ca624`, `storage/src/storage/renderer/image.ts:578-582@4b969ca624`, `supabase/docker/docker-compose.yml:416@e62ad28740`
- `local:///var/lib/storage/…` (file) from [file-volume](file-volume.md), live. imgproxy comes and takes it.
  - Proof: `storage/src/storage/backend/file.ts:774@4b969ca624`, `supabase/docker/docker-compose.yml:428@e62ad28740`, `supabase/docker/docker-compose.yml:441@e62ad28740`

## Sends

- `GetObject (signed URL)` (s3) to [object-store](object-store.md), partial. Storage signs the address and gives it to imgproxy, which downloads the picture. Only with docker-compose.s3.yml or docker-compose.rustfs.yml. imgproxy's own code is not in these repos.
  - Proof: `storage/src/storage/backend/s3/adapter.ts:761@4b969ca624`, `storage/src/storage/renderer/image.ts:578-582@4b969ca624`
