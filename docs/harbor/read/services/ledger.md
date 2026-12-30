# ledger

Every movement of money, never changed.

- Where: Harbor platform / Payments
- Repo: ledger
- Proof: ledger/deploy/service.yaml:12@0123abc

## Gets

- `sellers.fees.v1` (kafka) from [commission-engine](commission-engine.md), live. 
  - Proof: `commission-engine/src/ledger.txt:17@0123abc`
- `giftcards.used.v1` (kafka) from [gift-cards](gift-cards.md), live. 
  - Proof: `gift-cards/src/ledger.txt:17@0123abc`
- `payments.taken.v1` (kafka) from [payment-gateway](payment-gateway.md), live. 
  - Proof: `payments/src/ledger.txt:51@0123abc`
- `payments.refunds.v1` (kafka) from [refunds](refunds.md), live. 
  - Proof: `refunds/src/ledger.txt:34@0123abc`

## Sends

- `table entries` (sql) to [ledger-db](ledger-db.md), live. 
  - Proof: `ledger/src/ledger-db.txt:17@0123abc`
- `ledger.balances.v1` (kafka) to [payouts](payouts.md), live. 
  - Proof: `ledger/src/payouts.txt:34@0123abc`
- `ledger.entries.v1` (kafka) to [lake-loader](lake-loader.md), live. 
  - Proof: `ledger/src/lake-loader.txt:51@0123abc`
