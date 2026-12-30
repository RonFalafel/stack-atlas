# kibana

The page for searching the logs.

- Where: Logs and traces add-ons
- Repo: microservices-demo
- Runs: Kubernetes add-on, node port 31601
- Proof: microservices-demo/deploy/kubernetes/manifests-logging/kibana.yml:20@9dff06fae4

## Sends

- `Kibana's Elasticsearch address` (http) to [elasticsearch](elasticsearch.md), unknown. Back come the lines that people see when they search. No setting names the address. Only the start order in the Compose file links the two.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:7-11@9dff06fae4`
