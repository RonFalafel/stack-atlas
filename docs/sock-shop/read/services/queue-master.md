# queue-master

Takes a parcel from the queue and prints its name. That is all: the code that would start a worker is commented out.

- Where: Sock Shop / Delivery
- Repo: queue-master
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:535@9dff06fae4, queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:14-16@7dc33721c7

## Gets

- `shipping-task` (rabbitmq) from [rabbitmq](rabbitmq.md), live. queue-master listens on the queue all the time. queue-master comes and takes it.
  - Proof: `queue-master/src/main/java/works/weave/socks/queuemaster/configuration/ShippingConsumerConfiguration.java:34-38@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/configuration/ShippingConsumerConfiguration.java:15@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:13@7dc33721c7`

## Sends

- `docker run weaveworksdemos/worker` (docker) to [shipping-worker](shipping-worker.md), off. One container per parcel, over the Docker socket. The two calls are commented out. The Compose file still gives queue-master the Docker socket, which it no longer needs.
  - Proof: `queue-master/src/main/java/works/weave/socks/queuemaster/DockerSpawner.java:47-49@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:15-16@7dc33721c7`
- `GET /prometheus` (http) to [prometheus](prometheus.md), partial. Numbers of the Java process. On Kubernetes nothing tells Prometheus about this path, so it asks /metrics there. What comes back is not confirmed. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/docker-compose/prometheus.yml:63-67@9dff06fae4`, `queue-master/src/main/java/works/weave/socks/queuemaster/controllers/PrometheusEndpoint.java:16@7dc33721c7`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:66-68@9dff06fae4`
