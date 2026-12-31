# The files of an atlas

```
atlas.json          title, repos, areas and groups, the main path
facts/<repo>.json   {"services": [...], "apis": [...]}      one file per repo
flows/<id>.json     a story in steps
missions/<id>.json  what a team works on now
proposals/<id>.json an idea, drawn on today's map
layout/*.txt        where everything stands                 (see layout.md)
icons/              logos, by the name in "icon"
index.html, read/   built, don't edit
```

Unknown fields are errors, so a typo doesn't get lost. Ids have small letters, digits and single dashes.

## atlas.json

```json
{
  "title": "Harbor",
  "text": "One sentence about the system.",
  "repos": {"checkout": "https://github.com/harbor/checkout"},
  "areas": [
    {"id": "clients", "name": "Clients", "color": "teal"},
    {"id": "platform", "name": "Harbor platform", "color": "blue", "text": "Runs in one cluster.",
     "groups": [{"id": "payments", "name": "Payments", "color": "green"}, {"id": "orders", "name": "Orders"}]}
  ],
  "mainPath": ["web-shop", "gateway", "checkout", "orders"]
}
```

- **Area**: a big part of the map, such as clients, your platform, data stores, third parties. 3 to 6 of them. Colors: blue, green, purple, teal, pink, gray. Orange is only for what is new in a proposal.
- **Group**: services that belong together, by job and not by repo. 2 to 8 services each. Give a color only to one or two groups that matter most.
- **mainPath**: the one path that explains the system, 4 to 10 services. Drawn thick and blue, so there must be an API between each two of them.
- **many** (optional, on an area): "one per shop" or "50 of these", for a part that exists many times, such as the tills in each shop. It is drawn as a stack.
- **home** (optional): the address or path where this folder is kept, for the "Link for Claude" button. The page finds the folder by itself when it stands in it; without both, the button copies the facts.
- **back** (optional): `{"label": "Docs", "url": "https://..."}`, a button in front of the title, for an atlas that is part of a website or a repo.
- **quiet** (optional): services that nearly everything talks to, such as metrics or settings. Most of their lines show only when someone points at them. Left out, the build picks those with far more neighbours than the others (in a small system about half of all services, in a big one 12 or more) and says which. Look if you agree. `[]` turns it off.
- **repos**: the name that proofs use, which is also the name of the clone's folder, and the URL that turns every proof into a link.

## Services

```json
{"id": "payment-gateway", "name": "payment-gateway", "group": "payments", "role": "takes payments",
 "text": "The only service that talks about cards.", "icon": "java", "repo": "payments",
 "runs": "Kubernetes, 6 pods", "owners": ["Payments team"], "aliases": ["paygate"],
 "proof": ["payments/deploy/gateway.yaml:12@4f0c2ab"]}
```

| Field | |
|---|---|
| `id` | Needed. Small letters, digits, dashes. Links and the map use it, so don't change it later |
| `group` or `area` | Needed. `area` alone is for areas without groups |
| `text` | One or two plain sentences: what it does and why it exists |
| `role` | 2 to 5 words, up to about 30 letters. Shown on the Board, in search and in lists |
| `icon` | A file name from `assets/icons/` (`database`, `globe`, `bot`), a logo to fetch (`postgresql`, `kafka`, `aws/s3`, or a full URL), or a file you put in `icons/` |
| `tile` | `dark` for a white logo, `bare` for a logo that fills its tile |
| `repo`, `runs`, `owners`, `people`, `aliases`, `links` (`[{"label", "url"}]`), `proof` | Optional |

A database, queue or bucket that several services use is a service too. One that belongs to a single service can be one, or a line in its `text`. A topic is not a service: it is the `name` of an API.

## APIs

```json
{"from": "orders", "to": "warehouse", "kind": "kafka", "name": "orders.events.v3", "carries": "order events",
 "text": "Every change of an order.", "status": "live",
 "proof": ["orders/src/Publisher.java:41@8c1d02e", "warehouse/consumer/main.go:77@19aa3f0"],
 "example": [{"title": "Message", "line": "key ord_example", "body": {"order_id": "ord_example", "state": "PAID"}}]}
```

| Field | |
|---|---|
| `from`, `to` | Needed. The way the data goes, see [below](#which-way-does-the-arrow-go) |
| `kind` | Needed. `http`, `grpc`, `kafka`, `sql`, `s3`, `websocket`, `webhook`, ... |
| `name` | Needed. What you would search for: the route, the topic, the table, the RPC. Write a topic the same way for its sender and all its readers: search shows them as one. Several routes of one kind can share an entry: `GET /orders, POST /orders` |
| `carries` | The data itself in a word or two, up to 24 characters: `order events`, not `sends orders`. The map shows it after "gets" or "sends" when someone chooses a service, and next to a line; in a card it is the title of the API |
| `status` | `live` (default), `partial` (only in some setups, such as an optional part), `dev`, `off` (built, but switched off, broken or never called), `planned`, `unknown` |
| `text`, `note` | What it is for; a caveat |
| `proof` | `repo/path/file:line@commit` or `file:10-18@commit`. The best has both ends. Keep it to the few lines that do it |
| `pulled` | `true` when the receiver comes and takes it, see [below](#which-way-does-the-arrow-go) |
| `example` | A list of messages: `title`, `line` (the request line, or topic and key) and `body` (JSON or text). Made-up values |

An API is stored once, in the facts of the repo that sends it.

### Which way does the arrow go?

| Case | Arrow |
|---|---|
| A request with an answer: HTTP, gRPC, a query, a bucket. Even a `GET` or a `SELECT` | From the caller. The answer is not drawn: say in `text` what comes back when that is the point |
| Picked up without asking anybody: a queue's messages, metrics, a file in a shared folder | From where it is kept, with `"pulled": true` |
| Each side starts something by itself: a request there, a webhook back | Two APIs, one each way |

So most pairs of services have one arrow. Many two-way arrows mean that answers were drawn.

## Flows

```json
{"title": "A shopper buys something", "question": "How does a cart become a parcel?", "steps": [
  {"from": "web-shop", "to": "gateway", "title": "The shopper pays", "text": "One or two sentences."},
  {"from": "gateway", "to": "checkout", "api": "POST /checkouts", "title": "..."}]}
```

Every step is an API that exists, in its direction. `api` (its `name`) is needed only when there are several between the two. 4 to 12 steps.

## Missions

`{"title": "Fewer false alarms", "note": "...", "services": ["fraud-scorer", "payment-gateway"]}` lights those services. `"apis": [["a", "b"], ["b", "c", "name"]]` lights only these lines.

## Proposals

```json
{"title": "Delivery slots", "question": "How could a shopper pick the hour?",
 "services": [{"id": "slot-service", "name": "slot-service", "group": "delivery", "icon": "calendar", "text": "..."}],
 "changes": [{"service": "route-planner", "job": "Plans around the promised hours."}],
 "apis": [{"from": "checkout", "to": "slot-service", "kind": "http", "name": "POST /slots/hold", "carries": "hour to hold"}],
 "steps": [{"from": "checkout", "to": "slot-service", "title": "The hour is held"}]}
```

Steps may use today's APIs and the new ones. A new service gets a free cell. When the idea is built, move its services and APIs into `facts/` and delete the proposal.
