# stock-sync

Copies stock from sellers' own systems.

- Where: Harbor platform / Warehouses
- Repo: stock-sync
- Proof: stock-sync/deploy/service.yaml:12@0123abc

## Gets

- `POST /run` (http) from [scheduler](scheduler.md), live. 
  - Proof: `scheduler/src/stock-sync.txt:68@0123abc`

## Sends

- `PUT /stock/bulk` (http) to [stock-service](stock-service.md), live. 
  - Proof: `stock-sync/src/stock-service.txt:17@0123abc`
- `POST /jobs` (http) to [scheduler](scheduler.md), live. 
  - Proof: `stock-sync/src/scheduler.txt:34@0123abc`
