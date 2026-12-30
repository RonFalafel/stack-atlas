# carts

One cart per customer, or per session before the login. It believes the price that the front-end sends.

- Where: Sock Shop / Browse
- Repo: carts
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:26@9dff06fae4, carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:21@f4e8005166

## Gets

- `POST /carts/:id/items, PATCH /carts/:id/items, DELETE /carts/:id/items/:itemId` (http) from [front-end](front-end.md), live. The id is the customer's, or the session's before login. The price comes from the catalogue, not from the browser.
  - Proof: `front-end/api/cart/index.js:83-90@52dee656f4`, `front-end/api/cart/index.js:131-138@52dee656f4`, `front-end/api/cart/index.js:51-55@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:45@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:76@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:63@f4e8005166`
  - Example, Request: `POST http://carts/carts/customer-example-1/items` {"itemId": "sock-example-1", "unitPrice": 17.49}
  - Example, Answer: `201 Created` {"id": "item-example-3", "itemId": "sock-example-1", "quantity": 1, "unitPrice": 17.49}
- `DELETE /carts/:id` (http) from [front-end](front-end.md), live. Throws the whole cart away after an order.
  - Proof: `front-end/api/cart/index.js:28-32@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/CartsController.java:29@f4e8005166`
- `GET /carts/:id/merge?sessionId=` (http) from [front-end](front-end.md), live. After a login, the socks picked before it move into the customer's own cart. A GET that changes data.
  - Proof: `front-end/api/user/index.js:282-286@52dee656f4`, `front-end/api/user/index.js:217-221@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/CartsController.java:35@f4e8005166`
- `GET /carts/:id/items` (http) from [front-end](front-end.md), live. For the cart page and the counter. A look at a cart that isn't there makes a new, empty one.
  - Proof: `front-end/api/cart/index.js:16@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:39-40@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/cart/CartResource.java:28-35@f4e8005166`
- `GET /carts/:id/items` (http) from [orders](orders.md), live. Orders reads the cart by itself, through the link from the front-end, and adds up the price.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:71@546a10c92d`, `front-end/api/orders/index.js:74@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:39-40@f4e8005166`
  - Example, Request: `GET http://carts/carts/customer-example-1/items` 
  - Example, Answer: `200 OK` [{"id": "item-example-3", "itemId": "sock-example-1", "quantity": 2, "unitPrice": 17.49}]

## Sends

- `save and delete Cart, Item` (mongodb) to [carts-db](carts-db.md), live. Saves a cart and its items, or deletes them.
  - Proof: `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:23@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:28@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:49@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:44@f4e8005166`, `carts/src/main/resources/application.properties:2@f4e8005166`
- `findByCustomerId` (mongodb) to [carts-db](carts-db.md), live. Looks a cart up by customer or session.
  - Proof: `carts/src/main/java/works/weave/socks/cart/cart/CartResource.java:30@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/repositories/CartRepository.java:12@f4e8005166`
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:63@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `carts/src/main/resources/application.properties:10@f4e8005166`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:41-43@9dff06fae4`
- `spring.zipkin` (http) to [jaeger](jaeger.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `carts/src/main/resources/application.properties:5@f4e8005166`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:29@9dff06fae4`
