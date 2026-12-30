# edge-gateway

Ends TLS, checks tokens and sends each request to the right backend.

- Where: Harbor platform / Edge
- Repo: edge-gateway
- Proof: edge-gateway/deploy/service.yaml:12@0123abc

## Gets

- `GET /shop/* , POST /shop/*` (http) from [android-app](android-app.md), live. 
  - Proof: `android-app/src/edge-gateway.txt:17@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. edge-gateway comes and takes it.
  - Proof: `config-service/src/edge-gateway.txt:17@0123abc`
- `/partners/courier/*` (http) from [courier-app](courier-app.md), live. 
  - Proof: `courier-app/src/edge-gateway.txt:17@0123abc`
- `GET /shop/* , POST /shop/*` (http) from [ios-app](ios-app.md), live. 
  - Proof: `ios-app/src/edge-gateway.txt:17@0123abc`
- `POST /kiosk/orders` (http) from [store-kiosk](store-kiosk.md), partial. Only in the pick-up points of two cities.
  - Proof: `kiosk/src/edge-gateway.txt:17@0123abc`
- `/partners/*` (http) from [seller-portal](seller-portal.md), live. 
  - Proof: `seller-portal/src/edge-gateway.txt:17@0123abc`
- `/partners/staff/*` (http) from [staff-console](staff-console.md), live. 
  - Proof: `staff-console/src/edge-gateway.txt:17@0123abc`
- `GET /shop/* , POST /shop/*` (http) from [web-shop](web-shop.md), live. 
  - Proof: `web-shop/src/edge-gateway.txt:17@0123abc`

## Sends

- `HTTP with the shopper's token` (http) to [bff-shop](bff-shop.md), live. 
  - Proof: `edge-gateway/src/bff-shop.txt:17@0123abc`
- `HTTP with the partner's token` (http) to [bff-partners](bff-partners.md), live. 
  - Proof: `edge-gateway/src/bff-partners.txt:34@0123abc`
- `Limits.Check` (grpc) to [rate-limiter](rate-limiter.md), live. 
  - Proof: `edge-gateway/src/rate-limiter.txt:51@0123abc`
- `Tokens.Verify` (grpc) to [auth-service](auth-service.md), live. 
  - Proof: `edge-gateway/src/auth-service.txt:68@0123abc`
- `Sessions.Score` (grpc) to [bot-shield](bot-shield.md), live. 
  - Proof: `edge-gateway/src/bot-shield.txt:85@0123abc`
- `POST /events` (http) to [event-collector](event-collector.md), live. 
  - Proof: `edge-gateway/src/event-collector.txt:102@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `edge-gateway/src/prometheus.txt:119@0123abc`
