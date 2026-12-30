# listing-import

Reads a seller's product file.

- Where: Harbor platform / Sellers
- Repo: listing-import
- Proof: listing-import/deploy/service.yaml:12@0123abc

## Gets

- `POST /imports` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/listing-import.txt:34@0123abc`

## Sends

- `POST /products/bulk` (http) to [catalog-api](catalog-api.md), live. 
  - Proof: `listing-import/src/catalog-api.txt:17@0123abc`
- `POST /media` (http) to [media-service](media-service.md), live. 
  - Proof: `listing-import/src/media-service.txt:34@0123abc`
- `GET /files/{id}` (http) to [file-service](file-service.md), live. 
  - Proof: `listing-import/src/file-service.txt:51@0123abc`
