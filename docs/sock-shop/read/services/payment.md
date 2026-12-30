# payment

Says yes to every amount up to 105, and no above it. It doesn't look at the card and talks to no bank.

- Where: Sock Shop / Checkout
- Repo: payment
- Runs: Kubernetes, 1 pod. The Helm chart raises the limit to 200
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:465@9dff06fae4, payment/service.go:50-55@384e33447d, payment/cmd/paymentsvc/main.go:28@384e33447d

## Gets

- `POST /paymentAuth` (http) from [orders](orders.md), live. Sends the card, the address and the total with 4.99 for shipping. The order goes on only when the answer says authorised.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:85-89@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/config/OrdersConfigurationProperties.java:12@546a10c92d`, `payment/transport.go:29@384e33447d`
  - Example, Request: `POST http://payment/paymentAuth` {"address": {"id": "address-example-1", "number": "1", "street": "Example Road", "city": "Sampleton", "postcode": "EX1 1EX", "country": "Nowhere"}, "card": {"id": "card-example-1", "longNum": "0000000000001111", "expires": "01/99", "ccv": "000"}, "customer": {"id": "customer-example-1", "firstName": "Ada", "lastName": "Example", "username": "ada_example"}, "amount": 39.97}
  - Example, Answer: `200 OK` {"authorised": true, "message": "Payment authorised"}

## Sends

- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:504@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `payment/transport.go:43@384e33447d`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:76-78@9dff06fae4`
- `POST /api/v1/spans` (http) to [jaeger](jaeger.md), partial. Where the time of each request went. Only when payment is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `payment/cmd/paymentsvc/main.go:54@384e33447d`, `microservices-demo/deploy/kubernetes/manifests-jaeger/payment-dep.yaml:32-33@9dff06fae4`
