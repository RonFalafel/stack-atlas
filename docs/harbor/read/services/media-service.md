# media-service

Resizes and serves pictures.

- Where: Harbor platform / Catalog
- Repo: media-service
- Proof: media-service/deploy/service.yaml:12@0123abc

## Gets

- `GET /media/{id}` (http) from [catalog-api](catalog-api.md), live. 
  - Proof: `catalog/src/media-service.txt:68@0123abc`
- `POST /media` (http) from [listing-import](listing-import.md), live. 
  - Proof: `listing-import/src/media-service.txt:34@0123abc`

## Sends

- `PutObject products/{id}` (s3) to [media-bucket](media-bucket.md), live. 
  - Proof: `media-service/src/media-bucket.txt:17@0123abc`
