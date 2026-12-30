# Twilio

Sends text messages.

- Where: Other companies

## Gets

- `POST /Calls` (http) from [alert-router](alert-router.md), live. 
  - Proof: `alert-router/src/twilio.txt:17@0123abc`
- `POST /Messages` (http) from [sms-worker](sms-worker.md), live. 
  - Proof: `message-workers/src/twilio.txt:34@0123abc`
