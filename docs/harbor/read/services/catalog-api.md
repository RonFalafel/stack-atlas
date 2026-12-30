# catalog-api

The product a shopper sees.

- Where: Harbor platform / Catalog
- Repo: catalog
- Proof: catalog/deploy/service.yaml:12@0123abc

## Gets

- `PUT /products/{id}` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/catalog-api.txt:187@0123abc`
- `GET /products/{id}` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/catalog-api.txt:34@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. catalog-api comes and takes it.
  - Proof: `config-service/src/catalog-api.txt:85@0123abc`
- `POST /products/bulk` (http) from [listing-import](listing-import.md), live. 
  - Proof: `listing-import/src/catalog-api.txt:17@0123abc`
- `GET /products?ids=` (http) from [recommendations](recommendations.md), live. 
  - Proof: `recommendations/src/catalog-api.txt:34@0123abc`

## Sends

- `collection products` (mongodb) to [catalog-db](catalog-db.md), live. 
  - Proof: `catalog/src/catalog-db.txt:17@0123abc`
- `catalog.products.v2` (kafka) to [catalog-indexer](catalog-indexer.md), live. One message per changed product, with the whole product.
  - Proof: `catalog/src/catalog-indexer.txt:34@0123abc`
- `Prices.Quote` (grpc) to [price-engine](price-engine.md), live. 
  - Proof: `catalog/src/price-engine.txt:51@0123abc`
- `GET /media/{id}` (http) to [media-service](media-service.md), live. 
  - Proof: `catalog/src/media-service.txt:68@0123abc`
- `Categories.Path` (grpc) to [taxonomy](taxonomy.md), live. 
  - Proof: `catalog/src/taxonomy.txt:85@0123abc`
