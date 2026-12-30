# gift-cards

Balances and codes.

- Where: Harbor platform / Cart and checkout
- Repo: gift-cards
- Proof: gift-cards/deploy/service.yaml:12@0123abc

## Gets

- `POST /gift-cards/{code}/use` (http) from [checkout-service](checkout-service.md), live. 
  - Proof: `checkout/src/gift-cards.txt:102@0123abc`

## Sends

- `giftcards.used.v1` (kafka) to [ledger](ledger.md), live. 
  - Proof: `gift-cards/src/ledger.txt:17@0123abc`
