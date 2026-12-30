# model-trainer

Trains ranking, fraud and arrival models each night.

- Where: Harbor platform / Data and learning
- Repo: model-trainer
- Proof: model-trainer/deploy/service.yaml:12@0123abc

## Gets

- `POST /run` (http) from [scheduler](scheduler.md), live. 
  - Proof: `scheduler/src/model-trainer.txt:51@0123abc`

## Sends

- `training sets` (sql) to [data-warehouse](data-warehouse.md), live. 
  - Proof: `model-trainer/src/data-warehouse.txt:17@0123abc`
- `PUT /models/{name}` (http) to [model-registry](model-registry.md), live. 
  - Proof: `model-trainer/src/model-registry.txt:34@0123abc`
