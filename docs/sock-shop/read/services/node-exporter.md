# node-exporter

Processor, memory and disk of every machine in the cluster.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on, one per node, or an extra Compose file
- Aliases: nodeexporter
- Proof: microservices-demo/deploy/kubernetes/manifests-monitoring/25-prometheus-node-exporter-daemonset.yaml:30@9dff06fae4, microservices-demo/deploy/docker-compose/docker-compose.monitoring.yml:21-22@9dff06fae4

## Sends

- `GET /metrics, port 9100` (http) to [prometheus](prometheus.md), partial. The dashboard about the machines is drawn from these. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:159-165@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/25-prometheus-node-exporter-daemonset.yaml:48-51@9dff06fae4`, `microservices-demo/deploy/docker-compose/prometheus.yml:73@9dff06fae4`
