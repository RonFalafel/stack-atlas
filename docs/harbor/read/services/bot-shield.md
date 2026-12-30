# bot-shield

Scores each session for automated traffic.

- Where: Harbor platform / Edge
- Repo: bot-shield
- Proof: bot-shield/deploy/service.yaml:12@0123abc

## Gets

- `Sessions.Score` (grpc) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/bot-shield.txt:85@0123abc`

## Sends

- `GET /models/bots` (http) to [model-registry](model-registry.md), unknown. 
  - Proof: `bot-shield/src/model-registry.txt:17@0123abc`
- `shield:{session}` (redis) to [cart-cache](cart-cache.md), live. 
  - Proof: `bot-shield/src/cart-cache.txt:34@0123abc`
