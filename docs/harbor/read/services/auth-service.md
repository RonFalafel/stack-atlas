# auth-service

Signs people in and gives out tokens.

- Where: Harbor platform / Identity
- Repo: identity
- Proof: identity/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. auth-service comes and takes it.
  - Proof: `config-service/src/auth-service.txt:68@0123abc`
- `Tokens.Verify` (grpc) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/auth-service.txt:68@0123abc`

## Sends

- `table credentials` (sql) to [accounts-db](accounts-db.md), live. 
  - Proof: `identity/src/accounts-db.txt:17@0123abc`
- `session:{id}` (redis) to [cart-cache](cart-cache.md), live. 
  - Proof: `identity/src/cart-cache.txt:34@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `identity/src/prometheus.txt:85@0123abc`
