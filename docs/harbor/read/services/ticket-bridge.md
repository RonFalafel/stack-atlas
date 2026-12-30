# ticket-bridge

Keeps tickets and orders together.

- Where: Harbor platform / Support
- Repo: ticket-bridge
- Proof: ticket-bridge/deploy/service.yaml:12@0123abc

## Gets

- `support.chats.v1` (kafka) from [chat-service](chat-service.md), live. 
  - Proof: `chat-service/src/ticket-bridge.txt:17@0123abc`
- `orders.events.v3` (kafka) from [order-service](order-service.md), live. 
  - Proof: `orders/src/ticket-bridge.txt:119@0123abc`
- `ticket.updated` (webhook) from [zendesk](zendesk.md), live. 
  - Proof: `ticket-bridge/src/ticket-bridge.txt:34@0123abc`

## Sends

- `POST /api/v2/tickets` (http) to [zendesk](zendesk.md), live. 
  - Proof: `ticket-bridge/src/zendesk.txt:17@0123abc`
