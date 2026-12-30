# ios-app

The shop on an iPhone.

- Where: Clients / Shoppers
- Repo: ios-app
- Proof: ios-app/deploy/service.yaml:12@0123abc

## Gets

- `APNs` (push) from [push-worker](push-worker.md), live. 
  - Proof: `message-workers/src/ios-app.txt:51@0123abc`

## Sends

- `GET /shop/* , POST /shop/*` (http) to [edge-gateway](edge-gateway.md), live. 
  - Proof: `ios-app/src/edge-gateway.txt:17@0123abc`
- `POST /envelope` (http) to [sentry](sentry.md), live. 
  - Proof: `ios-app/src/sentry.txt:34@0123abc`
