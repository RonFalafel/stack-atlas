# email-worker

Sends email.

- Where: Harbor platform / Messages
- Repo: message-workers
- Proof: message-workers/deploy/service.yaml:12@0123abc

## Gets

- `messages.email` (rabbitmq) from [notifier](notifier.md), live. 
  - Proof: `notifier/src/email-worker.txt:34@0123abc`

## Sends

- `POST /v3/mail/send` (http) to [sendgrid](sendgrid.md), live. 
  - Proof: `message-workers/src/sendgrid.txt:17@0123abc`
