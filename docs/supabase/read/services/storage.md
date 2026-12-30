# Storage

Takes and serves files. The bytes go to a folder or a bucket, and every file has a row in Postgres. Whether you may read or write a file is decided by row level security on that row.

- Where: Supabase containers / App services
- Repo: storage
- Runs: supabase/storage-api:v1.112.8, port 5000
- Aliases: storage-api, supabase-storage
- Proof: supabase/docker/docker-compose.yml:363@e62ad28740, storage/src/app.ts:102@4b969ca624

## Gets

- `POST /object/{bucket}/{path}, GET /render/image/{bucket}/{path}` (http) from [api-gw](api-gw.md), live. /storage/v1/ becomes /. The original prefix goes along in X-Forwarded-Prefix, so that Storage can build correct links.
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:452-461@e62ad28740`, `supabase/docker/volumes/api/envoy/cds.yaml:121-122@e62ad28740`, `storage/src/http/routes/object/createObject.ts:67@4b969ca624`, `storage/src/app.ts:103@4b969ca624`
- `/s3` (s3) from [api-gw](api-gw.md), live. 
  - Proof: `supabase/docker/volumes/api/envoy/lds.template.yaml:452-461@e62ad28740`, `storage/src/app.ts:104@4b969ca624`

## Sends

- `storage.objects, storage.buckets` (sql) to [db](db.md), live. Before the bytes are written it tries the insert as the user and rolls it back. That is the permission check. After the upload it writes the real row.
  - Proof: `storage/src/storage/uploader.ts:98@4b969ca624`, `storage/src/storage/uploader.ts:342@4b969ca624`, `storage/src/storage/database/pg.ts:1580@4b969ca624`, `supabase/docker/docker-compose.yml:398@e62ad28740`
- `write and read {bucket}/{path}/{version}` (file) to [file-volume](file-volume.md), live. Every upload is a new version of the file, in its own file on the disk.
  - Proof: `storage/src/storage/backend/file.ts:226@4b969ca624`, `storage/src/storage/backend/file.ts:181@4b969ca624`, `supabase/docker/docker-compose.yml:403@e62ad28740`, `supabase/docker/docker-compose.yml:421@e62ad28740`
- `GET /public/{size}/plain/{file}` (http) to [imgproxy](imgproxy.md), live. Storage sends no image, only the path of it. imgproxy opens the file by itself.
  - Proof: `storage/src/storage/renderer/image.ts:268@4b969ca624`, `storage/src/storage/renderer/image.ts:578-582@4b969ca624`, `supabase/docker/docker-compose.yml:416@e62ad28740`
- `PutObject, GetObject, DeleteObjects` (s3) to [object-store](object-store.md), partial. Only with docker-compose.s3.yml or docker-compose.rustfs.yml.
  - Proof: `storage/src/storage/backend/s3/adapter.ts:242@4b969ca624`, `storage/src/storage/backend/s3/adapter.ts:151@4b969ca624`, `storage/src/storage/backend/s3/adapter.ts:599@4b969ca624`, `supabase/docker/docker-compose.s3.yml:40@e62ad28740`
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:37@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
