# fluentd

Reads what the containers print and passes it to Elasticsearch.

- Where: Logs and traces add-ons
- Repo: microservices-demo
- Runs: Kubernetes add-on, one per node, or an extra Compose file
- Aliases: log-server
- Proof: microservices-demo/deploy/kubernetes/manifests-logging/fluentd-daemon.yml:21-29@9dff06fae4, microservices-demo/deploy/docker-compose/docker-compose.logging.yml:14-20@9dff06fae4

## Gets

- `logging driver fluentd` (logs) from [carts](carts.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:41-43@9dff06fae4`
- `logging driver fluentd` (logs) from [catalogue](catalogue.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:31-33@9dff06fae4`
- `logging driver fluentd` (logs) from [edge-router](edge-router.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:26-28@9dff06fae4`
- `logging driver fluentd` (logs) from [front-end](front-end.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:21-23@9dff06fae4`
- `logging driver fluentd` (logs) from [catalogue-db](catalogue-db.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:36-38@9dff06fae4`
- `logging driver fluentd` (logs) from [user-db](user-db.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:86-88@9dff06fae4`
- `logging driver fluentd` (logs) from [carts-db](carts-db.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:46-48@9dff06fae4`
- `logging driver fluentd` (logs) from [orders-db](orders-db.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:56-58@9dff06fae4`
- `logging driver fluentd` (logs) from [rabbitmq](rabbitmq.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:71-73@9dff06fae4`
- `logging driver fluentd` (logs) from [load-test](load-test.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:91-93@9dff06fae4`
- `logging driver fluentd` (logs) from [orders](orders.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:51-53@9dff06fae4`
- `logging driver fluentd` (logs) from [payment](payment.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:76-78@9dff06fae4`
- `logging driver fluentd` (logs) from [queue-master](queue-master.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:66-68@9dff06fae4`
- `logging driver fluentd` (logs) from [shipping](shipping.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:61-63@9dff06fae4`
- `logging driver fluentd` (logs) from [user](user.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:81-83@9dff06fae4`

## Sends

- `elk.conf` (http) to [elasticsearch](elasticsearch.md), unknown. The logs of all containers. The file elk.conf is inside the image log-server, whose code is not in these repos. The name and the start order point to Elasticsearch, the line that sends was not seen.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-logging/fluentd-daemon.yml:24-25@9dff06fae4`, `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:17-18@9dff06fae4`
