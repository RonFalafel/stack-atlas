# sms-worker

Sends text messages.

- Where: Harbor platform / Messages
- Repo: message-workers
- Proof: message-workers/deploy/service.yaml:12@0123abc

## Gets

- `messages.sms` (rabbitmq) from [notifier](notifier.md), live. 
  - Proof: `notifier/src/sms-worker.txt:51@0123abc`

## Sends

- `POST /Messages` (http) to [twilio](twilio.md), live. 
  - Proof: `message-workers/src/twilio.txt:34@0123abc`
