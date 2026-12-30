# media-bucket

Pictures, labels and invoices.

- Where: Data stores
- Repo: media-service
- Proof: media-service/deploy/service.yaml:12@0123abc

## Gets

- `signed links` (s3) from [file-service](file-service.md), live. 
  - Proof: `file-service/src/media-bucket.txt:17@0123abc`
- `PutObject products/{id}` (s3) from [media-service](media-service.md), live. 
  - Proof: `media-service/src/media-bucket.txt:17@0123abc`
