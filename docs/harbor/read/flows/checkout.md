# A shopper buys something

How does a cart become a parcel?

1. **edge-gateway gets shop requests** (web-shop > edge-gateway, `GET /shop/* , POST /shop/*`) 
2. **bff-shop gets shop requests** (edge-gateway > bff-shop, `HTTP with the shopper's token`) 
3. **checkout-service gets cart to buy** (bff-shop > checkout-service, `POST /checkouts`) Starts a checkout. The answer comes when the order is placed or refused.
4. **The price is fixed** (checkout-service > price-engine, `Prices.Fix`) 
5. **The items are held** (checkout-service > stock-service, `Stock.Hold`) 
6. **The payment starts** (checkout-service > payment-gateway, `POST /payments`) The amount, the order and a one-time card token.
7. **Is it fraud?** (payment-gateway > fraud-scorer, `Fraud.Score`) 
8. **payment-router gets payment** (payment-gateway > payment-router, `Router.Charge`) 
9. **stripe gets card payments** (payment-router > stripe, `POST /v1/payment_intents`) 
10. **The order is placed** (checkout-service > order-service, `POST /orders`) 
11. **warehouse-router gets order events** (order-service > warehouse-router, `orders.events.v3`) Every change of an order. The most read topic of the platform.
12. **pick-pack gets orders to pack** (warehouse-router > pick-pack, `fulfil.jobs.v1`) 
13. **shipment-service gets packed parcels** (pick-pack > shipment-service, `fulfil.packed.v1`)
