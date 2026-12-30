# Something breaks

Who hears about it when a service gives errors?

1. **Too many errors for 5 minutes** (prometheus > alertmanager, `alert HighErrorRate`) Prometheus asks every service for its numbers each 15 seconds. But the rule watches a name that only shipping still sends, so errors in orders or carts would stay silent.
2. **A message in #sockshop-ops** (alertmanager > slack, `hooks.slack.com, #sockshop-ops`) Only when the installer gave it a webhook.
3. **Someone opens the dashboard** (grafana > prometheus, `data source prometheus`) The shop's graphs ask for the same old name, so most of them would be empty.
