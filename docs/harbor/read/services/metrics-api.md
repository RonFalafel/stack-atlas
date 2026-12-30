# metrics-api

Serves sales numbers to websites.

- Where: Harbor platform / Data and learning
- Repo: metrics-api
- Proof: metrics-api/deploy/service.yaml:12@0123abc

## Gets

- `GET /metrics` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/metrics-api.txt:136@0123abc`

## Sends

- `views of finance and sales` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `metrics-api/src/data-warehouse.txt:17@0123abc`
