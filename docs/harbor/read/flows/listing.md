# A seller adds products

How does a seller's file reach the search?

1. **edge-gateway gets seller requests** (seller-portal > edge-gateway, `/partners/*`) 
2. **bff-partners gets partner requests** (edge-gateway > bff-partners, `HTTP with the partner's token`) 
3. **listing-import gets product file** (bff-partners > listing-import, `POST /imports`) 
4. **media-service gets pictures** (listing-import > media-service, `POST /media`) 
5. **media-bucket gets pictures** (media-service > media-bucket, `PutObject products/{id}`) 
6. **catalog-api gets products** (listing-import > catalog-api, `POST /products/bulk`) 
7. **catalog-indexer gets product changes** (catalog-api > catalog-indexer, `catalog.products.v2`) One message per changed product, with the whole product.
8. **search-index gets search documents** (catalog-indexer > search-index, `POST /_bulk`)
