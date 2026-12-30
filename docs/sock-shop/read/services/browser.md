# Shopper's browser

The shop's web pages, running in the browser. They only ever talk to the front-end, never to a service behind it.

- Where: Shoppers
- Repo: front-end
- Proof: front-end/public/js/client.js:94@52dee656f4, front-end/public/basket.html:364@52dee656f4

## Sends

- `port 80, every path` (http) to [edge-router](edge-router.md), partial. On Docker Compose the browser comes in here. The answers go back the same way. Docker Compose only. On Kubernetes the browser reaches the front-end directly.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.yml:14@9dff06fae4`, `edge-router/traefik.toml:7-8@d3d65f4ff4`
- `POST /cart, POST /cart/update, DELETE /cart/:id` (http) to [front-end](front-end.md), live. Puts a sock in the cart, changes how many, or takes it out.
  - Proof: `front-end/public/js/client.js:136-138@52dee656f4`, `front-end/public/js/client.js:155@52dee656f4`, `front-end/public/basket.html:325-326@52dee656f4`, `front-end/api/cart/index.js:65@52dee656f4`, `front-end/api/cart/index.js:110@52dee656f4`, `front-end/api/cart/index.js:42@52dee656f4`
  - Example, Request: `POST /cart` {"id": "sock-example-1"}
  - Example, Answer: `201 Created` 
- `POST /orders` (http) to [front-end](front-end.md), live. The Place order button. The request is empty: who buys comes from the session. Needs the cookie logged_in. Without it the front-end answers with an error.
  - Proof: `front-end/public/js/client.js:94-96@52dee656f4`, `front-end/api/orders/index.js:48@52dee656f4`
  - Example, Request: `POST /orders
Cookie: logged_in=session-example` 
  - Example, Answer: `201 Created` {"id": "order-example-7", "customerId": "customer-example-1", "total": 39.97}
- `DELETE /cart` (http) to [front-end](front-end.md), live. Sent by the page after a good order. Nobody on the server side empties the cart. If the shopper closes the page right after the order, the socks stay in the cart.
  - Proof: `front-end/public/js/client.js:118-120@52dee656f4`, `front-end/public/js/client.js:102@52dee656f4`, `front-end/api/cart/index.js:25@52dee656f4`
- `GET /login` (http) to [front-end](front-end.md), live. Logs in with a name and password in the Authorization header. The answer sets the cookie logged_in.
  - Proof: `front-end/public/js/client.js:5-6@52dee656f4`, `front-end/public/js/client.js:23@52dee656f4`, `front-end/api/user/index.js:250@52dee656f4`
- `POST /register` (http) to [front-end](front-end.md), live. Makes an account and logs the shopper in.
  - Proof: `front-end/public/js/client.js:44-47@52dee656f4`, `front-end/api/user/index.js:180@52dee656f4`
- `POST /addresses, POST /cards` (http) to [front-end](front-end.md), live. Saves the address and the card that a checkout needs.
  - Proof: `front-end/public/js/client.js:198-201@52dee656f4`, `front-end/public/js/client.js:222-225@52dee656f4`, `front-end/api/user/index.js:45@52dee656f4`, `front-end/api/user/index.js:109@52dee656f4`
- `GET /*.html, /js/*, /css/*` (http) to [front-end](front-end.md), live. The pages of the shop come back as plain files.
  - Proof: `front-end/public/navbar.html:23@52dee656f4`, `front-end/server.js:21@52dee656f4`
- `GET /catalogue, GET /catalogue/:id, GET /catalogue/size, GET /tags` (http) to [front-end](front-end.md), live. Back come the socks with name, price and pictures, and the tags to filter by. The cart and the order page ask too, once for every sock on them. An old order is shown with the prices of today: the page multiplies the quantity by the price it gets here, not by the price that was paid.
  - Proof: `front-end/public/category.html:234@52dee656f4`, `front-end/public/customer-order.html:217@52dee656f4`, `front-end/api/catalogue/index.js:17-22@52dee656f4`
- `GET /cart` (http) to [front-end](front-end.md), live. For the cart page and the counter at the top of every page.
  - Proof: `front-end/public/basket.html:364@52dee656f4`, `front-end/public/navbar.html:213@52dee656f4`, `front-end/api/cart/index.js:12@52dee656f4`
- `GET /customers/:id, GET /card, GET /address` (http) to [front-end](front-end.md), live. Back come the name for the greeting, the saved address, and only the last four digits of the card. GET /customers/:id ignores the id in the address and uses the one in the session.
  - Proof: `front-end/public/js/client.js:172@52dee656f4`, `front-end/public/basket.html:427-437@52dee656f4`, `front-end/api/user/index.js:7@52dee656f4`, `front-end/api/user/index.js:65@52dee656f4`, `front-end/api/user/index.js:78@52dee656f4`, `front-end/api/user/index.js:88@52dee656f4`
- `GET /orders, GET /orders/:id` (http) to [front-end](front-end.md), live. The list of past orders, and the page of one order. The pages write "Shipped" next to every order. No service sends that state. GET /orders/:id asks for no login, so whoever has the id of an order can read it.
  - Proof: `front-end/public/customer-orders.html:166@52dee656f4`, `front-end/public/customer-order.html:205@52dee656f4`, `front-end/api/orders/index.js:11-16@52dee656f4`, `front-end/api/orders/index.js:43-45@52dee656f4`
