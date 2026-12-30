# pick-pack

The work list of a warehouse.

- Where: Harbor platform / Warehouses
- Repo: pick-pack
- Proof: pick-pack/deploy/service.yaml:12@0123abc

## Gets

- `warehouse/{id}/scans` (mqtt) from [warehouse-scanner](warehouse-scanner.md), live. 
  - Proof: `scanner-firmware/src/pick-pack.txt:17@0123abc`
- `fulfil.jobs.v1` (kafka) from [warehouse-router](warehouse-router.md), live. 
  - Proof: `warehouse-router/src/pick-pack.txt:34@0123abc`
  - Example, Message: `topic fulfil.jobs.v1` {"order_id": "ord_1042", "warehouse": "north-1", "lines": [{"sku": "mug-blue", "shelf": "B-14", "count": 2}]}

## Sends

- `fulfil.packed.v1` (kafka) to [shipment-service](shipment-service.md), live. 
  - Proof: `pick-pack/src/shipment-service.txt:17@0123abc`
- `fulfil.picked.v1` (kafka) to [stock-service](stock-service.md), live. 
  - Proof: `pick-pack/src/stock-service.txt:34@0123abc`
- `POST /labels` (http) to [label-printer](label-printer.md), live. 
  - Proof: `pick-pack/src/label-printer.txt:51@0123abc`
