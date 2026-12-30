# consent-service

What each person agreed to.

- Where: Harbor platform / Identity
- Repo: consent-service
- Proof: consent-service/deploy/service.yaml:12@0123abc

## Gets

- `PUT /consents` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/consent-service.txt:221@0123abc`
- `Consents.May` (grpc) from [notifier](notifier.md), live. 
  - Proof: `notifier/src/consent-service.txt:85@0123abc`

## Sends

- `table consents` (sql) to [accounts-db](accounts-db.md), live. 
  - Proof: `consent-service/src/accounts-db.txt:17@0123abc`
- `privacy.consents.v1` (kafka) to [event-collector](event-collector.md), live. 
  - Proof: `consent-service/src/event-collector.txt:34@0123abc`
