# catalogue-db

MySQL with the socks, their prices and tags. The rows are part of the image.

- Where: Stores
- Repo: catalogue
- Runs: Kubernetes, 1 pod, no volume
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:224@9dff06fae4, catalogue/docker/catalogue-db/Dockerfile:7@925e08ee17

## Gets

- `SELECT sock, sock_tag, tag` (sql) from [catalogue](catalogue.md), live. Every list and every single sock is a query. Nothing is ever written. The number of socks in stock (count) is shown but never goes down after an order.
  - Proof: `catalogue/service.go:55@925e08ee17`, `catalogue/service.go:154@925e08ee17`, `catalogue/cmd/cataloguesvc/main.go:48@925e08ee17`

## Sends

- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:36-38@9dff06fae4`
