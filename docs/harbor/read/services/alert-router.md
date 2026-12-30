# alert-router

Sends an alert to who is on call.

- Where: Watching it run
- Repo: alert-router
- Proof: alert-router/deploy/service.yaml:12@0123abc

## Gets

- `POST /alerts` (http) from [prometheus](prometheus.md), live. 
  - Proof: `monitoring/src/alert-router.txt:34@0123abc`
- `issue.alert` (webhook) from [sentry](sentry.md), live. 
  - Proof: `monitoring/src/alert-router.txt:51@0123abc`

## Sends

- `POST /Calls` (http) to [twilio](twilio.md), live. 
  - Proof: `alert-router/src/twilio.txt:17@0123abc`
