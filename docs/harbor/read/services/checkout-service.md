# checkout-service

Takes a cart through price, tax, stock and payment to an order.

- Where: Harbor platform / Cart and checkout
- Repo: checkout
- Proof: checkout/deploy/service.yaml:12@0123abc

## Gets

- `POST /checkouts` (http) from [bff-shop](bff-shop.md), live. Starts a checkout. The answer comes when the order is placed or refused.
  - Proof: `bff-shop/src/checkout-service.txt:102@0123abc`
  - Example, Request: `POST /checkouts` {"cart_id": "cart_31", "address_id": "addr_1", "payment": {"token": "one-time-token", "gift_card": null}}
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. checkout-service comes and takes it.
  - Proof: `config-service/src/checkout-service.txt:136@0123abc`
- `POST /checkouts` (http) from [subscriptions](subscriptions.md), live. 
  - Proof: `subscriptions/src/checkout-service.txt:17@0123abc`

## Sends

- `GET /carts/{id}` (http) to [cart-service](cart-service.md), live. 
  - Proof: `checkout/src/cart-service.txt:17@0123abc`
- `Prices.Fix` (grpc) to [price-engine](price-engine.md), live. 
  - Proof: `checkout/src/price-engine.txt:34@0123abc`
- `POST /tax` (http) to [tax-service](tax-service.md), live. 
  - Proof: `checkout/src/tax-service.txt:51@0123abc`
- `Stock.Hold` (grpc) to [stock-service](stock-service.md), live. 
  - Proof: `checkout/src/stock-service.txt:68@0123abc`
- `POST /payments` (http) to [payment-gateway](payment-gateway.md), live. The amount, the order and a one-time card token.
  - Proof: `checkout/src/payment-gateway.txt:85@0123abc`
  - Example, Request: `POST /payments` {"order_ref": "ord_1042", "amount": {"value": 4990, "currency": "EUR"}, "card_token": "one-time-token"}
- `POST /gift-cards/{code}/use` (http) to [gift-cards](gift-cards.md), live. 
  - Proof: `checkout/src/gift-cards.txt:102@0123abc`
- `POST /orders` (http) to [order-service](order-service.md), live. 
  - Proof: `checkout/src/order-service.txt:119@0123abc`
- `Accounts.Address` (grpc) to [account-service](account-service.md), live. 
  - Proof: `checkout/src/account-service.txt:136@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `checkout/src/prometheus.txt:153@0123abc`
