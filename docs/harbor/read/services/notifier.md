# notifier

Picks channel, language and time.

- Where: Harbor platform / Messages
- Repo: notifier
- Proof: notifier/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. notifier comes and takes it.
  - Proof: `config-service/src/notifier.txt:238@0123abc`
- `accounts.changes.v1` (kafka) from [account-service](account-service.md), live. 
  - Proof: `identity/src/notifier.txt:68@0123abc`
- `orders.events.v3` (kafka) from [order-service](order-service.md), live. 
  - Proof: `orders/src/notifier.txt:68@0123abc`
- `payments.refunds.v1` (kafka) from [refunds](refunds.md), live. 
  - Proof: `refunds/src/notifier.txt:51@0123abc`
- `sellers.onboarded.v1` (kafka) from [seller-onboarding](seller-onboarding.md), live. 
  - Proof: `seller-onboarding/src/notifier.txt:51@0123abc`
- `delivery.status.v1` (kafka) from [tracking-api](tracking-api.md), live. 
  - Proof: `tracking/src/notifier.txt:51@0123abc`

## Sends

- `GET /templates/{id}` (http) to [template-store](template-store.md), live. 
  - Proof: `notifier/src/template-store.txt:17@0123abc`
- `messages.email` (rabbitmq) to [email-worker](email-worker.md), live. 
  - Proof: `notifier/src/email-worker.txt:34@0123abc`
- `messages.sms` (rabbitmq) to [sms-worker](sms-worker.md), live. 
  - Proof: `notifier/src/sms-worker.txt:51@0123abc`
- `messages.push` (rabbitmq) to [push-worker](push-worker.md), live. 
  - Proof: `notifier/src/push-worker.txt:68@0123abc`
- `Consents.May` (grpc) to [consent-service](consent-service.md), live. 
  - Proof: `notifier/src/consent-service.txt:85@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `notifier/src/prometheus.txt:102@0123abc`
