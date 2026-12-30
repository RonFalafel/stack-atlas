# Slack

The channel #sockshop-ops. The installer brings the webhook.

- Where: Third party
- Proof: microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-configmap.yaml:20-24@9dff06fae4

## Gets

- `hooks.slack.com, #sockshop-ops` (webhook) from [alertmanager](alertmanager.md), partial. One message per group of alerts, and one more when it is over. Works after someone puts the webhook in the secret slack-hook-url. The Compose setup sends an email instead.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-configmap.yaml:27@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-alerting/alertmanager-dep.yaml:20-24@9dff06fae4`
