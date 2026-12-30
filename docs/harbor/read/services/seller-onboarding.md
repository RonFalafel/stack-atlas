# seller-onboarding

Checks a new seller's papers.

- Where: Harbor platform / Sellers
- Repo: seller-onboarding
- Proof: seller-onboarding/deploy/service.yaml:12@0123abc

## Gets

- `POST /sellers` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/seller-onboarding.txt:17@0123abc`

## Sends

- `table sellers` (sql) to [accounts-db](accounts-db.md), live. 
  - Proof: `seller-onboarding/src/accounts-db.txt:17@0123abc`
- `Access.Grant` (grpc) to [access-service](access-service.md), live. 
  - Proof: `seller-onboarding/src/access-service.txt:34@0123abc`
- `sellers.onboarded.v1` (kafka) to [notifier](notifier.md), live. 
  - Proof: `seller-onboarding/src/notifier.txt:51@0123abc`
