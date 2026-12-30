# web-shop

The public shop.

- Where: Clients / Shoppers
- Repo: web-shop
- Proof: web-shop/deploy/service.yaml:12@0123abc

## Sends

- `GET /shop/* , POST /shop/*` (http) to [edge-gateway](edge-gateway.md), live. 
  - Proof: `web-shop/src/edge-gateway.txt:17@0123abc`
- `POST /envelope` (http) to [sentry](sentry.md), live. 
  - Proof: `web-shop/src/sentry.txt:34@0123abc`
