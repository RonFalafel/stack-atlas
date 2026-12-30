"""Writes the made-up marketplace of market.txt as an atlas: one facts file per repo."""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
BIG = {("bff-shop", "checkout-service"): ("POST /checkouts", {"cart_id": "cart_31", "address_id": "addr_1", "payment": {"token": "one-time-token", "gift_card": None}}),
       ("checkout-service", "payment-gateway"): ("POST /payments", {"order_ref": "ord_1042", "amount": {"value": 4990, "currency": "EUR"}, "card_token": "one-time-token"}),
       ("order-service", "warehouse-router"): ("topic orders.events.v3, key ord_1042", {"order_id": "ord_1042", "state": "PAID", "lines": [{"sku": "mug-blue", "count": 2}], "at": "2026-01-15T10:00:00Z"}),
       ("warehouse-router", "pick-pack"): ("topic fulfil.jobs.v1", {"order_id": "ord_1042", "warehouse": "north-1", "lines": [{"sku": "mug-blue", "shelf": "B-14", "count": 2}]}),
       ("chat-service", "help-bot"): ("HelpBot.Answer", {"chat_id": "chat_77", "question": "Where is my parcel?", "language": "en"}),
       ("event-collector", "stream-enricher"): ("topic events.raw.v2", {"kind": "product_view", "sku": "mug-blue", "session": "s_9"})}
FLOWS = [
    ("checkout", "A shopper buys something", "How does a cart become a parcel?", """web-shop > edge-gateway > bff-shop > checkout-service
checkout-service > price-engine : The price is fixed
checkout-service > stock-service : The items are held
checkout-service > payment-gateway : The payment starts
payment-gateway > fraud-scorer : Is it fraud?
payment-gateway > payment-router > stripe
checkout-service > order-service : The order is placed
order-service > warehouse-router > pick-pack > shipment-service"""),
    ("track", "Where is my parcel?", "How does a shopper see where the courier is?", """courier-app > edge-gateway > bff-partners > courier-dispatch > tracking-api
tracking-api > eta-predictor : When will it arrive?
tracking-api > notifier > push-worker > ios-app"""),
    ("search", "A search", "What happens between typing and seeing results?", """web-shop > edge-gateway > bff-shop > search-api > search-index
search-api > search-ranker > feature-store"""),
    ("listing", "A seller adds products", "How does a seller's file reach the search?", """seller-portal > edge-gateway > bff-partners > listing-import
listing-import > media-service > media-bucket
listing-import > catalog-api > catalog-indexer > search-index"""),
    ("payout", "A seller gets paid", "How does a sale become money for the seller?", """order-service > commission-engine > ledger
ledger > ledger-db
ledger > payouts > stripe
payouts > invoice-maker > file-service > media-bucket"""),
    ("return", "A return", "How does a returned parcel become a refund?", """bff-shop > returns-service > label-printer
returns-service > stock-service
returns-service > refunds > payment-gateway
refunds > ledger
refunds > notifier > email-worker > sendgrid"""),
    ("learn", "Clicks teach the ranking", "How do yesterday's clicks change today's results?", """web-shop > edge-gateway > event-collector > stream-enricher > lake-loader > data-warehouse
model-trainer > model-registry
search-ranker > model-registry"""),
    ("help", "The help bot answers", "What does the bot read before it answers?", """bff-shop > chat-service > help-bot
help-bot > search-index
help-bot > order-history
help-bot > claude-api""")]


def read():
    part, out = None, defaultdict(list)
    for line in (HERE / "market.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("@"):
            part = line[1:]
        elif line.strip() and not line.startswith("#"):
            out[part].append([x.strip() for x in line.split("|")])
    return out


def write(folder):
    folder, t = Path(folder), read()
    for d in ("facts", "flows", "missions", "proposals", "layout"):
        (folder / d).mkdir(parents=True, exist_ok=True)
    apis = [dict(zip(("from", "to"), x[0].split(" > ")), kind=x[1], name=x[2], carries=x[3], status=(x[4] if len(x) > 4 and x[4] else "live"),
                 **({"text": x[5]} if len(x) > 5 else {})) for x in t["api"]]
    for s in t["config"][0][0].split():
        apis.append({"from": "config-service", "to": s, "kind": "grpc", "name": "Settings.Watch", "carries": "settings", "pulled": True, "status": "live"})
    for s in t["metrics"][0][0].split():
        apis.append({"from": s, "to": "prometheus", "kind": "http", "name": "GET /metrics", "carries": "metrics", "pulled": True, "status": "live"})
    repo = {s[0]: s[2] or "vendors" for s in t["service"]}
    files = defaultdict(lambda: {"services": [], "apis": []})
    groups = {g[0] for g in t["group"]}
    for i, group, r, icon, role, text in t["service"]:
        s = {"id": i, "name": i, "role": role, "icon": icon, "text": text}
        s["group" if group in groups else "area"] = group
        if r:
            s.update(repo=r, proof=["%s/deploy/service.yaml:12@0123abc" % r])
        if group == "vendors":
            s["name"] = {"stripe": "Stripe", "paypal": "PayPal", "sendgrid": "SendGrid", "twilio": "Twilio", "google-maps": "Google Maps", "carriers": "Other carriers", "zendesk": "Zendesk", "claude-api": "Claude API"}[i]
        files[repo[i]]["services"].append(s)
    line = defaultdict(int)
    for x in apis:
        r = repo[x["from"]] if repo[x["from"]] != "vendors" else repo[x["to"]]
        line[r] += 17
        x["proof"] = ["%s/src/%s.txt:%d@%s" % (r, x["to"], line[r], "0123abc")]
        if (x["from"], x["to"]) in BIG:
            head, body = BIG[x["from"], x["to"]]
            x["example"] = [{"title": "Message" if "topic" in head else "Request", "line": head, "body": body}]
        files[r]["apis"].append(x)
    for r, f in files.items():
        (folder / "facts" / (r + ".json")).write_text(json.dumps(f, indent=1), encoding="utf-8")
    for i, title, question, text in FLOWS:
        steps = []
        for row in text.splitlines():
            way, _, name = row.partition(" : ")
            way = way.split(" > ")
            for a, b in zip(way, way[1:]):
                x = next(x for x in apis if x["from"] == a and x["to"] == b)
                steps.append({"from": a, "to": b, "api": x["name"], "title": name or "%s gets %s" % (b, x["carries"]), "text": x.get("text", "")})
        (folder / "flows" / (i + ".json")).write_text(json.dumps({"id": i, "title": title, "question": question, "steps": steps}, indent=1), encoding="utf-8")
    (folder / "missions" / "fraud.json").write_text(json.dumps({"id": "fraud", "title": "Fewer false alarms in fraud", "note": "The payments team's work this quarter.",
        "services": ["fraud-scorer", "payment-gateway", "feature-store", "model-trainer", "model-registry"]}, indent=1), encoding="utf-8")
    (folder / "proposals" / "slots.json").write_text(json.dumps({"id": "slots", "title": "Delivery slots", "question": "How could a shopper pick the hour of the delivery?",
        "services": [{"id": "slot-service", "name": "slot-service", "group": "delivery", "icon": "calendar", "role": "delivery hours", "text": "Knows which hours are still free in each area."}],
        "changes": [{"service": "route-planner", "job": "Plans around the promised hours."}, {"service": "checkout-service", "job": "Asks for a slot and holds it."}],
        "apis": [{"from": "checkout-service", "to": "slot-service", "kind": "http", "name": "POST /slots/hold", "carries": "hour to hold"},
                 {"from": "slot-service", "to": "route-planner", "kind": "kafka", "name": "delivery.slots.v1", "carries": "promised hours"}],
        "steps": [{"from": "bff-shop", "to": "checkout-service", "title": "The shopper picks an hour", "text": "The checkout shows only free hours."},
                  {"from": "checkout-service", "to": "slot-service", "title": "The hour is held", "text": "For 15 minutes, until the payment is done."},
                  {"from": "slot-service", "to": "route-planner", "title": "The route respects it", "text": "The planner gets every promised hour."},
                  {"from": "courier-dispatch", "to": "route-planner", "title": "The courier's day", "text": "As today, with fixed hours in it."}]}, indent=1), encoding="utf-8")
    for f in (HERE / "market-layout").glob("*.txt"):
        (folder / "layout" / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    areas = [{"id": a[0], "name": a[1], "color": a[2], "groups": [dict(id=g[0], name=g[1], **({"color": g[3]} if len(g) > 3 else {})) for g in t["group"] if g[2] == a[0]]} for a in t["area"]]
    about = {"title": "Harbor (made up)", "text": "A made-up marketplace with 100 services, to test the atlas.", "areas": areas,
             "back": {"label": "GitHub", "url": "https://github.com/RonFalafel/stack-atlas"},
             "repos": {r: "https://example.com/harbor/" + r for r in files if r != "vendors"},
             "mainPath": ["web-shop", "edge-gateway", "bff-shop", "checkout-service", "order-service", "warehouse-router", "pick-pack", "shipment-service", "courier-dispatch"]}
    (folder / "atlas.json").write_text(json.dumps(about, indent=1), encoding="utf-8")
    return len(t["service"]), len(apis), len(files)


if __name__ == "__main__":
    print("%d services, %d APIs, %d facts files" % write(sys.argv[1]))
