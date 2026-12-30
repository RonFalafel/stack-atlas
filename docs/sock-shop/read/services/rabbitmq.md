# rabbitmq

Holds the parcels until queue-master takes them. The queue isn't durable: a restart empties it.

- Where: Sock Shop / Delivery
- Repo: microservices-demo
- Runs: Kubernetes, 1 pod, with a metrics exporter next to it
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:589@9dff06fae4, shipping/src/main/java/works/weave/socks/shipping/configuration/RabbitMqConfiguration.java:52@9c0fbfa318

## Gets

- `shipping-task` (rabbitmq) from [shipping](shipping.md), live. One message per order. Sent with the queue's name as the key. The exchange shipping-task-exchange is made as well, but no message goes through it.
  - Proof: `shipping/src/main/java/works/weave/socks/shipping/controllers/ShippingController.java:43@9c0fbfa318`, `shipping/src/main/java/works/weave/socks/shipping/configuration/RabbitMqConfiguration.java:18@9c0fbfa318`, `shipping/src/main/resources/application.properties:2@9c0fbfa318`
  - Example, Message: `queue shipping-task` {"id": "parcel-example-9", "name": "customer-example-1"}

## Sends

- `shipping-task` (rabbitmq) to [queue-master](queue-master.md), live. queue-master listens on the queue all the time. queue-master comes and takes it.
  - Proof: `queue-master/src/main/java/works/weave/socks/queuemaster/configuration/ShippingConsumerConfiguration.java:34-38@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/configuration/ShippingConsumerConfiguration.java:15@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:13@7dc33721c7`
- `GET /metrics, port 9090` (http) to [prometheus](prometheus.md), partial. From the exporter next to rabbitmq, not from rabbitmq itself. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:618-619@9dff06fae4`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:605-609@9dff06fae4`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:71-73@9dff06fae4`
