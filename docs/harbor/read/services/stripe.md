# Stripe

Card payments.

- Where: Other companies

## Gets

- `POST /v1/payment_intents` (http) from [payment-router](payment-router.md), live. 
  - Proof: `payments/src/stripe.txt:68@0123abc`
- `POST /v1/transfers` (http) from [payouts](payouts.md), live. 
  - Proof: `payouts/src/stripe.txt:17@0123abc`

## Sends

- `payment_intent.*` (webhook) to [payment-gateway](payment-gateway.md), live. 
  - Proof: `payments/src/payment-gateway.txt:102@0123abc`
