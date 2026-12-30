# price-engine

Works out the price for this shopper, now.

- Where: Harbor platform / Catalog
- Repo: price-engine
- Proof: price-engine/deploy/service.yaml:12@0123abc

## Gets

- `Prices.Quote` (grpc) from [cart-service](cart-service.md), live. 
  - Proof: `cart/src/price-engine.txt:34@0123abc`
- `Prices.Quote` (grpc) from [catalog-api](catalog-api.md), live. 
  - Proof: `catalog/src/price-engine.txt:51@0123abc`
- `Prices.Fix` (grpc) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/price-engine.txt:34@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. price-engine comes and takes it.
  - Proof: `config-service/src/price-engine.txt:102@0123abc`

## Sends

- `Promotions.Active` (grpc) to [promotions](promotions.md), live. 
  - Proof: `price-engine/src/promotions.txt:17@0123abc`
