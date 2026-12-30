# Other carriers

Parcel companies for far addresses.

- Where: Other companies

## Gets

- `carrier APIs` (http) from [shipment-service](shipment-service.md), live. 
  - Proof: `shipments/src/carriers.txt:51@0123abc`

## Sends

- `POST /carrier-updates` (webhook) to [tracking-api](tracking-api.md), live. 
  - Proof: `tracking/src/tracking-api.txt:17@0123abc`
