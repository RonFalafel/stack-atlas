# eta-predictor

Guesses when a parcel arrives.

- Where: Harbor platform / Delivery
- Repo: eta-predictor
- Proof: eta-predictor/deploy/service.yaml:12@0123abc

## Gets

- `Eta.Predict` (grpc) from [tracking-api](tracking-api.md), live. 
  - Proof: `tracking/src/eta-predictor.txt:34@0123abc`

## Sends

- `GET /models/eta` (http) to [model-registry](model-registry.md), live. 
  - Proof: `eta-predictor/src/model-registry.txt:17@0123abc`
- `Features.Get` (grpc) to [feature-store](feature-store.md), dev. 
  - Proof: `eta-predictor/src/feature-store.txt:34@0123abc`
