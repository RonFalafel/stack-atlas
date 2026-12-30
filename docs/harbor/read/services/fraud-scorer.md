# fraud-scorer

Scores each payment before it is taken.

- Where: Harbor platform / Payments
- Repo: fraud-scorer
- Proof: fraud-scorer/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. fraud-scorer comes and takes it.
  - Proof: `config-service/src/fraud-scorer.txt:306@0123abc`
- `Fraud.Score` (grpc) from [payment-gateway](payment-gateway.md), live. 
  - Proof: `payments/src/fraud-scorer.txt:17@0123abc`

## Sends

- `Features.Get` (grpc) to [feature-store](feature-store.md), live. 
  - Proof: `fraud-scorer/src/feature-store.txt:17@0123abc`
- `GET /models/fraud` (http) to [model-registry](model-registry.md), live. 
  - Proof: `fraud-scorer/src/model-registry.txt:34@0123abc`
