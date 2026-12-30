# tracking-api

The position and state of a parcel.

- Where: Harbor platform / Delivery
- Repo: tracking
- Proof: tracking/deploy/service.yaml:12@0123abc

## Gets

- `GET /parcels/{id}` (http) from [bff-shop](bff-shop.md), live. 
  - Proof: `bff-shop/src/tracking-api.txt:136@0123abc`
- `delivery.positions.v1` (kafka) from [courier-dispatch](courier-dispatch.md), live. 
  - Proof: `courier-dispatch/src/tracking-api.txt:34@0123abc`
- `delivery.shipments.v1` (kafka) from [shipment-service](shipment-service.md), live. 
  - Proof: `shipments/src/tracking-api.txt:68@0123abc`
- `POST /carrier-updates` (webhook) from [carriers](carriers.md), live. 
  - Proof: `tracking/src/tracking-api.txt:17@0123abc`

## Sends

- `Eta.Predict` (grpc) to [eta-predictor](eta-predictor.md), live. 
  - Proof: `tracking/src/eta-predictor.txt:34@0123abc`
- `delivery.status.v1` (kafka) to [notifier](notifier.md), live. 
  - Proof: `tracking/src/notifier.txt:51@0123abc`
