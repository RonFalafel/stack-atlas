# feature-store

Serves fresh features to the models.

- Where: Harbor platform / Search and advice
- Repo: feature-store
- Proof: feature-store/deploy/service.yaml:12@0123abc

## Gets

- `Features.Get` (grpc) from [eta-predictor](eta-predictor.md), dev. 
  - Proof: `eta-predictor/src/feature-store.txt:34@0123abc`
- `Features.Get` (grpc) from [fraud-scorer](fraud-scorer.md), live. 
  - Proof: `fraud-scorer/src/feature-store.txt:17@0123abc`
- `Features.Get` (grpc) from [recommendations](recommendations.md), live. 
  - Proof: `recommendations/src/feature-store.txt:17@0123abc`
- `Features.Get` (grpc) from [search-ranker](search-ranker.md), live. 
  - Proof: `search-ranker/src/feature-store.txt:17@0123abc`
- `events.clean.v2` (kafka) from [stream-enricher](stream-enricher.md), live. 
  - Proof: `stream-jobs/src/feature-store.txt:34@0123abc`
