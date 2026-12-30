# Usage limits per API key

What if one app sends so many requests that the others get slow?

1. **The app sends a query** (app > api-gw, `GET /rest/v1/{table}, POST /rest/v1/{table}, POST /rest/v1/rpc/{function}`) As today.
2. **The gateway asks if there is room** (api-gw > rate-limiter, `ShouldRateLimit`) 
3. **The counter goes up by one** (rate-limiter > rate-counters, `INCR {key}:{minute}`) Under the limit: go on. Over it: the gateway answers 429, and nothing behind it notices.
4. **The query goes on as today** (api-gw > rest, `GET /{table}, POST /{table}, POST /rpc/{function}`) 

- New: rate-limiter. Answers one question for the gateway: may this key send one more request now? Envoy has a ready filter for this question, so the gateway needs settings, not code.
- New: rate-counters. Holds the counters. If it is down, requests pass, so that a counter never stops the product.
- api-gw: Asks the rate limiter after the key check, and answers 429 when the limit is reached.
