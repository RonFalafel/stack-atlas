# chat-service

Chat between shoppers and staff.

- Where: Harbor platform / Support
- Repo: chat-service
- Proof: chat-service/deploy/service.yaml:12@0123abc

## Gets

- `/chat` (websocket) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/chat-service.txt:187@0123abc`

## Sends

- `support.chats.v1` (kafka) to [ticket-bridge](ticket-bridge.md), live. 
  - Proof: `chat-service/src/ticket-bridge.txt:17@0123abc`
- `HelpBot.Answer` (grpc) to [help-bot](help-bot.md), live. 
  - Proof: `chat-service/src/help-bot.txt:34@0123abc`
  - Example, Request: `HelpBot.Answer` {"chat_id": "chat_77", "question": "Where is my parcel?", "language": "en"}
- `chat:{id}` (redis) to [cart-cache](cart-cache.md), live. 
  - Proof: `chat-service/src/cart-cache.txt:51@0123abc`
