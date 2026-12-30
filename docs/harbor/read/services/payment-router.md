# payment-router

Sends a payment to the best provider.

- Where: Harbor platform / Payments
- Repo: payments
- Proof: payments/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. payment-router comes and takes it.
  - Proof: `config-service/src/payment-router.txt:170@0123abc`
- `Router.Charge` (grpc) from [payment-gateway](payment-gateway.md), live. 
  - Proof: `payments/src/payment-router.txt:34@0123abc`

## Sends

- `POST /v1/payment_intents` (http) to [stripe](stripe.md), live. 
  - Proof: `payments/src/stripe.txt:68@0123abc`
- `POST /v2/checkout/orders` (http) to [paypal](paypal.md), live. 
  - Proof: `payments/src/paypal.txt:85@0123abc`
