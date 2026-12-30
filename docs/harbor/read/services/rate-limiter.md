# rate-limiter

Counts requests per caller.

- Where: Harbor platform / Edge
- Repo: edge-gateway
- Proof: edge-gateway/deploy/service.yaml:12@0123abc

## Gets

- `Limits.Check` (grpc) from [edge-gateway](edge-gateway.md), live. 
  - Proof: `edge-gateway/src/rate-limiter.txt:51@0123abc`
