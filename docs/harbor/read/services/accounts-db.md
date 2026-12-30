# accounts-db

People and sellers.

- Where: Data stores
- Repo: identity
- Proof: identity/deploy/service.yaml:12@0123abc

## Gets

- `table roles` (sql) from [access-service](access-service.md), live. 
  - Proof: `access-service/src/accounts-db.txt:17@0123abc`
- `table consents` (sql) from [consent-service](consent-service.md), live. 
  - Proof: `consent-service/src/accounts-db.txt:17@0123abc`
- `table credentials` (sql) from [auth-service](auth-service.md), live. 
  - Proof: `identity/src/accounts-db.txt:17@0123abc`
- `tables people, addresses` (sql) from [account-service](account-service.md), live. 
  - Proof: `identity/src/accounts-db.txt:51@0123abc`
- `table sellers` (sql) from [seller-onboarding](seller-onboarding.md), live. 
  - Proof: `seller-onboarding/src/accounts-db.txt:17@0123abc`
