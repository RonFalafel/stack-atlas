# order-service

The state of every order.

- Where: Harbor platform / Orders
- Repo: orders
- Proof: orders/deploy/service.yaml:12@0123abc

## Gets

- `GET /orders/{id}` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/order-service.txt:102@0123abc`
- `POST /orders` (http) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/order-service.txt:119@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. order-service comes and takes it.
  - Proof: `config-service/src/order-service.txt:187@0123abc`
- `POST /orders/{id}/return` (http) from [returns-service](returns-service.md), live. 
  - Proof: `returns/src/order-service.txt:17@0123abc`
- `delivery.shipments.v1` (kafka) from [shipment-service](shipment-service.md), live. 
  - Proof: `shipments/src/order-service.txt:85@0123abc`

## Sends

- `tables orders, lines` (sql) to [orders-db](orders-db.md), live. 
  - Proof: `orders/src/orders-db.txt:17@0123abc`
- `orders.events.v3` (kafka) to [warehouse-router](warehouse-router.md), live. Every change of an order. The most read topic of the platform.
  - Proof: `orders/src/warehouse-router.txt:34@0123abc`
  - Example, Message: `topic orders.events.v3, key ord_1042` {"order_id": "ord_1042", "state": "PAID", "lines": [{"sku": "mug-blue", "count": 2}], "at": "2026-01-15T10:00:00Z"}
- `orders.events.v3` (kafka) to [order-history](order-history.md), live. 
  - Proof: `orders/src/order-history.txt:51@0123abc`
- `orders.events.v3` (kafka) to [notifier](notifier.md), live. 
  - Proof: `orders/src/notifier.txt:68@0123abc`
- `orders.events.v3` (kafka) to [commission-engine](commission-engine.md), live. 
  - Proof: `orders/src/commission-engine.txt:85@0123abc`
- `orders.events.v3` (kafka) to [stream-enricher](stream-enricher.md), live. 
  - Proof: `orders/src/stream-enricher.txt:102@0123abc`
- `orders.events.v3` (kafka) to [ticket-bridge](ticket-bridge.md), live. 
  - Proof: `orders/src/ticket-bridge.txt:119@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `orders/src/prometheus.txt:136@0123abc`
