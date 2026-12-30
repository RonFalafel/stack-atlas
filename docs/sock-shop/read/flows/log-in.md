# A shopper logs in

What happens to the cart they had before the login?

1. **Name and password** (browser > front-end, `GET /login`) 
2. **Passed on as they are** (front-end > user, `GET /login, POST /register`) 
3. **Is the password right?** (user > user-db, `find customers, addresses, cards`) The user service looks the account up by name and compares a salted SHA-1 of the password with the saved one.
4. **The two carts become one** (front-end > carts, `GET /carts/:id/merge?sessionId=`) What was picked before the login moves into the customer's cart. If this fails, the login still works.
5. **The cart of the session is deleted** (carts > carts-db, `save and delete Cart, Item`) 
6. **The session remembers the customer** (front-end > session-db, `express-session, cookie md.sid`) From now on every request of this browser belongs to them.
