# A shopper looks at past orders

Is a parcel really shipped when the page says so?

1. **The page says Shipped** (browser > front-end, `GET /orders, GET /orders/:id`) Next to every order, always. The word is part of the page, no service sends it.
2. **The front-end asks for the orders** (front-end > orders, `GET /orders/search/customerId, GET /orders/:id`) 
3. **All orders of this customer** (orders > orders-db, `findByCustomerId`) 
4. **One order is opened** (browser > front-end, `GET /catalogue, GET /catalogue/:id, GET /catalogue/size, GET /tags`) The page looks up every sock in it again, for its name and picture.
5. **The price of today comes back** (front-end > catalogue, `GET /catalogue, GET /catalogue/{id}, GET /catalogue/size, GET /tags`) And that is what the page shows, not the price that was paid.
