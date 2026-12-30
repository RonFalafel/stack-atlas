# Delivery slots

How could a shopper pick the hour of the delivery?

1. **The shopper picks an hour** (bff-shop > checkout-service, `POST /checkouts`) The checkout shows only free hours.
2. **The hour is held** (checkout-service > slot-service, `POST /slots/hold`) For 15 minutes, until the payment is done.
3. **The route respects it** (slot-service > route-planner, `delivery.slots.v1`) The planner gets every promised hour.
4. **The courier's day** (courier-dispatch > route-planner, `Routes.Plan`) As today, with fixed hours in it.

- New: slot-service. Knows which hours are still free in each area.
- route-planner: Plans around the promised hours.
- checkout-service: Asks for a slot and holds it.
