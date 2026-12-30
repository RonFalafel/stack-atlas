# event-collector

Takes events from the shop and the apps.

- Where: Harbor platform / Data and learning
- Repo: event-collector
- Proof: event-collector/deploy/service.yaml:12@0123abc

## Gets

- `privacy.consents.v1` (kafka) from [consent-service](consent-service.md), live. 
  - Proof: `consent-service/src/event-collector.txt:34@0123abc`
- `POST /events` (http) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/event-collector.txt:102@0123abc`

## Sends

- `events.raw.v2` (kafka) to [stream-enricher](stream-enricher.md), live. 
  - Proof: `event-collector/src/stream-enricher.txt:17@0123abc`
  - Example, Message: `topic events.raw.v2` {"kind": "product_view", "sku": "mug-blue", "session": "s_9"}
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `event-collector/src/prometheus.txt:34@0123abc`
