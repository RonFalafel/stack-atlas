# route-planner

Plans each courier's day.

- Where: Harbor platform / Delivery
- Repo: route-planner
- Proof: route-planner/deploy/service.yaml:12@0123abc

## Gets

- `Routes.Plan` (grpc) from [courier-dispatch](courier-dispatch.md), live. 
  - Proof: `courier-dispatch/src/route-planner.txt:17@0123abc`

## Sends

- `POST /directions` (http) to [google-maps](google-maps.md), live. 
  - Proof: `route-planner/src/google-maps.txt:17@0123abc`
