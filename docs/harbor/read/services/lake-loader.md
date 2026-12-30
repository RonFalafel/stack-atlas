# lake-loader

Loads topics into the data warehouse.

- Where: Harbor platform / Data and learning
- Repo: lake-loader
- Proof: lake-loader/deploy/service.yaml:12@0123abc

## Gets

- `ledger.entries.v1` (kafka) from [ledger](ledger.md), live. 
  - Proof: `ledger/src/lake-loader.txt:51@0123abc`
- `events.clean.v2` (kafka) from [stream-enricher](stream-enricher.md), live. 
  - Proof: `stream-jobs/src/lake-loader.txt:51@0123abc`
- `events.visits.v1` (kafka) from [sessionizer](sessionizer.md), live. 
  - Proof: `stream-jobs/src/lake-loader.txt:68@0123abc`

## Sends

- `COPY INTO raw.*` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `lake-loader/src/data-warehouse.txt:17@0123abc`
