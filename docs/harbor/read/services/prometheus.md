# prometheus

Metrics of every service.

- Where: Watching it run
- Repo: monitoring
- Proof: monitoring/deploy/service.yaml:12@0123abc

## Gets

- `GET /metrics` (http) from [bff-partners](bff-partners.md), live. prometheus comes and takes it.
  - Proof: `bff-partners/src/prometheus.txt:221@0123abc`
- `GET /metrics` (http) from [bff-shop](bff-shop.md), live. prometheus comes and takes it.
  - Proof: `bff-shop/src/prometheus.txt:255@0123abc`
- `GET /metrics` (http) from [checkout-service](checkout-service.md), live. prometheus comes and takes it.
  - Proof: `checkout/src/prometheus.txt:153@0123abc`
- `GET /metrics` (http) from [courier-dispatch](courier-dispatch.md), live. prometheus comes and takes it.
  - Proof: `courier-dispatch/src/prometheus.txt:68@0123abc`
- `GET /metrics` (http) from [edge-gateway](edge-gateway.md), live. prometheus comes and takes it.
  - Proof: `edge-gateway/src/prometheus.txt:119@0123abc`
- `GET /metrics` (http) from [event-collector](event-collector.md), live. prometheus comes and takes it.
  - Proof: `event-collector/src/prometheus.txt:34@0123abc`
- `GET /metrics` (http) from [auth-service](auth-service.md), live. prometheus comes and takes it.
  - Proof: `identity/src/prometheus.txt:85@0123abc`
- `GET /metrics` (http) from [notifier](notifier.md), live. prometheus comes and takes it.
  - Proof: `notifier/src/prometheus.txt:102@0123abc`
- `GET /metrics` (http) from [order-service](order-service.md), live. prometheus comes and takes it.
  - Proof: `orders/src/prometheus.txt:136@0123abc`
- `GET /metrics` (http) from [payment-gateway](payment-gateway.md), live. prometheus comes and takes it.
  - Proof: `payments/src/prometheus.txt:119@0123abc`
- `GET /metrics` (http) from [search-api](search-api.md), live. prometheus comes and takes it.
  - Proof: `search/src/prometheus.txt:51@0123abc`
- `GET /metrics` (http) from [stock-service](stock-service.md), live. prometheus comes and takes it.
  - Proof: `stock/src/prometheus.txt:68@0123abc`
- `GET /metrics` (http) from [stream-enricher](stream-enricher.md), live. prometheus comes and takes it.
  - Proof: `stream-jobs/src/prometheus.txt:119@0123abc`

## Sends

- `PromQL` (http) to [grafana](grafana.md), live. 
  - Proof: `monitoring/src/grafana.txt:17@0123abc`
- `POST /alerts` (http) to [alert-router](alert-router.md), live. 
  - Proof: `monitoring/src/alert-router.txt:34@0123abc`
