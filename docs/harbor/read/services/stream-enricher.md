# stream-enricher

Adds product and session to each event.

- Where: Harbor platform / Data and learning
- Repo: stream-jobs
- Proof: stream-jobs/deploy/service.yaml:12@0123abc

## Gets

- `events.raw.v2` (kafka) from [event-collector](event-collector.md), live. 
  - Proof: `event-collector/src/stream-enricher.txt:17@0123abc`
  - Example, Message: `topic events.raw.v2` {"kind": "product_view", "sku": "mug-blue", "session": "s_9"}
- `orders.events.v3` (kafka) from [order-service](order-service.md), live. 
  - Proof: `orders/src/stream-enricher.txt:102@0123abc`

## Sends

- `events.clean.v2` (kafka) to [sessionizer](sessionizer.md), live. 
  - Proof: `stream-jobs/src/sessionizer.txt:17@0123abc`
- `events.clean.v2` (kafka) to [feature-store](feature-store.md), live. 
  - Proof: `stream-jobs/src/feature-store.txt:34@0123abc`
- `events.clean.v2` (kafka) to [lake-loader](lake-loader.md), live. 
  - Proof: `stream-jobs/src/lake-loader.txt:51@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `stream-jobs/src/prometheus.txt:119@0123abc`
