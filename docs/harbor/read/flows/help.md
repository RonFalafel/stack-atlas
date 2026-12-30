# The help bot answers

What does the bot read before it answers?

1. **chat-service gets chat messages** (bff-shop > chat-service, `/chat`) 
2. **help-bot gets question** (chat-service > help-bot, `HelpBot.Answer`) 
3. **search-index gets question** (help-bot > search-index, `POST /help/_search`) 
4. **order-history gets shopper id** (help-bot > order-history, `GET /orders`) 
5. **claude-api gets question and help pages** (help-bot > claude-api, `POST /v1/messages`)
