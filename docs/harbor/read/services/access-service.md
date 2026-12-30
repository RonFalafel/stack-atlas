# access-service

Which staff member or seller may do what.

- Where: Harbor platform / Identity
- Repo: access-service
- Proof: access-service/deploy/service.yaml:12@0123abc

## Gets

- `Access.Check` (grpc) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/access-service.txt:68@0123abc`
- `Access.Grant` (grpc) from [seller-onboarding](seller-onboarding.md), live. 
  - Proof: `seller-onboarding/src/access-service.txt:34@0123abc`

## Sends

- `table roles` (sql) to [accounts-db](accounts-db.md), live. 
  - Proof: `access-service/src/accounts-db.txt:17@0123abc`
- `audit.events.v1` (kafka) to [audit-log](audit-log.md), live. 
  - Proof: `access-service/src/audit-log.txt:34@0123abc`
