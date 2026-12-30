# jaeger

Shows how one request travels through the services. It listens under the name zipkin. The Helm chart has the real Zipkin in its place, with its own MySQL, turned off by default.

- Where: Logs and traces add-ons
- Repo: microservices-demo
- Runs: Kubernetes add-on (manifests-jaeger)
- Aliases: zipkin, zipkin-mysql, zipkin-cron
- Proof: microservices-demo/deploy/kubernetes/helm-chart/templates/zipkin-dep.yaml:23-27@9dff06fae4, microservices-demo/deploy/kubernetes/helm-chart/values.yaml:242@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-jaeger/jaeger.yaml:45-48@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-jaeger/jaeger.yaml:133-137@9dff06fae4

## Gets

- `spring.zipkin` (http) from [carts](carts.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `carts/src/main/resources/application.properties:5@f4e8005166`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:29@9dff06fae4`
- `POST /api/v1/spans` (http) from [catalogue](catalogue.md), partial. Where the time of each request went. Only when catalogue is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `catalogue/cmd/cataloguesvc/main.go:89@925e08ee17`, `microservices-demo/deploy/kubernetes/manifests-jaeger/catalogue-dep.yaml:22-24@9dff06fae4`
- `spring.zipkin` (http) from [orders](orders.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `orders/src/main/resources/application.properties:5@546a10c92d`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:343@9dff06fae4`
- `POST /api/v1/spans` (http) from [payment](payment.md), partial. Where the time of each request went. Only when payment is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `payment/cmd/paymentsvc/main.go:54@384e33447d`, `microservices-demo/deploy/kubernetes/manifests-jaeger/payment-dep.yaml:32-33@9dff06fae4`
- `spring.zipkin` (http) from [shipping](shipping.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `shipping/src/main/resources/application.properties:5@9c0fbfa318`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:712@9dff06fae4`
- `POST /api/v1/spans` (http) from [user](user.md), partial. Where the time of each request went. Only when user is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `user/main.go:81@e1a79e7786`, `microservices-demo/deploy/kubernetes/manifests-jaeger/user-dep.yaml:34-35@9dff06fae4`
