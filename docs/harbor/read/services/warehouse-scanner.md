# warehouse-scanner

Scans shelves and parcels in a warehouse.

- Where: Clients / Partners and staff
- Repo: scanner-firmware
- Proof: scanner-firmware/deploy/service.yaml:12@0123abc

## Sends

- `warehouse/{id}/scans` (mqtt) to [pick-pack](pick-pack.md), live. 
  - Proof: `scanner-firmware/src/pick-pack.txt:17@0123abc`
