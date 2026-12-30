# seller-stats

Sales and visits for the portal.

- Where: Harbor platform / Sellers
- Repo: seller-stats
- Proof: seller-stats/deploy/service.yaml:12@0123abc

## Gets

- `GET /stats` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/seller-stats.txt:51@0123abc`

## Sends

- `view seller_daily` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `seller-stats/src/data-warehouse.txt:17@0123abc`
