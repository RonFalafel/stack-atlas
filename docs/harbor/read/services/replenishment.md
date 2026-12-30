# replenishment

Says what to order from suppliers, and when.

- Where: Harbor platform / Warehouses
- Repo: replenishment
- Proof: replenishment/deploy/service.yaml:12@0123abc

## Gets

- `POST /run` (http) from [scheduler](scheduler.md), live. 
  - Proof: `scheduler/src/replenishment.txt:85@0123abc`
- `stock.levels.v1` (kafka) from [stock-service](stock-service.md), live. 
  - Proof: `stock/src/replenishment.txt:51@0123abc`

## Sends

- `POST /purchase-orders` (http) to [supplier-hub](supplier-hub.md), live. 
  - Proof: `replenishment/src/supplier-hub.txt:17@0123abc`
