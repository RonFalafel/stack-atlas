# payouts

Pays each seller once a week.

- Where: Harbor platform / Payments
- Repo: payouts
- Proof: payouts/deploy/service.yaml:12@0123abc

## Gets

- `ledger.balances.v1` (kafka) from [ledger](ledger.md), live. 
  - Proof: `ledger/src/payouts.txt:34@0123abc`
- `POST /run` (http) from [scheduler](scheduler.md), live. 
  - Proof: `scheduler/src/payouts.txt:17@0123abc`

## Sends

- `POST /v1/transfers` (http) to [stripe](stripe.md), live. 
  - Proof: `payouts/src/stripe.txt:17@0123abc`
- `POST /invoices` (http) to [invoice-maker](invoice-maker.md), live. 
  - Proof: `payouts/src/invoice-maker.txt:34@0123abc`
