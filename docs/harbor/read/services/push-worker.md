# push-worker

Sends push messages.

- Where: Harbor platform / Messages
- Repo: message-workers
- Proof: message-workers/deploy/service.yaml:12@0123abc

## Gets

- `delivery.stops.v1` (kafka) from [courier-dispatch](courier-dispatch.md), live. 
  - Proof: `courier-dispatch/src/push-worker.txt:51@0123abc`
- `messages.push` (rabbitmq) from [notifier](notifier.md), live. 
  - Proof: `notifier/src/push-worker.txt:68@0123abc`

## Sends

- `APNs` (push) to [ios-app](ios-app.md), live. 
  - Proof: `message-workers/src/ios-app.txt:51@0123abc`
- `FCM` (push) to [android-app](android-app.md), live. 
  - Proof: `message-workers/src/android-app.txt:68@0123abc`
