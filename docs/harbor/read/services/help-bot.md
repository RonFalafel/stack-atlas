# help-bot

A language model with the help pages and the order at hand.

- Where: Harbor platform / Support
- Repo: help-bot
- Proof: help-bot/deploy/service.yaml:12@0123abc

## Gets

- `HelpBot.Answer` (grpc) from [chat-service](chat-service.md), live. 
  - Proof: `chat-service/src/help-bot.txt:34@0123abc`
  - Example, Request: `HelpBot.Answer` {"chat_id": "chat_77", "question": "Where is my parcel?", "language": "en"}
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. help-bot comes and takes it.
  - Proof: `config-service/src/help-bot.txt:255@0123abc`

## Sends

- `POST /v1/messages` (http) to [claude-api](claude-api.md), live. 
  - Proof: `help-bot/src/claude-api.txt:17@0123abc`
- `GET /orders` (http) to [order-history](order-history.md), live. 
  - Proof: `help-bot/src/order-history.txt:34@0123abc`
- `POST /help/_search` (http) to [search-index](search-index.md), live. 
  - Proof: `help-bot/src/search-index.txt:51@0123abc`
- `POST /refunds` (http) to [refunds](refunds.md), planned. A bot may refund small amounts by itself. Not decided yet.
  - Proof: `help-bot/src/refunds.txt:68@0123abc`
