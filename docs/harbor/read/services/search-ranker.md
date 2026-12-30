# search-ranker

Orders the results for this shopper.

- Where: Harbor platform / Search and advice
- Repo: search-ranker
- Proof: search-ranker/deploy/service.yaml:12@0123abc

## Gets

- `Ranker.Order` (grpc) from [search-api](search-api.md), live. 
  - Proof: `search/src/search-ranker.txt:34@0123abc`

## Sends

- `Features.Get` (grpc) to [feature-store](feature-store.md), live. 
  - Proof: `search-ranker/src/feature-store.txt:17@0123abc`
- `GET /models/ranker` (http) to [model-registry](model-registry.md), live. 
  - Proof: `search-ranker/src/model-registry.txt:34@0123abc`
