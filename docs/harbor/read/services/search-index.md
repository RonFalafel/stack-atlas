# search-index

Products, ready to search.

- Where: Data stores
- Repo: search
- Proof: search/deploy/service.yaml:12@0123abc

## Gets

- `POST /_bulk` (http) from [catalog-indexer](catalog-indexer.md), live. 
  - Proof: `catalog/src/search-index.txt:102@0123abc`
- `POST /help/_search` (http) from [help-bot](help-bot.md), live. 
  - Proof: `help-bot/src/search-index.txt:51@0123abc`
- `POST /products/_search` (http) from [search-api](search-api.md), live. 
  - Proof: `search/src/search-index.txt:17@0123abc`
