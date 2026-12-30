# commission-engine

Works out the fee on each sale.

- Where: Harbor platform / Sellers
- Repo: commission-engine
- Proof: commission-engine/deploy/service.yaml:12@0123abc

## Gets

- `orders.events.v3` (kafka) from [order-service](order-service.md), live. 
  - Proof: `orders/src/commission-engine.txt:85@0123abc`

## Sends

- `sellers.fees.v1` (kafka) to [ledger](ledger.md), live. 
  - Proof: `commission-engine/src/ledger.txt:17@0123abc`
