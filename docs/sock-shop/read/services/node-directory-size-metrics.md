# disk usage

Lists the folders above 100 MB on every machine, every 5 minutes.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on, one per node
- Aliases: node-directory-size-metrics
- Proof: microservices-demo/deploy/kubernetes/manifests-monitoring/08-prometheus-exporter-disk-usage-ds.yaml:42@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-monitoring/08-prometheus-exporter-disk-usage-ds.yaml:57-60@9dff06fae4

## Sends

- `GET /metrics, port 9102` (http) to [prometheus](prometheus.md), partial. Collected, but none of the dashboards in the repo asks for them. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/08-prometheus-exporter-disk-usage-ds.yaml:22-23@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:111-117@9dff06fae4`
