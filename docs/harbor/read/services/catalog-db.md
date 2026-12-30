# catalog-db

Products as documents.

- Where: Data stores
- Repo: catalog
- Proof: catalog/deploy/service.yaml:12@0123abc

## Gets

- `collection products` (mongodb) from [catalog-api](catalog-api.md), live. 
  - Proof: `catalog/src/catalog-db.txt:17@0123abc`
- `collection reviews` (mongodb) from [reviews-api](reviews-api.md), live. 
  - Proof: `reviews/src/catalog-db.txt:17@0123abc`
- `collection categories` (mongodb) from [taxonomy](taxonomy.md), live. 
  - Proof: `taxonomy/src/catalog-db.txt:17@0123abc`
