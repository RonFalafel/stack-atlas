# taxonomy

The tree of categories and attributes.

- Where: Harbor platform / Catalog
- Repo: taxonomy
- Proof: taxonomy/deploy/service.yaml:12@0123abc

## Gets

- `Categories.Path` (grpc) from [catalog-api](catalog-api.md), live. 
  - Proof: `catalog/src/taxonomy.txt:85@0123abc`

## Sends

- `collection categories` (mongodb) to [catalog-db](catalog-db.md), live. 
  - Proof: `taxonomy/src/catalog-db.txt:17@0123abc`
