# courier-app

Routes, scans and proof of delivery.

- Where: Clients / Partners and staff
- Repo: courier-app
- Proof: courier-app/deploy/service.yaml:12@0123abc

## Sends

- `/partners/courier/*` (http) to [edge-gateway](edge-gateway.md), live. 
  - Proof: `courier-app/src/edge-gateway.txt:17@0123abc`
