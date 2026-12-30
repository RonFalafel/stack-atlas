# reviews-api

Stars and texts of buyers.

- Where: Harbor platform / Catalog
- Repo: reviews
- Proof: reviews/deploy/service.yaml:12@0123abc

## Gets

- `POST /reviews` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/reviews-api.txt:153@0123abc`

## Sends

- `collection reviews` (mongodb) to [catalog-db](catalog-db.md), live. 
  - Proof: `reviews/src/catalog-db.txt:17@0123abc`
- `reviews.scores.v1` (kafka) to [catalog-indexer](catalog-indexer.md), live. 
  - Proof: `reviews/src/catalog-indexer.txt:34@0123abc`
