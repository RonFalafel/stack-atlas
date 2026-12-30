# config-service

Settings of every service, live.

- Where: Harbor platform / Shared
- Repo: config-service
- Proof: config-service/deploy/service.yaml:12@0123abc

## Sends

- `Settings.Watch` (grpc) to [edge-gateway](edge-gateway.md), live. edge-gateway comes and takes it.
  - Proof: `config-service/src/edge-gateway.txt:17@0123abc`
- `Settings.Watch` (grpc) to [bff-shop](bff-shop.md), live. bff-shop comes and takes it.
  - Proof: `config-service/src/bff-shop.txt:34@0123abc`
- `Settings.Watch` (grpc) to [bff-partners](bff-partners.md), live. bff-partners comes and takes it.
  - Proof: `config-service/src/bff-partners.txt:51@0123abc`
- `Settings.Watch` (grpc) to [auth-service](auth-service.md), live. auth-service comes and takes it.
  - Proof: `config-service/src/auth-service.txt:68@0123abc`
- `Settings.Watch` (grpc) to [catalog-api](catalog-api.md), live. catalog-api comes and takes it.
  - Proof: `config-service/src/catalog-api.txt:85@0123abc`
- `Settings.Watch` (grpc) to [price-engine](price-engine.md), live. price-engine comes and takes it.
  - Proof: `config-service/src/price-engine.txt:102@0123abc`
- `Settings.Watch` (grpc) to [search-api](search-api.md), live. search-api comes and takes it.
  - Proof: `config-service/src/search-api.txt:119@0123abc`
- `Settings.Watch` (grpc) to [checkout-service](checkout-service.md), live. checkout-service comes and takes it.
  - Proof: `config-service/src/checkout-service.txt:136@0123abc`
- `Settings.Watch` (grpc) to [payment-gateway](payment-gateway.md), live. payment-gateway comes and takes it.
  - Proof: `config-service/src/payment-gateway.txt:153@0123abc`
- `Settings.Watch` (grpc) to [payment-router](payment-router.md), live. payment-router comes and takes it.
  - Proof: `config-service/src/payment-router.txt:170@0123abc`
- `Settings.Watch` (grpc) to [order-service](order-service.md), live. order-service comes and takes it.
  - Proof: `config-service/src/order-service.txt:187@0123abc`
- `Settings.Watch` (grpc) to [stock-service](stock-service.md), live. stock-service comes and takes it.
  - Proof: `config-service/src/stock-service.txt:204@0123abc`
- `Settings.Watch` (grpc) to [shipment-service](shipment-service.md), live. shipment-service comes and takes it.
  - Proof: `config-service/src/shipment-service.txt:221@0123abc`
- `Settings.Watch` (grpc) to [notifier](notifier.md), live. notifier comes and takes it.
  - Proof: `config-service/src/notifier.txt:238@0123abc`
- `Settings.Watch` (grpc) to [help-bot](help-bot.md), live. help-bot comes and takes it.
  - Proof: `config-service/src/help-bot.txt:255@0123abc`
- `Settings.Watch` (grpc) to [experiments](experiments.md), live. experiments comes and takes it.
  - Proof: `config-service/src/experiments.txt:272@0123abc`
- `Settings.Watch` (grpc) to [courier-dispatch](courier-dispatch.md), live. courier-dispatch comes and takes it.
  - Proof: `config-service/src/courier-dispatch.txt:289@0123abc`
- `Settings.Watch` (grpc) to [fraud-scorer](fraud-scorer.md), live. fraud-scorer comes and takes it.
  - Proof: `config-service/src/fraud-scorer.txt:306@0123abc`
