# kube-state-metrics

What Kubernetes knows about its pods and deployments, as numbers.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on, 1 pod
- Proof: microservices-demo/deploy/kubernetes/manifests-monitoring/13-kube-state-dep.yaml:21@9dff06fae4

## Sends

- `GET /metrics, port 8080` (http) to [prometheus](prometheus.md), partial. Collected, but none of the dashboards in the repo asks for them. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:156-158@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/13-kube-state-dep.yaml:29-31@9dff06fae4`
