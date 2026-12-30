# shipment-service

A parcel from the warehouse to the door.

- Where: Harbor platform / Delivery
- Repo: shipments
- Proof: shipments/deploy/service.yaml:12@0123abc

## Gets

- `Settings.Watch` (grpc) from [config-service](config-service.md), live. shipment-service comes and takes it.
  - Proof: `config-service/src/shipment-service.txt:221@0123abc`
- `fulfil.packed.v1` (kafka) from [pick-pack](pick-pack.md), live. 
  - Proof: `pick-pack/src/shipment-service.txt:17@0123abc`

## Sends

- `table shipments` (sql) to [orders-db](orders-db.md), live. 
  - Proof: `shipments/src/orders-db.txt:17@0123abc`
- `delivery.shipments.v1` (kafka) to [courier-dispatch](courier-dispatch.md), live. 
  - Proof: `shipments/src/courier-dispatch.txt:34@0123abc`
- `carrier APIs` (http) to [carriers](carriers.md), live. 
  - Proof: `shipments/src/carriers.txt:51@0123abc`
- `delivery.shipments.v1` (kafka) to [tracking-api](tracking-api.md), live. 
  - Proof: `shipments/src/tracking-api.txt:68@0123abc`
- `delivery.shipments.v1` (kafka) to [order-service](order-service.md), live. 
  - Proof: `shipments/src/order-service.txt:85@0123abc`
