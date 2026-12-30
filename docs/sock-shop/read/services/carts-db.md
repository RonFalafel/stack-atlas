# carts-db

MongoDB with the carts and their items.

- Where: Stores
- Repo: microservices-demo
- Runs: Kubernetes, 1 pod, no volume
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:94@9dff06fae4

## Gets

- `save and delete Cart, Item` (mongodb) from [carts](carts.md), live. Saves a cart and its items, or deletes them.
  - Proof: `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:23@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:28@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:49@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/configuration/BeanConfiguration.java:44@f4e8005166`, `carts/src/main/resources/application.properties:2@f4e8005166`
- `findByCustomerId` (mongodb) from [carts](carts.md), live. Looks a cart up by customer or session.
  - Proof: `carts/src/main/java/works/weave/socks/cart/cart/CartResource.java:30@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/repositories/CartRepository.java:12@f4e8005166`

## Sends

- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:46-48@9dff06fae4`
