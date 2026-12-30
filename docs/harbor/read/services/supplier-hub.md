# supplier-hub

Orders and delivery notes of suppliers.

- Where: Harbor platform / Warehouses
- Repo: supplier-hub
- Proof: supplier-hub/deploy/service.yaml:12@0123abc

## Gets

- `POST /purchase-orders` (http) from [replenishment](replenishment.md), live. 
  - Proof: `replenishment/src/supplier-hub.txt:17@0123abc`

## Sends

- `suppliers.arrivals.v1` (kafka) to [stock-service](stock-service.md), live. 
  - Proof: `supplier-hub/src/stock-service.txt:17@0123abc`
- `POST /files` (http) to [file-service](file-service.md), live. 
  - Proof: `supplier-hub/src/file-service.txt:34@0123abc`
