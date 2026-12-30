# subscriptions

Places an order every few weeks.

- Where: Harbor platform / Orders
- Repo: subscriptions
- Proof: subscriptions/deploy/service.yaml:12@0123abc

## Gets

- `POST /subscriptions` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/subscriptions.txt:238@0123abc`
- `POST /run` (http) from [scheduler](scheduler.md), live. 
  - Proof: `scheduler/src/subscriptions.txt:34@0123abc`

## Sends

- `POST /checkouts` (http) to [checkout-service](checkout-service.md), live. 
  - Proof: `subscriptions/src/checkout-service.txt:17@0123abc`
- `table subscriptions` (sql) to [orders-db](orders-db.md), live. 
  - Proof: `subscriptions/src/orders-db.txt:34@0123abc`
