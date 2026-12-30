# elasticsearch

Keeps the logs so that people can search them.

- Where: Logs and traces add-ons
- Repo: microservices-demo
- Runs: Kubernetes add-on (manifests-logging), or an extra Compose file
- Proof: microservices-demo/deploy/kubernetes/manifests-logging/elasticsearch.yml:20@9dff06fae4

## Gets

- `elk.conf` (http) from [fluentd](fluentd.md), unknown. The logs of all containers. The file elk.conf is inside the image log-server, whose code is not in these repos. The name and the start order point to Elasticsearch, the line that sends was not seen.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-logging/fluentd-daemon.yml:24-25@9dff06fae4`, `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:17-18@9dff06fae4`
- `Kibana's Elasticsearch address` (http) from [kibana](kibana.md), unknown. Back come the lines that people see when they search. No setting names the address. Only the start order in the Compose file links the two.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:7-11@9dff06fae4`
