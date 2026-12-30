# account-service

Names, addresses and settings of a shopper.

- Where: Harbor platform / Identity
- Repo: identity
- Proof: identity/deploy/service.yaml:12@0123abc

## Gets

- `GET /accounts/{id}` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/account-service.txt:17@0123abc`
- `Accounts.Address` (grpc) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/account-service.txt:136@0123abc`

## Sends

- `tables people, addresses` (sql) to [accounts-db](accounts-db.md), live. 
  - Proof: `identity/src/accounts-db.txt:51@0123abc`
- `accounts.changes.v1` (kafka) to [notifier](notifier.md), live. 
  - Proof: `identity/src/notifier.txt:68@0123abc`
