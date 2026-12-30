---
name: stack-atlas
description: Builds and maintains an atlas of a software system - one interactive HTML page that shows all services and what they send each other, read from the code of one or many repos, with the lines of code behind each fact, flows to play, proposals drawn on today's map, and small text files for agents. Use when someone wants a living architecture map, a service map, "how do our systems fit together", or to show a new feature on the existing system. For a single static picture of a small stack, a plain diagram is enough.
---

# stack-atlas

One HTML file that opens anywhere, built from small JSON facts. You read the code and write the facts, you decide where everything stands, and the script checks the facts, draws the lines and writes the page.

`A=<this folder>/scripts/atlas.py`. It needs Python 3.9 and no packages (`shot` needs playwright, `icons` needs the network).

## Build an atlas

1. **Scope.** Find out which repos, where the clones are, and what question the map must answer. Ask only what you cannot find. With many repos, start with the ones on the main path.
2. **Start.** `python3 $A init DIR --title "..."`, then put the repo URLs in `DIR/atlas.json`.
3. **Read the code.** `python3 $A scan REPO...` prints leads: what a repo runs, serves, calls and stores, with file:line. Open them and write one `facts/<repo>.json` per repo. Stores, vendors and ready-made images go in the facts of the repo that deploys them, or in `facts/outside.json`. Read [references/reading-repos.md](references/reading-repos.md) first: it says what counts as proof and what usually goes wrong. The fields are in [references/model.md](references/model.md).
   - More than about 6 repos: give each helper agent a few repos and its own facts files. Two agents never write the same file. Fix the list of service ids first, so that both ends of an API get the same name.
4. **Both ends.** For every API between two repos, open the sender and the receiver. A route nobody calls and a call to a route that is gone are both findings: write them with the status they have.
5. **Build.** Set `icon` on every service, `python3 $A icons DIR` for the logos (icons from `assets/icons/` need no download), then `python3 $A build DIR` until there are no errors. Read the warnings.
6. **Arrange it yourself.** Write `layout/map.txt` and `layout/board.txt`: text grids with one service, or one group, per cell. This decides whether the map can be read, so take time for it: [references/layout.md](references/layout.md).
7. **Look at it.** `uv run --with playwright python $A shot DIR map board` writes pictures to `DIR/shots/`, with all lines except those of the `quiet` services. Open them, move what is in the way, build, and look again. Add `--detail calm` to see what a reader sees first. `python3 $A hints DIR` lists the longest and backward lines. Two or three rounds are normal.
8. **Flows.** Three to eight stories that people ask about ("what happens when a user signs up?"), as steps over APIs that exist. Add an example to the APIs that matter most. Look at each, and at all of them as a Metro: `shot DIR metro flow-<id> flow-<id>--own`.
9. **Check the facts again**, from the code and not from memory. `CLONES` is the folder with one clone per repo, each named as in `repos`. `python3 $A stale DIR --repos CLONES` finds proof that points at nothing, which `build` cannot see. `python3 $A proof DIR [ID...] --repos CLONES` prints every fact with the lines behind it. Take the main path and at least 10 other APIs, and ask: is this the line that does it, does it run in production, does the data go this way? If mistakes turn up, check the rest too. Say in your answer what you checked and what is still open.

Views for `shot` and for links (`index.html#...`): `map`, `about`, `svc-<id>`, `group-<id>`, `area-<id>`, `line-<from>--<to>`, `api-<name>--<sender>` (a topic with several readers; open it once and copy the address), `flow-<id>`, `proposal-<id>`, `mission-<id>`. A flow or proposal takes `--own` or `--map`, then `--<step>`.

The same facts are drawn in three styles, and the reader picks one in the settings of the page: **Main path** (every service, the default), **Board** (a card per group) and **Metro** (a colored line per flow). A link can name the style: `main`, `board`, `metro`, or in front of a view: `metro--flow-<id>`.

The settings also have a level of detail: **Clean** (services and the main path), **Calm** (the default: also the lines that a flow uses, labels, a legend), **Detailed** (also the other lines, and what is not in production) and **Full** (everything, unfolded, with the lines of the `quiet` services). The gear next to it opens a table where the reader ticks what each level shows. What a level leaves out comes back when someone points at a service or opens it. An atlas without flows shows its other lines on Calm too. A link can ask for a level, for that visit only: `index.html?level=full#flow-<id>`.

## Keep it true

- When code changes, change the fact in the same pull request, then `build`. A new service gets a free cell, and everything else stays where people know it. Look if its cell is a good one.
- `python3 $A stale DIR --repos CLONES` lists the facts whose proof has changed since it was read, or was never right. Run it before a release or once a week, and read those lines again. It ends with an error code when there are any, so a CI job can run it.
- Commit everything except `shots/` (`init` writes a `.gitignore` for it).

## Show a new idea

Write `proposals/<id>.json` with the new services, the new APIs, what gets a new job, and the steps ([fields](references/model.md#proposals)). It opens on today's map, with only what is new in orange. Send the link `index.html#proposal-<id>`.

## Use it from an agent

`DIR/read/` has the same facts as text. Start at `index.md` and open only what the question needs: `services/<id>.md`, `flows/<id>.md`. Before you build on a fact, open the code it names.

A person hands these files to an agent with the button **Link for Claude**, for the whole system or for one service. The page checks if `read/` is next to it. When it isn't (the page was sent by mail, or put on a website alone), the button says **Facts for Claude** and copies the facts themselves. Set `home` in `atlas.json` when the folder also has a fixed address, such as a shared path or a URL.

## Rules

- **No fact without proof.** What you could not confirm gets status `unknown` and a note that says why. Never fill a gap with what such systems usually do.
- **Arrows follow the data.** A request goes from the caller, and its answer is not drawn. Something that is only picked up (from a queue, a metrics page) comes from where it is kept.
- **No secrets and no real data.** Examples have made-up values. The build stops at keys, passwords in URLs and email addresses, but it does not know the names of customers: you do.
- An atlas shows how a company is built. Before it is published or sent outside, ask its owner.
