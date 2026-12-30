# courier-dispatch

Gives stops to couriers, live.

- Where: Harbor platform / Delivery
- Repo: courier-dispatch
- Proof: courier-dispatch/deploy/service.yaml:12@0123abc

## Gets

- `POST /scans` (http) from [bff-partners](bff-partners.md), live. 
  - Proof: `bff-partners/src/courier-dispatch.txt:85@0123abc`
- `Settings.Watch` (grpc) from [config-service](config-service.md), live. courier-dispatch comes and takes it.
  - Proof: `config-service/src/courier-dispatch.txt:289@0123abc`
- `delivery.shipments.v1` (kafka) from [shipment-service](shipment-service.md), live. 
  - Proof: `shipments/src/courier-dispatch.txt:34@0123abc`

## Sends

- `Routes.Plan` (grpc) to [route-planner](route-planner.md), live. 
  - Proof: `courier-dispatch/src/route-planner.txt:17@0123abc`
- `delivery.positions.v1` (kafka) to [tracking-api](tracking-api.md), live. 
  - Proof: `courier-dispatch/src/tracking-api.txt:34@0123abc`
- `delivery.stops.v1` (kafka) to [push-worker](push-worker.md), live. 
  - Proof: `courier-dispatch/src/push-worker.txt:51@0123abc`
- `GET /metrics` (http) to [prometheus](prometheus.md), live. prometheus comes and takes it.
  - Proof: `courier-dispatch/src/prometheus.txt:68@0123abc`
