# returns-service

Return requests and labels.

- Where: Harbor platform / Orders
- Repo: returns
- Proof: returns/deploy/service.yaml:12@0123abc

## Gets

- `POST /returns` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/returns-service.txt:170@0123abc`

## Sends

- `POST /orders/{id}/return` (http) to [order-service](order-service.md), live. 
  - Proof: `returns/src/order-service.txt:17@0123abc`
- `POST /labels` (http) to [label-printer](label-printer.md), live. 
  - Proof: `returns/src/label-printer.txt:34@0123abc`
- `returns.received.v1` (kafka) to [refunds](refunds.md), live. 
  - Proof: `returns/src/refunds.txt:51@0123abc`
- `returns.received.v1` (kafka) to [stock-service](stock-service.md), live. 
  - Proof: `returns/src/stock-service.txt:68@0123abc`
