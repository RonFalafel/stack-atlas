# grafana

Dashboards about the shop and the cluster. A job that runs once loads them, together with the address of Prometheus.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on, node port 31300, or an extra Compose file
- Proof: microservices-demo/deploy/kubernetes/manifests-monitoring/23-grafana-import-dash-batch.yaml:38@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-monitoring/23-grafana-import-dash-batch.yaml:49@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-monitoring/21-grafana-dep.yaml:22@9dff06fae4

## Sends

- `data source prometheus` (http) to [prometheus](prometheus.md), partial. Grafana asks Prometheus whenever someone looks at a dashboard. The shop's dashboard asks for request_duration_seconds. In the code of today only shipping sends that name.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/20-grafana-configmap.yaml:4164-4171@9dff06fae4`
