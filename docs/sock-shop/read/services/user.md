# user

Accounts, addresses and payment cards. It answers with links, and the checkout is built on those links.

- Where: Sock Shop / Browse
- Repo: user
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:778@9dff06fae4, user/api/transport.go:50@e1a79e7786

## Gets

- `GET /login, POST /register` (http) from [front-end](front-end.md), live. Passes the name and password on. The user service answers with the customer's id.
  - Proof: `front-end/api/user/index.js:255-261@52dee656f4`, `front-end/api/user/index.js:181-192@52dee656f4`, `user/api/transport.go:38@e1a79e7786`, `user/api/transport.go:44@e1a79e7786`
- `POST /addresses, POST /cards` (http) from [front-end](front-end.md), live. Saves an address or a card under the customer's id.
  - Proof: `front-end/api/user/index.js:48-55@52dee656f4`, `front-end/api/user/index.js:112-119@52dee656f4`, `user/api/transport.go:74@e1a79e7786`, `user/api/transport.go:80@e1a79e7786`
- `POST /customers, DELETE /customers/:id, DELETE /addresses/:id, DELETE /cards/:id` (http) from [front-end](front-end.md), off. Made for tests: the code says so. No page calls them. They are still mounted and ask for no login, so anyone who can reach the shop can call them.
  - Proof: `front-end/api/user/index.js:24-27@52dee656f4`, `front-end/api/user/index.js:129-143@52dee656f4`, `user/api/transport.go:68@e1a79e7786`, `user/api/transport.go:86@e1a79e7786`
- `GET /customers, GET /addresses, GET /cards, GET /cards/:id` (http) from [front-end](front-end.md), off. Without an id, the user service answers with every customer, address or card it has. No page calls them, but they are mounted and ask for no login.
  - Proof: `front-end/api/user/index.js:10-22@52dee656f4`, `user/api/transport.go:50@e1a79e7786`, `user/api/transport.go:56@e1a79e7786`, `user/api/transport.go:62@e1a79e7786`, `user/api/service.go:74-81@e1a79e7786`
- `GET /customers/:id, GET /customers/:id/addresses, GET /customers/:id/cards` (http) from [front-end](front-end.md), live. Back comes the customer, with links to the addresses and the cards. The checkout starts with these.
  - Proof: `front-end/api/orders/index.js:60@52dee656f4`, `front-end/api/orders/index.js:83@52dee656f4`, `front-end/api/user/index.js:68@52dee656f4`, `user/api/transport.go:50@e1a79e7786`, `user/users/links.go:40-44@e1a79e7786`
  - Example, Request: `GET http://user/customers/customer-example-1` 
  - Example, Answer: `200 OK` {"firstName": "Ada", "lastName": "Example", "username": "ada_example", "id": "customer-example-1", "_links": {"customer": {"href": "http://user/customers/customer-example-1"}, "addresses": {"href": "http://user/customers/customer-example-1/addresses"}, "cards": {"href": "http://user/customers/customer-example-1/cards"}, "self": {"href": "http://user/customers/customer-example-1"}}}
- `GET /customers/:id, GET /addresses/:id, GET /cards/:id` (http) from [orders](orders.md), live. Orders opens the links it got from the front-end and reads what is behind them, three calls at the same time. The card comes back with its full number and security code.
  - Proof: `orders/src/main/java/works/weave/socks/orders/controllers/OrdersController.java:62-70@546a10c92d`, `orders/src/main/java/works/weave/socks/orders/services/AsyncGetService.java:59@546a10c92d`, `user/api/transport.go:62@e1a79e7786`, `user/api/transport.go:56@e1a79e7786`, `user/users/links.go:26@e1a79e7786`
  - Example, Request: `GET http://user/cards/card-example-1` 
  - Example, Answer: `200 OK` {"longNum": "0000000000001111", "expires": "01/99", "ccv": "000", "id": "card-example-1", "_links": {"card": {"href": "http://user/cards/card-example-1"}, "self": {"href": "http://user/cards/card-example-1"}}}

## Sends

- `upsert customers, addresses, cards` (mongodb) to [user-db](user-db.md), live. Writes a new account, address or card, and adds its id to the customer. Kubernetes sets a variable named mongo that the code never reads (it wants MONGO_HOST). It works because user-db is the default inside the image.
  - Proof: `user/db/mongodb/mongodb.go:121@e1a79e7786`, `user/db/mongodb/mongodb.go:328@e1a79e7786`, `user/db/mongodb/mongodb.go:384@e1a79e7786`, `user/docker/user/Dockerfile-release:23@e1a79e7786`
- `find customers, addresses, cards` (mongodb) to [user-db](user-db.md), live. Finds an account by name for a login, and by id for everything else.
  - Proof: `user/db/mongodb/mongodb.go:206@e1a79e7786`, `user/db/mongodb/mongodb.go:220@e1a79e7786`, `user/db/mongodb/mongodb.go:274@e1a79e7786`
- `GET /metrics` (http) to [prometheus](prometheus.md), partial. Number and duration of requests, as http_request_duration_seconds. prometheus comes and takes it.
  - Proof: `microservices-demo/deploy/kubernetes/complete-demo.yaml:820@9dff06fae4`, `microservices-demo/deploy/kubernetes/manifests-monitoring/04-prometheus-configmap.yaml:61-67@9dff06fae4`, `user/api/transport.go:98@e1a79e7786`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:81-83@9dff06fae4`
- `POST /api/v1/spans` (http) to [jaeger](jaeger.md), partial. Where the time of each request went. Only when user is installed from the tracing files instead of the normal ones, or with the Helm chart and zipkin.enabled, which is off by default.
  - Proof: `user/main.go:81@e1a79e7786`, `microservices-demo/deploy/kubernetes/manifests-jaeger/user-dep.yaml:34-35@9dff06fae4`
