# search-api

Finds products for a query.

- Where: Harbor platform / Search and advice
- Repo: search
- Proof: search/deploy/service.yaml:12@0123abc

## Gets

- `GET /search` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/search-api.txt:51@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. search-api comes and takes it.
  - Proof: `config-service/src/search-api.txt:119@0123abc`

## Sends

- `POST /products/_search` (http) to [search-index](search-index.md), live. 
  - Proof: `search/src/search-index.txt:17@0123abc`
- `Ranker.Order` (grpc) to [search-ranker](search-ranker.md), live. 
  - Proof: `search/src/search-ranker.txt:34@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `search/src/prometheus.txt:51@0123abc`
