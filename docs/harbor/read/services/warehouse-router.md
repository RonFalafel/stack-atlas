# warehouse-router

Chooses the warehouse for each order.

- Where: Harbor platform / Warehouses
- Repo: warehouse-router
- Proof: warehouse-router/deploy/service.yaml:12@0123abc

## Gets

- `orders.events.v3` (kafka) from [order-service](order-service.md), live. Every change of an order. The most read topic of the platform.
  - Proof: `orders/src/warehouse-router.txt:34@0123abc`
  - Example, Message: `topic orders.events.v3, key ord_1042` {"order_id": "ord_1042", "state": "PAID", "lines": [{"sku": "mug-blue", "count": 2}], "at": "2026-01-15T10:00:00Z"}

## Sends

- `Stock.Where` (grpc) to [stock-service](stock-service.md), live. 
  - Proof: `warehouse-router/src/stock-service.txt:17@0123abc`
- `fulfil.jobs.v1` (kafka) to [pick-pack](pick-pack.md), live. 
  - Proof: `warehouse-router/src/pick-pack.txt:34@0123abc`
  - Example, Message: `topic fulfil.jobs.v1` {"order_id": "ord_1042", "warehouse": "north-1", "lines": [{"sku": "mug-blue", "shelf": "B-14", "count": 2}]}
