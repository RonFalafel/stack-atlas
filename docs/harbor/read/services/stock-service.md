# stock-service

How many of each product, and where.

- Where: Harbor platform / Warehouses
- Repo: stock
- Proof: stock/deploy/service.yaml:12@0123abc

## Gets

- `GET /stock` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/stock-service.txt:119@0123abc`
- `Stock.Look` (grpc) from [cart-service](cart-service.md), live. 
  - Proof: `cart/src/stock-service.txt:51@0123abc`
- `Stock.Hold` (grpc) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/stock-service.txt:68@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. stock-service comes and takes it.
  - Proof: `config-service/src/stock-service.txt:204@0123abc`
- `fulfil.picked.v1` (kafka) from [pick-pack](pick-pack.md), live. 
  - Proof: `pick-pack/src/stock-service.txt:34@0123abc`
- `returns.received.v1` (kafka) from [returns-service](returns-service.md), live. 
  - Proof: `returns/src/stock-service.txt:68@0123abc`
- `PUT /stock/bulk` (http) from [stock-sync](stock-sync.md), live. 
  - Proof: `stock-sync/src/stock-service.txt:17@0123abc`
- `suppliers.arrivals.v1` (kafka) from [supplier-hub](supplier-hub.md), live. 
  - Proof: `supplier-hub/src/stock-service.txt:17@0123abc`
- `Stock.Where` (grpc) from [warehouse-router](warehouse-router.md), live. 
  - Proof: `warehouse-router/src/stock-service.txt:17@0123abc`

## Sends

- `table stock` (sql) to [stock-db](stock-db.md), live. 
  - Proof: `stock/src/stock-db.txt:17@0123abc`
- `stock.levels.v1` (kafka) to [catalog-indexer](catalog-indexer.md), live. 
  - Proof: `stock/src/catalog-indexer.txt:34@0123abc`
- `stock.levels.v1` (kafka) to [replenishment](replenishment.md), live. 
  - Proof: `stock/src/replenishment.txt:51@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `stock/src/prometheus.txt:68@0123abc`
