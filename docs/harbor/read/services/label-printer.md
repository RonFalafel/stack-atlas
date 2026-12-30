# label-printer

Makes the label of a carrier.

- Where: Harbor platform / Delivery
- Repo: label-printer
- Proof: label-printer/deploy/service.yaml:12@0123abc

## Gets

- `POST /labels` (http) from [pick-pack](pick-pack.md), live. 
  - Proof: `pick-pack/src/label-printer.txt:51@0123abc`
- `POST /labels` (http) from [returns-service](returns-service.md), live. 
  - Proof: `returns/src/label-printer.txt:34@0123abc`

## Sends

- `POST /files` (http) to [file-service](file-service.md), live. 
  - Proof: `label-printer/src/file-service.txt:17@0123abc`
