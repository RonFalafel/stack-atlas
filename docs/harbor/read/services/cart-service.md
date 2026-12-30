# cart-service

What a shopper is about to buy.

- Where: Harbor platform / Cart and checkout
- Repo: cart
- Proof: cart/deploy/service.yaml:12@0123abc

## Gets

- `POST /carts/{id}/items` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/cart-service.txt:85@0123abc`
- `GET /carts/{id}` (http) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/cart-service.txt:17@0123abc`

## Sends

- `cart:{id}` (redis) to [cart-cache](cart-cache.md), live. 
  - Proof: `cart/src/cart-cache.txt:17@0123abc`
- `Prices.Quote` (grpc) to [price-engine](price-engine.md), live. 
  - Proof: `cart/src/price-engine.txt:34@0123abc`
- `Stock.Look` (grpc) to [stock-service](stock-service.md), live. 
  - Proof: `cart/src/stock-service.txt:51@0123abc`
