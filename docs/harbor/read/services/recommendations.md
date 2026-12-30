# recommendations

Suggests products.

- Where: Harbor platform / Search and advice
- Repo: recommendations
- Proof: recommendations/deploy/service.yaml:12@0123abc

## Gets

- `GET /recommendations` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/recommendations.txt:68@0123abc`
- `events.visits.v1` (kafka) from [sessionizer](sessionizer.md), live. 
  - Proof: `stream-jobs/src/recommendations.txt:102@0123abc`

## Sends

- `Features.Get` (grpc) to [feature-store](feature-store.md), live. 
  - Proof: `recommendations/src/feature-store.txt:17@0123abc`
- `GET /products?ids=` (http) to [catalog-api](catalog-api.md), live. 
  - Proof: `recommendations/src/catalog-api.txt:34@0123abc`
