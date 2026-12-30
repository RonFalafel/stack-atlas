# bff-partners

The same for sellers, couriers and staff.

- Where: Harbor platform / Edge
- Repo: bff-partners
- Proof: bff-partners/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. bff-partners comes and takes it.
  - Proof: `config-service/src/bff-partners.txt:51@0123abc`
- `HTTP with the partner's token` (http) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/bff-partners.txt:34@0123abc`

## Sends

- `POST /sellers` (http) to [seller-onboarding](seller-onboarding.md), live. 
  - Proof: `bff-partners/src/seller-onboarding.txt:17@0123abc`
- `POST /imports` (http) to [listing-import](listing-import.md), live. 
  - Proof: `bff-partners/src/listing-import.txt:34@0123abc`
- `GET /stats` (http) to [seller-stats](seller-stats.md), live. 
  - Proof: `bff-partners/src/seller-stats.txt:51@0123abc`
- `Access.Check` (grpc) to [access-service](access-service.md), live. 
  - Proof: `bff-partners/src/access-service.txt:68@0123abc`
- `POST /scans` (http) to [courier-dispatch](courier-dispatch.md), live. 
  - Proof: `bff-partners/src/courier-dispatch.txt:85@0123abc`
- `GET /orders/{id}` (http) to [order-service](order-service.md), live. 
  - Proof: `bff-partners/src/order-service.txt:102@0123abc`
- `GET /stock` (http) to [stock-service](stock-service.md), live. 
  - Proof: `bff-partners/src/stock-service.txt:119@0123abc`
- `GET /metrics` (http) to [metrics-api](metrics-api.md), live. 
  - Proof: `bff-partners/src/metrics-api.txt:136@0123abc`
- `POST /refunds` (http) to [refunds](refunds.md), live. 
  - Proof: `bff-partners/src/refunds.txt:153@0123abc`
- `POST /campaigns` (http) to [promotions](promotions.md), live. 
  - Proof: `bff-partners/src/promotions.txt:170@0123abc`
- `PUT /products/{id}` (http) to [catalog-api](catalog-api.md), live. 
  - Proof: `bff-partners/src/catalog-api.txt:187@0123abc`
- `audit.events.v1` (kafka) to [audit-log](audit-log.md), live. 
  - Proof: `bff-partners/src/audit-log.txt:204@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `bff-partners/src/prometheus.txt:221@0123abc`
