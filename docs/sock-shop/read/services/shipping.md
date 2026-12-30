# shipping

Puts each parcel in the queue and says yes at once. It also says yes when the queue is down, and then the parcel is lost.

- Where: Sock Shop / Delivery
- Repo: shipping
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:707@9dff06fae4, shipping/src/main/java/works/weave/socks/shipping/controllers/ShippingController.java:42-48@9c0fbfa318

## Gets

- `POST /shipping` (http) from [orders](orders.md), live. A new parcel with a random id and the customer's id as its name. No address and no order id are in it, so shipping can't know where the parcel goes.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:101-103@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/config/OrdersConfigurationProperties.java:16@546a10c92d`, `shipping/src/main/java/works/weave/socks/shipping/controllers/ShippingController.java:37@9c0fbfa318`
  - Example, Request and answer: `POST http://shipping/shipping` {"id": "parcel-example-9", "name": "customer-example-1"}

## Sends

- `shipping-task` (rabbitmq) to [rabbitmq](rabbitmq.md), live. One message per order. Sent with the queue's name as the key. The exchange shipping-task-exchange is made as well, but no message goes through it.
  - Proof: `shipping/src/main/java/works/weave/socks/shipping/controllers/ShippingController.java:43@9c0fbfa318`, `shipping/src/main/java/works/weave/socks/shipping/configuration/RabbitMqConfiguration.java:18@9c0fbfa318`, `shipping/src/main/resources/application.properties:2@9c0fbfa318`
  - Example, Message: `queue shipping-task` {"id": "parcel-example-9", "name": "customer-example-1"}
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as request_duration_seconds. The only service that still uses the old name, which is the name that the alert rule watches. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:746@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `shipping/src/main/java/works/weave/socks/shipping/configuration/PrometheusAutoConfiguration.java:30-33@9c0fbfa318`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:61-63@9dff06fae4`
- `spring.zipkin` (http) to [jaeger](jaeger.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `shipping/src/main/resources/application.properties:5@9c0fbfa318`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:712@9dff06fae4`
