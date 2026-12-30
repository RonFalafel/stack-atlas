# orders-db

MongoDB with every order, including the customer, the card and the items at that moment.

- Where: Stores
- Repo: microservices-demo
- Runs: Kubernetes, 1 pod, no volume
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:408@9dff06fae4

## Gets

- `save CustomerOrder` (mongodb) from [orders](orders.md), live. The last step. The order is saved after the payment and after the parcel is sent off. If this step fails, the payment and the parcel are not taken back.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:117@546a10c92d`, `orders/src/main/resources/application.properties:2@546a10c92d`
  - Example, Document: `customerOrder` {"_id": "order-example-7", "customerId": "customer-example-1", "customer": {"firstName": "Ada", "lastName": "Example"}, "address": {"street": "Example Road", "city": "Sampleton"}, "card": {"longNum": "0000000000001111"}, "items": [{"itemId": "sock-example-1", "quantity": 2, "unitPrice": 17.49}], "shipment": {"_id": "parcel-example-9", "name": "customer-example-1"}, "date": "2030-01-01T10:00:00Z", "total": 39.97}
- `findByCustomerId` (mongodb) from [orders](orders.md), live. For the page with past orders.
  - Proof: `orders/src/main/java/works/weave/socks/orders/repositories/CustomerOrderRepository.java:12-14@546a10c92d`

## Sends

- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:56-58@9dff06fae4`
