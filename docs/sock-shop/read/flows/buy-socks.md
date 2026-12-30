# Someone buys socks

What happens between the Place order button and the parcel?

1. **The shopper presses Place order** (browser > front-end, `POST /orders`) The request is empty. The front-end knows from the session who it is.
2. **The front-end collects links** (front-end > user, `GET /customers/:id, GET /customers/:id/addresses, GET /customers/:id/cards`) It asks for the customer, and follows the links to the first saved address and the first saved card.
3. **Four links go to orders** (front-end > orders, `POST /orders`) Customer, address, card and cart. Only the addresses of these things, not what is in them.
4. **Orders looks up who, where and which card** (orders > user, `GET /customers/:id, GET /addresses/:id, GET /cards/:id`) It opens the links itself, all at the same time.
5. **Orders looks up the cart** (orders > carts, `GET /carts/:id/items`) It adds up the prices and puts 4.99 on top for shipping.
6. **May we take the money?** (orders > payment, `POST /paymentAuth`) Up to 105 the answer is yes. Above it the order stops here, and the shopper reads why.
7. **A parcel is ordered** (orders > shipping, `POST /shipping`) Only a random id and the customer's id. Not the address.
8. **The parcel waits in the queue** (shipping > rabbitmq, `shipping-task`) Shipping says yes even when the queue is down.
9. **The order is saved** (orders > orders-db, `save CustomerOrder`) Only now, after the payment and the parcel. The answer goes back to the shopper.
10. **The page empties the cart** (browser > front-end, `DELETE /cart`) The browser does this, not the server.
11. **The cart is gone** (front-end > carts, `DELETE /carts/:id`) 
12. **The parcel reaches the end of the line** (rabbitmq > queue-master, `shipping-task`) At its own pace, queue-master takes the message and prints it. No one delivers anything: the code that started a worker is commented out.
