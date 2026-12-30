# experiments

Who sees which version.

- Where: Harbor platform / Data and learning
- Repo: experiments
- Proof: experiments/deploy/service.yaml:12@0123abc

## Gets

- `Experiments.Assign` (grpc) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/experiments.txt:204@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. experiments comes and takes it.
  - Proof: `config-service/src/experiments.txt:272@0123abc`
- `events.visits.v1` (kafka) from [sessionizer](sessionizer.md), live. 
  - Proof: `stream-jobs/src/experiments.txt:85@0123abc`

## Sends

- `table assignments` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `experiments/src/data-warehouse.txt:17@0123abc`
