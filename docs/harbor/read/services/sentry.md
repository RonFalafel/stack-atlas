# sentry

Errors of websites and apps.

- Where: Watching it run
- Repo: monitoring
- Proof: monitoring/deploy/service.yaml:12@0123abc

## Gets

- `POST /envelope` (http) from [android-app](android-app.md), live. 
  - Proof: `android-app/src/sentry.txt:34@0123abc`
- `POST /envelope` (http) from [ios-app](ios-app.md), live. 
  - Proof: `ios-app/src/sentry.txt:34@0123abc`
- `POST /envelope` (http) from [web-shop](web-shop.md), live. 
  - Proof: `web-shop/src/sentry.txt:34@0123abc`

## Sends

- `issue.alert` (webhook) to [alert-router](alert-router.md), live. 
  - Proof: `monitoring/src/alert-router.txt:51@0123abc`
