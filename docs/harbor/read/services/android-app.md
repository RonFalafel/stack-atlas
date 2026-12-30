# android-app

The shop on Android.

- Where: Clients / Shoppers
- Repo: android-app
- Proof: android-app/deploy/service.yaml:12@0123abc

## Gets

- `FCM` (push) from [push-worker](push-worker.md), live. 
  - Proof: `message-workers/src/android-app.txt:68@0123abc`

## Sends

- `GET /shop/* , POST /shop/*` (http) to [edge-gateway](edge-gateway.md), live. 
  - Proof: `android-app/src/edge-gateway.txt:17@0123abc`
- `POST /envelope` (http) to [sentry](sentry.md), live. 
  - Proof: `android-app/src/sentry.txt:34@0123abc`
