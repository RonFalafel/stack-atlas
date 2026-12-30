# A search

What happens between typing and seeing results?

1. **edge-gateway gets shop requests** (web-shop > edge-gateway, `GET /shop/* , POST /shop/*`) 
2. **bff-shop gets shop requests** (edge-gateway > bff-shop, `HTTP with the shopper's token`) 
3. **search-api gets query** (bff-shop > search-api, `GET /search`) 
4. **search-index gets query** (search-api > search-index, `POST /products/_search`) 
5. **search-ranker gets found products** (search-api > search-ranker, `Ranker.Order`) 
6. **feature-store gets product ids** (search-ranker > feature-store, `Features.Get`)
