# refunds

Refunds a payment, fully or in part.

- Where: Harbor platform / Payments
- Repo: refunds
- Proof: refunds/deploy/service.yaml:12@0123abc

## Gets

- `POST /refunds` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/refunds.txt:153@0123abc`
- `POST /refunds` (http) from [help-bot](help-bot.md), planned. A bot may refund small amounts by itself. Not decided yet.
  - Proof: `help-bot/src/refunds.txt:68@0123abc`
- `returns.received.v1` (kafka) from [returns-service](returns-service.md), live. 
  - Proof: `returns/src/refunds.txt:51@0123abc`

## Sends

- `POST /payments/{id}/refund` (http) to [payment-gateway](payment-gateway.md), live. 
  - Proof: `refunds/src/payment-gateway.txt:17@0123abc`
- `payments.refunds.v1` (kafka) to [ledger](ledger.md), live. 
  - Proof: `refunds/src/ledger.txt:34@0123abc`
- `payments.refunds.v1` (kafka) to [notifier](notifier.md), live. 
  - Proof: `refunds/src/notifier.txt:51@0123abc`
- `audit.events.v1` (kafka) to [audit-log](audit-log.md), live. 
  - Proof: `refunds/src/audit-log.txt:68@0123abc`
