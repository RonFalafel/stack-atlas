# data-warehouse

All data for reports and training.

- Where: Data stores
- Repo: lake-loader
- Proof: lake-loader/deploy/service.yaml:12@0123abc

## Gets

- `table audit` (sql) from [audit-log](audit-log.md), live. 
  - Proof: `audit-log/src/data-warehouse.txt:17@0123abc`
- `table assignments` (sql) from [experiments](experiments.md), live. 
  - Proof: `experiments/src/data-warehouse.txt:17@0123abc`
- `COPY INTO raw.*` (sql) from [lake-loader](lake-loader.md), live. 
  - Proof: `lake-loader/src/data-warehouse.txt:17@0123abc`
- `views of finance and sales` (sql) from [metrics-api](metrics-api.md), live. 
  - Proof: `metrics-api/src/data-warehouse.txt:17@0123abc`
- `training sets` (sql) from [model-trainer](model-trainer.md), live. 
  - Proof: `model-trainer/src/data-warehouse.txt:17@0123abc`
- `view seller_daily` (sql) from [seller-stats](seller-stats.md), live. 
  - Proof: `seller-stats/src/data-warehouse.txt:17@0123abc`
