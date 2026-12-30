# Sock Shop: index

Built by atlas.py from the facts. Don't edit it. Open only the services on your path.

## Shoppers

- [Shopper's browser](services/browser.md): shows the shop
- [load test](services/load-test.md): made-up shoppers

## Sock Shop

- [carts](services/carts.md): shopping carts
- [catalogue](services/catalogue.md): knows all socks
- [edge-router](services/edge-router.md): front door on Compose
- [front-end](services/front-end.md): web server and only way in
- [rabbitmq](services/rabbitmq.md): parcel queue
- [orders](services/orders.md): runs the checkout
- [payment](services/payment.md): says yes or no
- [queue-master](services/queue-master.md): end of the line
- [shipping-worker](services/shipping-worker.md): was the delivery
- [shipping](services/shipping.md): takes in parcels
- [user](services/user.md): customers, addresses, cards

## Stores

- [catalogue-db](services/catalogue-db.md): socks and tags
- [user-db](services/user-db.md): accounts
- [carts-db](services/carts-db.md): carts
- [orders-db](services/orders-db.md): orders
- [session-db](services/session-db.md): login sessions

## Metrics add-on

- [prometheus](services/prometheus.md): collects numbers
- [grafana](services/grafana.md): graphs
- [alertmanager](services/alertmanager.md): sends alerts
- [node-exporter](services/node-exporter.md): numbers of a machine
- [kube-state-metrics](services/kube-state-metrics.md): numbers of the cluster
- [disk usage](services/node-directory-size-metrics.md): size of big folders

## Logs and traces add-ons

- [fluentd](services/fluentd.md): collects logs
- [elasticsearch](services/elasticsearch.md): keeps logs
- [kibana](services/kibana.md): searches logs
- [jaeger](services/jaeger.md): follows requests

## Third party

- [Slack](services/slack.md): where alerts arrive

## Flows

- [Someone buys socks](flows/buy-socks.md): What happens between the Place order button and the parcel?
- [Something breaks](flows/error-alert.md): Who hears about it when a service gives errors?
- [Socks go into the cart](flows/fill-the-cart.md): Where do the socks and their price come from?
- [A shopper logs in](flows/log-in.md): What happens to the cart they had before the login?
- [A shopper looks at past orders](flows/past-orders.md): Is a parcel really shipped when the page says so?

## Proposals, not built

- [Parcel tracking](flows/parcel-tracking.md): How could the page show where a parcel really is?
