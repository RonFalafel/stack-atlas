# promotions

Codes, campaigns and bundles.

- Where: Harbor platform / Catalog
- Repo: promotions
- Proof: promotions/deploy/service.yaml:12@0123abc

## Gets

- `POST /campaigns` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/promotions.txt:170@0123abc`
- `Promotions.Active` (grpc) from [price-engine](price-engine.md), live. 
  - Proof: `price-engine/src/promotions.txt:17@0123abc`

## Sends

- `audit.events.v1` (kafka) to [audit-log](audit-log.md), live. 
  - Proof: `promotions/src/audit-log.txt:17@0123abc`
