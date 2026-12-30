# order-history

A fast read copy of orders for the shop.

- Where: Harbor platform / Orders
- Repo: order-history
- Proof: order-history/deploy/service.yaml:12@0123abc

## Gets

- `GET /orders` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/order-history.txt:119@0123abc`
- `GET /orders` (http) from [help-bot](help-bot.md), live. 
  - Proof: `help-bot/src/order-history.txt:34@0123abc`
- `orders.events.v3` (kafka) from [order-service](order-service.md), live. 
  - Proof: `orders/src/order-history.txt:51@0123abc`

## Sends

- `read copy` (sql) to [orders-db](orders-db.md), live. 
  - Proof: `order-history/src/orders-db.txt:17@0123abc`
