# bff-shop

Joins several services into one answer for the shop and its apps.

- Where: Harbor platform / Edge
- Repo: bff-shop
- Proof: bff-shop/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. bff-shop comes and takes it.
  - Proof: `config-service/src/bff-shop.txt:34@0123abc`
- `HTTP with the shopper's token` (http) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/bff-shop.txt:17@0123abc`

## Sends

- `GET /accounts/{id}` (http) to [account-service](account-service.md), live. 
  - Proof: `bff-shop/src/account-service.txt:17@0123abc`
- `GET /products/{id}` (http) to [catalog-api](catalog-api.md), live. 
  - Proof: `bff-shop/src/catalog-api.txt:34@0123abc`
- `GET /search` (http) to [search-api](search-api.md), live. 
  - Proof: `bff-shop/src/search-api.txt:51@0123abc`
- `GET /recommendations` (http) to [recommendations](recommendations.md), live. 
  - Proof: `bff-shop/src/recommendations.txt:68@0123abc`
- `POST /carts/{id}/items` (http) to [cart-service](cart-service.md), live. 
  - Proof: `bff-shop/src/cart-service.txt:85@0123abc`
- `POST /checkouts` (http) to [checkout-service](checkout-service.md), live. Starts a checkout. The answer comes when the order is placed or refused.
  - Proof: `bff-shop/src/checkout-service.txt:102@0123abc`
  - Example, Request: `POST /checkouts` {"cart_id": "cart_31", "address_id": "addr_1", "payment": {"token": "one-time-token", "gift_card": null}}
- `GET /orders` (http) to [order-history](order-history.md), live. 
  - Proof: `bff-shop/src/order-history.txt:119@0123abc`
- `GET /parcels/{id}` (http) to [tracking-api](tracking-api.md), live. 
  - Proof: `bff-shop/src/tracking-api.txt:136@0123abc`
- `POST /reviews` (http) to [reviews-api](reviews-api.md), live. 
  - Proof: `bff-shop/src/reviews-api.txt:153@0123abc`
- `POST /returns` (http) to [returns-service](returns-service.md), live. 
  - Proof: `bff-shop/src/returns-service.txt:170@0123abc`
- `/chat` (websocket) to [chat-service](chat-service.md), live. 
  - Proof: `bff-shop/src/chat-service.txt:187@0123abc`
- `Experiments.Assign` (grpc) to [experiments](experiments.md), live. 
  - Proof: `bff-shop/src/experiments.txt:204@0123abc`
- `PUT /consents` (http) to [consent-service](consent-service.md), live. 
  - Proof: `bff-shop/src/consent-service.txt:221@0123abc`
- `POST /subscriptions` (http) to [subscriptions](subscriptions.md), live. 
  - Proof: `bff-shop/src/subscriptions.txt:238@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `bff-shop/src/prometheus.txt:255@0123abc`
