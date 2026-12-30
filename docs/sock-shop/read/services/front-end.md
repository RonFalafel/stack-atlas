# front-end

Serves the web pages and passes every call of the browser on to the right service. It also starts the checkout: it looks up the customer's links and hands them to orders.

- Where: Sock Shop / Front door
- Repo: front-end
- Runs: Kubernetes, 1 pod, node port 30001. With the Helm chart, behind an nginx ingress
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:268@9dff06fae4, front-end/server.js:48-51@52dee656f4, front-end/api/endpoints.js:18-26@52dee656f4

## Gets

- `http://front-end:8079` (http) from [edge-router](edge-router.md), partial. Passes requests on unchanged, no rules by path. Docker Compose only.
  - Proof: `edge-router/traefik.toml:17@d3d65f4ff4`, `front-end/server.js:55@52dee656f4`
- `POST /cart, POST /cart/update, DELETE /cart/:id` (http) from [browser](browser.md), live. Puts a sock in the cart, changes how many, or takes it out.
  - Proof: `front-end/public/js/client.js:136-138@52dee656f4`, `front-end/public/js/client.js:155@52dee656f4`, `front-end/public/basket.html:325-326@52dee656f4`, `front-end/api/cart/index.js:65@52dee656f4`, `front-end/api/cart/index.js:110@52dee656f4`, `front-end/api/cart/index.js:42@52dee656f4`
  - Example, Request: `POST /cart` {"id": "sock-example-1"}
  - Example, Answer: `201 Created` 
- `POST /orders` (http) from [browser](browser.md), live. The Place order button. The request is empty: who buys comes from the session. Needs the cookie logged_in. Without it the front-end answers with an error.
  - Proof: `front-end/public/js/client.js:94-96@52dee656f4`, `front-end/api/orders/index.js:48@52dee656f4`
  - Example, Request: `POST /orders
Cookie: logged_in=session-example` 
  - Example, Answer: `201 Created` {"id": "order-example-7", "customerId": "customer-example-1", "total": 39.97}
- `DELETE /cart` (http) from [browser](browser.md), live. Sent by the page after a good order. Nobody on the server side empties the cart. If the shopper closes the page right after the order, the socks stay in the cart.
  - Proof: `front-end/public/js/client.js:118-120@52dee656f4`, `front-end/public/js/client.js:102@52dee656f4`, `front-end/api/cart/index.js:25@52dee656f4`
- `GET /login` (http) from [browser](browser.md), live. Logs in with a name and password in the Authorization header. The answer sets the cookie logged_in.
  - Proof: `front-end/public/js/client.js:5-6@52dee656f4`, `front-end/public/js/client.js:23@52dee656f4`, `front-end/api/user/index.js:250@52dee656f4`
- `POST /register` (http) from [browser](browser.md), live. Makes an account and logs the shopper in.
  - Proof: `front-end/public/js/client.js:44-47@52dee656f4`, `front-end/api/user/index.js:180@52dee656f4`
- `POST /addresses, POST /cards` (http) from [browser](browser.md), live. Saves the address and the card that a checkout needs.
  - Proof: `front-end/public/js/client.js:198-201@52dee656f4`, `front-end/public/js/client.js:222-225@52dee656f4`, `front-end/api/user/index.js:45@52dee656f4`, `front-end/api/user/index.js:109@52dee656f4`
- `GET /*.html, /js/*, /css/*` (http) from [browser](browser.md), live. The pages of the shop come back as plain files.
  - Proof: `front-end/public/navbar.html:23@52dee656f4`, `front-end/server.js:21@52dee656f4`
- `GET /catalogue, GET /catalogue/:id, GET /catalogue/size, GET /tags` (http) from [browser](browser.md), live. Back come the socks with name, price and pictures, and the tags to filter by. The cart and the order page ask too, once for every sock on them. An old order is shown with the prices of today: the page multiplies the quantity by the price it gets here, not by the price that was paid.
  - Proof: `front-end/public/category.html:234@52dee656f4`, `front-end/public/customer-order.html:217@52dee656f4`, `front-end/api/catalogue/index.js:17-22@52dee656f4`
- `GET /cart` (http) from [browser](browser.md), live. For the cart page and the counter at the top of every page.
  - Proof: `front-end/public/basket.html:364@52dee656f4`, `front-end/public/navbar.html:213@52dee656f4`, `front-end/api/cart/index.js:12@52dee656f4`
- `GET /customers/:id, GET /card, GET /address` (http) from [browser](browser.md), live. Back come the name for the greeting, the saved address, and only the last four digits of the card. GET /customers/:id ignores the id in the address and uses the one in the session.
  - Proof: `front-end/public/js/client.js:172@52dee656f4`, `front-end/public/basket.html:427-437@52dee656f4`, `front-end/api/user/index.js:7@52dee656f4`, `front-end/api/user/index.js:65@52dee656f4`, `front-end/api/user/index.js:78@52dee656f4`, `front-end/api/user/index.js:88@52dee656f4`
- `GET /orders, GET /orders/:id` (http) from [browser](browser.md), live. The list of past orders, and the page of one order. The pages write "Shipped" next to every order. No service sends that state. GET /orders/:id asks for no login, so whoever has the id of an order can read it.
  - Proof: `front-end/public/customer-orders.html:166@52dee656f4`, `front-end/public/customer-order.html:205@52dee656f4`, `front-end/api/orders/index.js:11-16@52dee656f4`, `front-end/api/orders/index.js:43-45@52dee656f4`
- `locust --host front-end.sock-shop` (http) from [load-test](load-test.md), partial. The same, on Kubernetes. An extra Kubernetes file, off by default in the Helm chart. Which pages it opens is not known.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-loadtest/loadtest-dep.yaml:28@9dff06fae4`

## Sends

- `GET /login, POST /register` (http) to [user](user.md), live. Passes the name and password on. The user service answers with the customer's id.
  - Proof: `front-end/api/user/index.js:255-261@52dee656f4`, `front-end/api/user/index.js:181-192@52dee656f4`, `user/api/transport.go:38@e1a79e7786`, `user/api/transport.go:44@e1a79e7786`
- `POST /addresses, POST /cards` (http) to [user](user.md), live. Saves an address or a card under the customer's id.
  - Proof: `front-end/api/user/index.js:48-55@52dee656f4`, `front-end/api/user/index.js:112-119@52dee656f4`, `user/api/transport.go:74@e1a79e7786`, `user/api/transport.go:80@e1a79e7786`
- `POST /customers, DELETE /customers/:id, DELETE /addresses/:id, DELETE /cards/:id` (http) to [user](user.md), off. Made for tests: the code says so. No page calls them. They are still mounted and ask for no login, so anyone who can reach the shop can call them.
  - Proof: `front-end/api/user/index.js:24-27@52dee656f4`, `front-end/api/user/index.js:129-143@52dee656f4`, `user/api/transport.go:68@e1a79e7786`, `user/api/transport.go:86@e1a79e7786`
- `GET /customers, GET /addresses, GET /cards, GET /cards/:id` (http) to [user](user.md), off. Without an id, the user service answers with every customer, address or card it has. No page calls them, but they are mounted and ask for no login.
  - Proof: `front-end/api/user/index.js:10-22@52dee656f4`, `user/api/transport.go:50@e1a79e7786`, `user/api/transport.go:56@e1a79e7786`, `user/api/transport.go:62@e1a79e7786`, `user/api/service.go:74-81@e1a79e7786`
- `POST /carts/:id/items, PATCH /carts/:id/items, DELETE /carts/:id/items/:itemId` (http) to [carts](carts.md), live. The id is the customer's, or the session's before login. The price comes from the catalogue, not from the browser.
  - Proof: `front-end/api/cart/index.js:83-90@52dee656f4`, `front-end/api/cart/index.js:131-138@52dee656f4`, `front-end/api/cart/index.js:51-55@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:45@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:76@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:63@f4e8005166`
  - Example, Request: `POST http://carts/carts/customer-example-1/items` {"itemId": "sock-example-1", "unitPrice": 17.49}
  - Example, Answer: `201 Created` {"id": "item-example-3", "itemId": "sock-example-1", "quantity": 1, "unitPrice": 17.49}
- `DELETE /carts/:id` (http) to [carts](carts.md), live. Throws the whole cart away after an order.
  - Proof: `front-end/api/cart/index.js:28-32@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/CartsController.java:29@f4e8005166`
- `GET /carts/:id/merge?sessionId=` (http) to [carts](carts.md), live. After a login, the socks picked before it move into the customer's own cart. A GET that changes data.
  - Proof: `front-end/api/user/index.js:282-286@52dee656f4`, `front-end/api/user/index.js:217-221@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/CartsController.java:35@f4e8005166`
- `POST /orders` (http) to [orders](orders.md), live. Doesn't hold the order itself, only four addresses: of the customer, the address, the card and the cart. The orders service fetches what is behind them.
  - Proof: `front-end/api/orders/index.js:120-128@52dee656f4`, `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:50@546a10c92d`
  - Example, Request: `POST http://orders/orders` {"customer": "http://user/customers/customer-example-1", "address": "http://user/addresses/address-example-1", "card": "http://user/cards/card-example-1", "items": "http://carts/carts/customer-example-1/items"}
  - Example, Answer when the payment is refused: `406 Not Acceptable` {"message": "Payment declined: amount exceeds 105.00"}
- `express-session, cookie md.sid` (redis) to [session-db](session-db.md), live. Keeps which customer belongs to a session, so that any front-end pod can answer. Only on Kubernetes. The Compose file doesn't set SESSION_REDIS, so there the sessions live in the front-end's memory. Read back on every request.
  - Proof: `front-end/server.js:22-25@52dee656f4`, `front-end/config.js:16@52dee656f4`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:279-280@9dff06fae4`
- `GET /catalogue, GET /catalogue/{id}, GET /catalogue/size, GET /tags` (http) to [catalogue](catalogue.md), live. For the pages, and again when a sock goes into the cart, to get its price.
  - Proof: `front-end/api/catalogue/index.js:17-23@52dee656f4`, `front-end/api/cart/index.js:77@52dee656f4`, `catalogue/transport.go:38@925e08ee17`, `catalogue/transport.go:58@925e08ee17`
  - Example, Request: `GET http://catalogue/catalogue/sock-example-1` 
  - Example, Answer: `200 OK` {"id": "sock-example-1", "name": "Example stripes", "description": "A made-up sock.", "imageUrl": ["/catalogue/images/example_1.jpg", "/catalogue/images/example_2.jpg"], "price": 17.49, "count": 120, "tag": ["blue", "formal"]}
- `GET /catalogue/images/*` (http) to [catalogue](catalogue.md), live. Pictures of the socks, from files inside the catalogue's image.
  - Proof: `front-end/api/catalogue/index.js:10-14@52dee656f4`, `catalogue/transport.go:78-81@925e08ee17`
- `GET /customers/:id, GET /customers/:id/addresses, GET /customers/:id/cards` (http) to [user](user.md), live. Back comes the customer, with links to the addresses and the cards. The checkout starts with these.
  - Proof: `front-end/api/orders/index.js:60@52dee656f4`, `front-end/api/orders/index.js:83@52dee656f4`, `front-end/api/user/index.js:68@52dee656f4`, `user/api/transport.go:50@e1a79e7786`, `user/users/links.go:40-44@e1a79e7786`
  - Example, Request: `GET http://user/customers/customer-example-1` 
  - Example, Answer: `200 OK` {"firstName": "Ada", "lastName": "Example", "username": "ada_example", "id": "customer-example-1", "_links": {"customer": {"href": "http://user/customers/customer-example-1"}, "addresses": {"href": "http://user/customers/customer-example-1/addresses"}, "cards": {"href": "http://user/customers/customer-example-1/cards"}, "self": {"href": "http://user/customers/customer-example-1"}}}
- `GET /carts/:id/items` (http) to [carts](carts.md), live. For the cart page and the counter. A look at a cart that isn't there makes a new, empty one.
  - Proof: `front-end/api/cart/index.js:16@52dee656f4`, `carts/src/main/java/works/weave/socks/cart/controllers/ItemsController.java:39-40@f4e8005166`, `carts/src/main/java/works/weave/socks/cart/cart/CartResource.java:28-35@f4e8005166`
- `GET /orders/search/customerId, GET /orders/:id` (http) to [orders](orders.md), live. The orders of one customer. The front-end asks for them sorted by date, but the query in orders takes no sorting.
  - Proof: `front-end/api/orders/index.js:22@52dee656f4`, `front-end/api/orders/index.js:44@52dee656f4`, `orders/src/main/java/works/weave/socks/orders/repositories/CustomerOrderRepository.java:11-14@546a10c92d`
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. On Docker Compose, Prometheus asks the edge-router for this, and that passes it on. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:308@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `front-end/api/metrics/index.js:47@52dee656f4`, `microservices-demo/deploy/docker-compose/prometheus.yml:19-23@9dff06fae4`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:21-23@9dff06fae4`
