# Zendesk

Where support staff answer.

- Where: Other companies

## Gets

- `POST /api/v2/tickets` (http) from [ticket-bridge](ticket-bridge.md), live. 
  - Proof: `ticket-bridge/src/zendesk.txt:17@0123abc`

## Sends

- `ticket.updated` (webhook) to [ticket-bridge](ticket-bridge.md), live. 
  - Proof: `ticket-bridge/src/ticket-bridge.txt:34@0123abc`
