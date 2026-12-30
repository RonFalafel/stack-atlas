# From code to facts

`scan` gives leads, not facts. Every lead needs a look at the line and at what is around it. It knows the common frameworks of many languages, and it misses what is put together at run time or hidden in a library: when a service has no routes or no database in its list, look for them yourself.

## Where the truth is

| Question | Look first | Then |
|---|---|---|
| Which services exist? | Compose, Kubernetes, Helm, Terraform: what is really started | One image can run as several services: look at the command |
| Who calls whom? | The client code: a base URL or host plus a path | The setting that fills the host, in the deploy files |
| What does it serve? | The router, `.proto`, OpenAPI | Is that router really mounted? |
| Which topics? | Producer and consumer code | The setting that holds the topic's name, per environment |
| Which stores? | Connection code and migrations | The deploy files, for which database it is |
| Does it run in production? | Production values or overlays, feature flags | Without them, say `unknown`, not `live`. A project that has no production at all, such as an open-source demo: `live` means that it runs in the default setup. Say so in the `text` of `atlas.json` |

## What counts as proof

- The line that **sends** (the call, the publish) and the line that **receives** (the route, the consumer). A comment, a README or a variable nobody reads is not proof.
- `repo/path/file.go:41@commit`. The commit is the one you read (`scan` prints it), so the link still works when the file changes.
- Two repos: one proof on each side. When the names differ on the two sides, you have found either a rename or a bug. Find out which.

## What goes wrong most

1. **Dead code.** A client that is built and never used, a route behind a flag that is off. Search for the caller of the caller.
2. **Default values.** `localhost:8080` in the code says nothing about production.
3. **A proxy in between.** The gateway may rewrite paths. Read its rules and draw what really happens: client > gateway > service.
4. **Direction.** A service that polls a queue *gets* data, even though it makes the call.
5. **Same name, two things.** `api`, `user`, `worker` exist in many repos. Use ids that say which.
6. **Shared libraries.** The call may be in a library, in another repo. Follow it once, and name the service that uses it.
7. **Tests, examples, load tests.** They call everything and prove nothing.
8. **What isn't there.** When the code of one side is missing (a vendor, a closed repo), prove your side and say so in `note`.

## Handing parts to helper agents

Give each one: the list of service ids, its repos, `model.md` and this file, the name of the facts file it writes, and the rule that it may not guess. Ask for a list of what it could not confirm. Afterwards you check the APIs that cross two helpers' parts, because nobody else has seen both sides.
