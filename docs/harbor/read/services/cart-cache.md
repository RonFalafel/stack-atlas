# cart-cache

Carts and sessions.

- Where: Data stores
- Repo: cart
- Proof: cart/deploy/service.yaml:12@0123abc

## Gets

- `shield:{session}` (redis) from [bot-shield](bot-shield.md), live. 
  - Proof: `bot-shield/src/cart-cache.txt:34@0123abc`
- `cart:{id}` (redis) from [cart-service](cart-service.md), live. 
  - Proof: `cart/src/cart-cache.txt:17@0123abc`
- `chat:{id}` (redis) from [chat-service](chat-service.md), live. 
  - Proof: `chat-service/src/cart-cache.txt:51@0123abc`
- `session:{id}` (redis) from [auth-service](auth-service.md), live. 
  - Proof: `identity/src/cart-cache.txt:34@0123abc`
