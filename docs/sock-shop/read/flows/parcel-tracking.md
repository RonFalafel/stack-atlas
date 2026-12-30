# Parcel tracking

How could the page show where a parcel really is?

1. **A parcel comes out of the queue** (rabbitmq > queue-master, `shipping-task`) As today.
2. **Its state is written down** (queue-master > tracking, `PUT /parcels/:id`) New: today the parcel ends in a line of the log.
3. **The shopper opens past orders** (browser > front-end, `GET /orders, GET /orders/:id`) As today.
4. **The orders are looked up** (front-end > orders, `GET /orders/search/customerId, GET /orders/:id`) As today. Every order already has the id of its parcel.
5. **The real state is looked up** (front-end > tracking, `GET /parcels/:id`) New: the page shows it instead of the fixed word Shipped.

- New: tracking. Remembers the last known state of every parcel and answers the page. One small service with its own table.
- queue-master: Says when it has taken a parcel, instead of only printing its name.
- front-end: Shows the state from tracking instead of the fixed word Shipped.
