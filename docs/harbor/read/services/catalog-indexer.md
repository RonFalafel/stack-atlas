# catalog-indexer

Turns product changes into search documents.

- Where: Harbor platform / Catalog
- Repo: catalog
- Proof: catalog/deploy/service.yaml:12@0123abc

## Gets

- `catalog.products.v2` (kafka) from [catalog-api](catalog-api.md), live. One message per changed product, with the whole product.
  - Proof: `catalog/src/catalog-indexer.txt:34@0123abc`
- `reviews.scores.v1` (kafka) from [reviews-api](reviews-api.md), live. 
  - Proof: `reviews/src/catalog-indexer.txt:34@0123abc`
- `stock.levels.v1` (kafka) from [stock-service](stock-service.md), live. 
  - Proof: `stock/src/catalog-indexer.txt:34@0123abc`

## Sends

- `POST /_bulk` (http) to [search-index](search-index.md), live. 
  - Proof: `catalog/src/search-index.txt:102@0123abc`
