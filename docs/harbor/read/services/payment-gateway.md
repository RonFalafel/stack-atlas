# payment-gateway

The only service that talks about cards.

- Where: Harbor platform / Payments
- Repo: payments
- Proof: payments/deploy/service.yaml:12@0123abc

## Gets

- `POST /payments` (http) from [checkout-service](checkout-service.md), live. The amount, the order and a one-time card token.
  - Proof: `checkout/src/payment-gateway.txt:85@0123abc`
  - Example, Request: `POST /payments` {"order_ref": "ord_1042", "amount": {"value": 4990, "currency": "EUR"}, "card_token": "one-time-token"}
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. payment-gateway comes and takes it.
  - Proof: `config-service/src/payment-gateway.txt:153@0123abc`
- `payment_intent.*` (webhook) from [stripe](stripe.md), live. 
  - Proof: `payments/src/payment-gateway.txt:102@0123abc`
- `POST /payments/{id}/refund` (http) from [refunds](refunds.md), live. 
  - Proof: `refunds/src/payment-gateway.txt:17@0123abc`

## Sends

- `Fraud.Score` (grpc) to [fraud-scorer](fraud-scorer.md), live. 
  - Proof: `payments/src/fraud-scorer.txt:17@0123abc`
- `Router.Charge` (grpc) to [payment-router](payment-router.md), live. 
  - Proof: `payments/src/payment-router.txt:34@0123abc`
- `payments.taken.v1` (kafka) to [ledger](ledger.md), live. 
  - Proof: `payments/src/ledger.txt:51@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `payments/src/prometheus.txt:119@0123abc`
