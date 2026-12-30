# orders-db

Orders and their history.

- Where: Data stores
- Repo: orders
- Proof: orders/deploy/service.yaml:12@0123abc

## Gets

- `read copy` (sql) from [order-history](order-history.md), live. 
  - Proof: `order-history/src/orders-db.txt:17@0123abc`
- `tables orders, lines` (sql) from [order-service](order-service.md), live. 
  - Proof: `orders/src/orders-db.txt:17@0123abc`
- `table shipments` (sql) from [shipment-service](shipment-service.md), live. 
  - Proof: `shipments/src/orders-db.txt:17@0123abc`
- `table subscriptions` (sql) from [subscriptions](subscriptions.md), live. 
  - Proof: `subscriptions/src/orders-db.txt:34@0123abc`
