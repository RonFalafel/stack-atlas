# S3 bucket

Holds the files instead of the folder when STORAGE_BACKEND is s3. A helper container makes the bucket at the start and then stops.

- Where: Data
- Runs: only with docker-compose.s3.yml or docker-compose.rustfs.yml
- Aliases: minio, rustfs, s3
- Proof: supabase/docker/docker-compose.s3.yml:3@e62ad28740, supabase/docker/docker-compose.rustfs.yml:3@e62ad28740, supabase/docker/docker-compose.s3.yml:21@e62ad28740

## Gets

- `PutObject, GetObject, DeleteObjects` (s3) from [storage](storage.md), partial. Only with docker-compose.s3.yml or docker-compose.rustfs.yml.
  - Proof: `storage/src/storage/backend/s3/adapter.ts:242@4b969ca624`, `storage/src/storage/backend/s3/adapter.ts:151@4b969ca624`, `storage/src/storage/backend/s3/adapter.ts:599@4b969ca624`, `supabase/docker/docker-compose.s3.yml:40@e62ad28740`
- `GetObject (signed URL)` (s3) from [imgproxy](imgproxy.md), partial. Storage signs the address and gives it to imgproxy, which downloads the picture. Only with docker-compose.s3.yml or docker-compose.rustfs.yml. imgproxy's own code is not in these repos.
  - Proof: `storage/src/storage/backend/s3/adapter.ts:761@4b969ca624`, `storage/src/storage/renderer/image.ts:578-582@4b969ca624`
