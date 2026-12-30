# prometheus

Asks every service for its numbers every 15 seconds and checks one alert rule.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on (manifests-monitoring), or an extra Compose file
- Proof: microservices-demo/deploy/kubernetes/manifests-monitoring/06-prometheus-dep.yaml:25@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:9@9dff06fae4

## Gets

- `GET /metrics` (http) from [carts](carts.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:63@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `carts/src/main/resources/application.properties:10@f4e8005166`
- `GET /metrics` (http) from [catalogue](catalogue.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:193@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `catalogue/transport.go:92@925e08ee17`
- `GET /metrics` (http) from [front-end](front-end.md), partial. Number and duration of requests, as http_request_duration_seconds. On Docker Compose, Prometheus asks the edge-router for this, and that passes it on. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:308@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `front-end/api/metrics/index.js:47@52dee656f4`, `microservices-demo/deploy/docker-compose/prometheus.yml:19-23@9dff06fae4`
- `GET /metrics, port 9100` (http) from [node-exporter](node-exporter.md), partial. The dashboard about the machines is drawn from these. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:159-165@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/25-prometheus-node-exporter-daemonset.yaml:48-51@9dff06fae4`, `microservices-demo/deploy/docker-compose/prometheus.yml:73@9dff06fae4`
- `GET /metrics, port 8080` (http) from [kube-state-metrics](kube-state-metrics.md), partial. Collected, but none of the dashboards in the repo asks for them. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:156-158@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/13-kube-state-dep.yaml:29-31@9dff06fae4`
- `GET /metrics, port 9102` (http) from [node-directory-size-metrics](node-directory-size-metrics.md), partial. Collected, but none of the dashboards in the repo asks for them. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/08-prometheus-exporter-disk-usage-ds.yaml:22-23@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:111-117@9dff06fae4`
- `GET /metrics, port 9090` (http) from [rabbitmq](rabbitmq.md), partial. From the exporter next to rabbitmq, not from rabbitmq itself. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:618-619@9dff06fae4`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:605-609@9dff06fae4`
- `data source prometheus` (http) from [grafana](grafana.md), partial. Grafana asks Prometheus whenever someone looks at a dashboard. The shop's dashboard asks for request_duration_seconds. In the code of today only shipping sends that name.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/20-grafana-configmap.yaml:4164-4171@9dff06fae4`
- `GET /metrics` (http) from [orders](orders.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:377@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `orders/src/main/java/works/weave/socks/orders/config/PrometheusAutoConfiguration.java:30-33@546a10c92d`
- `GET /metrics` (http) from [payment](payment.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:504@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `payment/transport.go:43@384e33447d`
- `GET /prometheus` (http) from [queue-master](queue-master.md), partial. Numbers of the Java process. On Kubernetes nothing tells Prometheus about this path, so it asks /metrics there. What comes back is not confirmed. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/docker-compose/prometheus.yml:63-67@9dff06fae4`, `queue-master/src/main/java/works/weave/socks/queuemaster/controllers/PrometheusEndpoint.java:16@7dc33721c7`
- `GET /metrics` (http) from [shipping](shipping.md), partial. Number and duration of requests, as request_duration_seconds. The only service that still uses the old name, which is the name that the alert rule watches. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:746@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `shipping/src/main/java/works/weave/socks/shipping/configuration/PrometheusAutoConfiguration.java:30-33@9c0fbfa318`
- `GET /metrics` (http) from [user](user.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:820@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `user/api/transport.go:98@e1a79e7786`

## Sends

- `alert HighErrorRate` (http) to [alertmanager](alertmanager.md), partial. Fires when a service gives more than one error 500 per second, for 5 minutes. The rule watches request_duration_seconds_count. In the code of today only shipping sends it; the others say http_request_duration_seconds. So an error in orders would stay silent.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/05-prometheus-alertrules.yaml:14-16@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:12-16@9dff06fae4`, `shipping/src/main/java/works/weave/socks/shipping/middleware/HTTPMonitoringInterceptor.java:23@9c0fbfa318`
