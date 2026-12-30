# file-service

Short-lived links to files.

- Where: Harbor platform / Shared
- Repo: file-service
- Proof: file-service/deploy/service.yaml:12@0123abc

## Gets

- `POST /files` (http) from [invoice-maker](invoice-maker.md), live. 
  - Proof: `invoice-maker/src/file-service.txt:17@0123abc`
- `POST /files` (http) from [label-printer](label-printer.md), live. 
  - Proof: `label-printer/src/file-service.txt:17@0123abc`
- `GET /files/{id}` (http) from [listing-import](listing-import.md), live. 
  - Proof: `listing-import/src/file-service.txt:51@0123abc`
- `POST /files` (http) from [supplier-hub](supplier-hub.md), live. 
  - Proof: `supplier-hub/src/file-service.txt:34@0123abc`

## Sends

- `signed links` (s3) to [media-bucket](media-bucket.md), live. 
  - Proof: `file-service/src/media-bucket.txt:17@0123abc`
