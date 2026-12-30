# store-kiosk

Orders at a pick-up point.

- Where: Clients / Shoppers
- Repo: kiosk
- Proof: kiosk/deploy/service.yaml:12@0123abc

## Sends

- `POST /kiosk/orders` (http) to [edge-gateway](edge-gateway.md), partial. Only in the pick-up points of two cities.
  - Proof: `kiosk/src/edge-gateway.txt:17@0123abc`
