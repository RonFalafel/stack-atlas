# Harbor (made up): index

Built by atlas.py from the facts. Don't edit it. Open only the services on your path.

## Clients

- [android-app](services/android-app.md): Android app
- [courier-app](services/courier-app.md): couriers' app
- [ios-app](services/ios-app.md): iPhone app
- [store-kiosk](services/store-kiosk.md): kiosk in a store
- [warehouse-scanner](services/warehouse-scanner.md): handheld scanner
- [seller-portal](services/seller-portal.md): sellers' website
- [staff-console](services/staff-console.md): staff website
- [web-shop](services/web-shop.md): the shop in a browser

## Harbor platform

- [access-service](services/access-service.md): roles
- [audit-log](services/audit-log.md): who did what
- [bff-partners](services/bff-partners.md): backend for partners
- [bff-shop](services/bff-shop.md): backend for the shop
- [bot-shield](services/bot-shield.md): keeps bots out
- [cart-service](services/cart-service.md): carts
- [catalog-api](services/catalog-api.md): products
- [catalog-indexer](services/catalog-indexer.md): feeds the search index
- [chat-service](services/chat-service.md): live chat
- [checkout-service](services/checkout-service.md): runs a checkout
- [commission-engine](services/commission-engine.md): fees
- [config-service](services/config-service.md): settings
- [consent-service](services/consent-service.md): privacy choices
- [courier-dispatch](services/courier-dispatch.md): couriers
- [edge-gateway](services/edge-gateway.md): the front door
- [rate-limiter](services/rate-limiter.md): request limits
- [eta-predictor](services/eta-predictor.md): arrival times
- [event-collector](services/event-collector.md): clicks and views
- [experiments](services/experiments.md): A/B tests
- [feature-store](services/feature-store.md): numbers for the models
- [file-service](services/file-service.md): files
- [fraud-scorer](services/fraud-scorer.md): fraud score
- [gift-cards](services/gift-cards.md): gift cards
- [help-bot](services/help-bot.md): answers questions
- [auth-service](services/auth-service.md): sign-in
- [account-service](services/account-service.md): accounts
- [invoice-maker](services/invoice-maker.md): invoices
- [label-printer](services/label-printer.md): parcel labels
- [lake-loader](services/lake-loader.md): fills the warehouse
- [ledger](services/ledger.md): the books
- [listing-import](services/listing-import.md): product uploads
- [media-service](services/media-service.md): product pictures
- [email-worker](services/email-worker.md): email
- [sms-worker](services/sms-worker.md): text messages
- [push-worker](services/push-worker.md): push messages
- [metrics-api](services/metrics-api.md): business numbers
- [model-registry](services/model-registry.md): trained models
- [model-trainer](services/model-trainer.md): trains the models
- [notifier](services/notifier.md): who gets which message
- [order-history](services/order-history.md): past orders
- [order-service](services/order-service.md): orders
- [payment-gateway](services/payment-gateway.md): takes payments
- [payment-router](services/payment-router.md): picks a provider
- [payouts](services/payouts.md): pays sellers
- [pick-pack](services/pick-pack.md): picking and packing
- [price-engine](services/price-engine.md): prices
- [promotions](services/promotions.md): discounts
- [recommendations](services/recommendations.md): "you may also like"
- [refunds](services/refunds.md): money back
- [replenishment](services/replenishment.md): buys more
- [returns-service](services/returns-service.md): returns
- [reviews-api](services/reviews-api.md): reviews
- [route-planner](services/route-planner.md): routes
- [scheduler](services/scheduler.md): timed jobs
- [search-ranker](services/search-ranker.md): order of results
- [search-api](services/search-api.md): search
- [seller-onboarding](services/seller-onboarding.md): new sellers
- [seller-stats](services/seller-stats.md): sellers' numbers
- [shipment-service](services/shipment-service.md): shipments
- [stock-sync](services/stock-sync.md): sellers' stock
- [stock-service](services/stock-service.md): stock
- [stream-enricher](services/stream-enricher.md): cleans events
- [sessionizer](services/sessionizer.md): visits
- [subscriptions](services/subscriptions.md): repeat orders
- [supplier-hub](services/supplier-hub.md): suppliers
- [tax-service](services/tax-service.md): tax
- [taxonomy](services/taxonomy.md): categories
- [template-store](services/template-store.md): message texts
- [ticket-bridge](services/ticket-bridge.md): support tickets
- [tracking-api](services/tracking-api.md): "where is my parcel"
- [warehouse-router](services/warehouse-router.md): picks a warehouse

## Other companies

- [Stripe](services/stripe.md): card payments
- [PayPal](services/paypal.md): wallet payments
- [SendGrid](services/sendgrid.md): sends email
- [Twilio](services/twilio.md): sends texts
- [Google Maps](services/google-maps.md): maps and traffic
- [Other carriers](services/carriers.md): other carriers
- [Zendesk](services/zendesk.md): support desk
- [Claude API](services/claude-api.md): language model

## Data stores

- [cart-cache](services/cart-cache.md): carts and sessions
- [catalog-db](services/catalog-db.md): products
- [accounts-db](services/accounts-db.md): accounts
- [data-warehouse](services/data-warehouse.md): reports
- [ledger-db](services/ledger-db.md): the books
- [media-bucket](services/media-bucket.md): pictures and files
- [orders-db](services/orders-db.md): orders
- [search-index](services/search-index.md): search index
- [stock-db](services/stock-db.md): stock

## Watching it run

- [alert-router](services/alert-router.md): wakes people
- [prometheus](services/prometheus.md): metrics
- [grafana](services/grafana.md): dashboards
- [sentry](services/sentry.md): errors

## Flows

- [A shopper buys something](flows/checkout.md): How does a cart become a parcel?
- [The help bot answers](flows/help.md): What does the bot read before it answers?
- [Clicks teach the ranking](flows/learn.md): How do yesterday's clicks change today's results?
- [A seller adds products](flows/listing.md): How does a seller's file reach the search?
- [A seller gets paid](flows/payout.md): How does a sale become money for the seller?
- [A return](flows/return.md): How does a returned parcel become a refund?
- [A search](flows/search.md): What happens between typing and seeing results?
- [Where is my parcel?](flows/track.md): How does a shopper see where the courier is?

## Proposals, not built

- [Delivery slots](flows/slots.md): How could a shopper pick the hour of the delivery?
