# scheduler

Starts jobs at a set time.

- Where: Harbor platform / Shared
- Repo: scheduler
- Proof: scheduler/deploy/service.yaml:12@0123abc

## Gets

- `POST /jobs` (http) from [stock-sync](stock-sync.md), live. 
  - Proof: `stock-sync/src/scheduler.txt:34@0123abc`

## Sends

- `POST /run` (http) to [payouts](payouts.md), live. 
  - Proof: `scheduler/src/payouts.txt:17@0123abc`
- `POST /run` (http) to [subscriptions](subscriptions.md), live. 
  - Proof: `scheduler/src/subscriptions.txt:34@0123abc`
- `POST /run` (http) to [model-trainer](model-trainer.md), live. 
  - Proof: `scheduler/src/model-trainer.txt:51@0123abc`
- `POST /run` (http) to [stock-sync](stock-sync.md), live. 
  - Proof: `scheduler/src/stock-sync.txt:68@0123abc`
- `POST /run` (http) to [replenishment](replenishment.md), live. 
  - Proof: `scheduler/src/replenishment.txt:85@0123abc`
