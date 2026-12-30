# orders

The heart of a purchase: collects customer, address, card and cart, asks for the payment, sends the parcel off and saves the order. Any step that takes over 5 seconds stops the order.

- Where: Sock Shop / Checkout
- Repo: orders
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:340@9dff06fae4, orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:50@546a10c92d, orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:117@546a10c92d

## Gets

- `POST /orders` (http) from [front-end](front-end.md), live. Doesn't hold the order itself, only four addresses: of the customer, the address, the card and the cart. The orders service fetches what is behind them.
  - Proof: `front-end/api/orders/index.js:120-128@52dee656f4`, `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:50@546a10c92d`
  - Example, Request: `POST http://orders/orders` {"customer": "http://user/customers/customer-example-1", "address": "http://user/addresses/address-example-1", "card": "http://user/cards/card-example-1", "items": "http://carts/carts/customer-example-1/items"}
  - Example, Answer when the payment is refused: `406 Not Acceptable` {"message": "Payment declined: amount exceeds 105.00"}
- `GET /orders/search/customerId, GET /orders/:id` (http) from [front-end](front-end.md), live. The orders of one customer. The front-end asks for them sorted by date, but the query in orders takes no sorting.
  - Proof: `front-end/api/orders/index.js:22@52dee656f4`, `front-end/api/orders/index.js:44@52dee656f4`, `orders/src/main/java/works/weave/socks/orders/repositories/CustomerOrderRepository.java:11-14@546a10c92d`

## Sends

- `GET /customers/:id, GET /addresses/:id, GET /cards/:id` (http) to [user](user.md), live. Orders opens the links it got from the front-end and reads what is behind them, three calls at the same time. The card comes back with its full number and security code.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:62-70@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/services/AsyncGetService.java:59@546a10c92d`, `user/api/transport.go:62@e1a79e7786`, `user/api/transport.go:56@e1a79e7786`, `user/users/links.go:26@e1a79e7786`
  - Example, Request: `GET http://user/cards/card-example-1` 
  - Example, Answer: `200 OK` {"longNum": "0000000000001111", "expires": "01/99", "ccv": "000", "id": "card-example-1", "_links": {"card": {"href": "http://user/cards/card-example-1"}, "self": {"href": "http://user/cards/card-example-1"}}}
- `GET /carts/:id/items` (http) to [carts](carts.md), live. Orders reads the cart by itself, through the link from the front-end, and adds up the price.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:71@546a10c92d`, `front-end/api/orders/index.js:74@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:39-40@f4e8005166`
  - Example, Request: `GET http://carts/carts/customer-example-1/items` 
  - Example, Answer: `200 OK` [{"id": "item-example-3", "itemId": "sock-example-1", "quantity": 2, "unitPrice": 17.49}]
- `POST /paymentAuth` (http) to [payment](payment.md), live. Sends the card, the address and the total with 4.99 for shipping. The order goes on only when the answer says authorised.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:85-89@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/config/OrdersConfigurationProperties.java:12@546a10c92d`, `payment/transport.go:29@384e33447d`
  - Example, Request: `POST http://payment/paymentAuth` {"address": {"id": "address-example-1", "number": "1", "street": "Example Road", "city": "Sampleton", "postcode": "EX1 1EX", "country": "Nowhere"}, "card": {"id": "card-example-1", "longNum": "0000000000001111", "expires": "01/99", "ccv": "000"}, "customer": {"id": "customer-example-1", "firstName": "Ada", "lastName": "Example", "username": "ada_example"}, "amount": 39.97}
  - Example, Answer: `200 OK` {"authorised": true, "message": "Payment authorised"}
- `POST /shipping` (http) to [shipping](shipping.md), live. A new parcel with a random id and the customer's id as its name. No address and no order id are in it, so shipping can't know where the parcel goes.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:101-103@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/config/OrdersConfigurationProperties.java:16@546a10c92d`, `shipping/src/main/java/works/weave/socks/shipping/controllers/ShippingController.java:37@9c0fbfa318`
  - Example, Request and answer: `POST http://shipping/shipping` {"id": "parcel-example-9", "name": "customer-example-1"}
- `save CustomerOrder` (mongodb) to [orders-db](orders-db.md), live. The last step. The order is saved after the payment and after the parcel is sent off. If this step fails, the payment and the parcel are not taken back.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:117@546a10c92d`, `orders/src/main/resources/application.properties:2@546a10c92d`
  - Example, Document: `customerOrder` {"_id": "order-example-7", "customerId": "customer-example-1", "customer": {"firstName": "Ada", "lastName": "Example"}, "address": {"street": "Example Road", "city": "Sampleton"}, "card": {"longNum": "0000000000001111"}, "items": [{"itemId": "sock-example-1", "quantity": 2, "unitPrice": 17.49}], "shipment": {"_id": "parcel-example-9", "name": "customer-example-1"}, "date": "2030-01-01T10:00:00Z", "total": 39.97}
- `findByCustomerId` (mongodb) to [orders-db](orders-db.md), live. For the page with past orders.
  - Proof: `orders/src/main/java/works/weave/socks/orders/repositories/CustomerOrderRepository.java:12-14@546a10c92d`
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:377@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `orders/src/main/java/works/weave/socks/orders/config/PrometheusAutoConfiguration.java:30-33@546a10c92d`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:51-53@9dff06fae4`
- `spring.zipkin` (http) to [jaeger](jaeger.md), off. Built in, but turned off. The start options turn it off. The Helm chart can set ZIPKIN, but the code reads zipkin_enabled. So a checkout can't be followed from end to end.
  - Proof: `orders/src/main/resources/application.properties:5@546a10c92d`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:343@9dff06fae4`
