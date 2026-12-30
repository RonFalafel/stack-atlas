# alertmanager

Turns a Prometheus alert into a chat message.

- Where: Metrics add-on
- Repo: microservices-demo
- Runs: Kubernetes add-on (manifests-alerting)
- Proof: microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-dep.yaml:18@9dff06fae4

## Gets

- `alert HighErrorRate` (http) from [prometheus](prometheus.md), partial. Fires when a service gives more than one error 500 per second, for 5 minutes. The rule watches request_duration_seconds_count. In the code of today only shipping sends it; the others say http_request_duration_seconds. So an error in orders would stay silent.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-monitoring/05-prometheus-alertrules.yaml:14-16@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:12-16@9dff06fae4`, `shipping/src/main/java/works/weave/socks/shipping/middleware/HTTPMonitoringInterceptor.java:23@9c0fbfa318`

## Sends

- `hooks.slack.com, #sockshop-ops` (webhook) to [slack](slack.md), partial. One message per group of alerts, and one more when it is over. Works after someone puts the webhook in the secret slack-hook-url. The Compose setup sends an email instead.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-configmap.yaml:27@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-dep.yaml:20-24@9dff06fae4`
