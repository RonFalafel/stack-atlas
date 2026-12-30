# catalogue

The list of socks, with prices, tags and pictures. It only reads.

- Where: Sock Shop / Browse
- Repo: catalogue
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:151@9dff06fae4, catalogue/transport.go:38@925e08ee17

## Gets

- `GET /catalogue, GET /catalogue/{id}, GET /catalogue/size, GET /tags` (http) from [front-end](front-end.md), live. For the pages, and again when a sock goes into the cart, to get its price.
  - Proof: `front-end/api/catalogue/index.js:17-23@52dee656f4`, `front-end/api/cart/index.js:77@52dee656f4`, `catalogue/transport.go:38@925e08ee17`, `catalogue/transport.go:58@925e08ee17`
  - Example, Request: `GET http://catalogue/catalogue/sock-example-1` 
  - Example, Answer: `200 OK` {"id": "sock-example-1", "name": "Example stripes", "description": "A made-up sock.", "imageUrl": ["/catalogue/images/example_1.jpg", "/catalogue/images/example_2.jpg"], "price": 17.49, "count": 120, "tag": ["blue", "formal"]}
- `GET /catalogue/images/*` (http) from [front-end](front-end.md), live. Pictures of the socks, from files inside the catalogue's image.
  - Proof: `front-end/api/catalogue/index.js:10-14@52dee656f4`, `catalogue/transport.go:78-81@925e08ee17`

## Sends

- `SELECT sock, sock_tag, tag` (sql) to [catalogue-db](catalogue-db.md), live. Every list and every single sock is a query. Nothing is ever written. The number of socks in stock (count) is shown but never goes down after an order.
  - Proof: `catalogue/service.go:55@925e08ee17`, `catalogue/service.go:154@925e08ee17`, `catalogue/cmd/cataloguesvc/main.go:48@925e08ee17`
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:193@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `catalogue/transport.go:92@925e08ee17`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:31-33@9dff06fae4`
- `POST /api/v1/spans` (http) to [jaeger](jaeger.md), partial. Where the time of each request went. Only when catalogue is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `catalogue/cmd/cataloguesvc/main.go:89@925e08ee17`, `microservices-demo/deploy/kubernetes/manifests-jaeger/catalogue-dep.yaml:22-24@9dff06fae4`
