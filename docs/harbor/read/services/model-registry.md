# model-registry

Keeps every version of a model.

- Where: Harbor platform / Data and learning
- Repo: model-registry
- Proof: model-registry/deploy/service.yaml:12@0123abc

## Gets

- `GET /models/bots` (http) from [bot-shield](bot-shield.md), unknown. 
  - Proof: `bot-shield/src/model-registry.txt:17@0123abc`
- `GET /models/eta` (http) from [eta-predictor](eta-predictor.md), live. 
  - Proof: `eta-predictor/src/model-registry.txt:17@0123abc`
- `GET /models/fraud` (http) from [fraud-scorer](fraud-scorer.md), live. 
  - Proof: `fraud-scorer/src/model-registry.txt:34@0123abc`
- `PUT /models/{name}` (http) from [model-trainer](model-trainer.md), live. 
  - Proof: `model-trainer/src/model-registry.txt:34@0123abc`
- `GET /models/ranker` (http) from [search-ranker](search-ranker.md), live. 
  - Proof: `search-ranker/src/model-registry.txt:34@0123abc`
