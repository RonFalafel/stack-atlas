# audit-log

Keeps what staff and sellers changed.

- Where: Harbor platform / Shared
- Repo: audit-log
- Proof: audit-log/deploy/service.yaml:12@0123abc

## Gets

- `audit.events.v1` (kafka) from [access-service](access-service.md), live. 
  - Proof: `access-service/src/audit-log.txt:34@0123abc`
- `audit.events.v1` (kafka) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/audit-log.txt:204@0123abc`
- `audit.events.v1` (kafka) from [promotions](promotions.md), live. 
  - Proof: `promotions/src/audit-log.txt:17@0123abc`
- `audit.events.v1` (kafka) from [refunds](refunds.md), live. 
  - Proof: `refunds/src/audit-log.txt:68@0123abc`

## Sends

- `table audit` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `audit-log/src/data-warehouse.txt:17@0123abc`
