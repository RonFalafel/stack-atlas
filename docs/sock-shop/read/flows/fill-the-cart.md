# Socks go into the cart

Where do the socks and their price come from?

1. **The shopper opens the catalogue** (browser > front-end, `GET /catalogue, GET /catalogue/:id, GET /catalogue/size, GET /tags`) 
2. **The front-end asks for a page of socks** (front-end > catalogue, `GET /catalogue, GET /catalogue/{id}, GET /catalogue/size, GET /tags`) 
3. **The socks come from MySQL** (catalogue > catalogue-db, `SELECT sock, sock_tag, tag`) 
4. **Add to cart** (browser > front-end, `POST /cart, POST /cart/update, DELETE /cart/:id`) Only the id of the sock is sent, no price.
5. **The price is looked up again** (front-end > catalogue, `GET /catalogue, GET /catalogue/{id}, GET /catalogue/size, GET /tags`) So nobody can send a price of their own from the browser.
6. **The sock and its price go to carts** (front-end > carts, `POST /carts/:id/items, PATCH /carts/:id/items, DELETE /carts/:id/items/:itemId`) The same sock twice makes one line with the number 2.
7. **The cart is saved** (carts > carts-db, `save and delete Cart, Item`)
