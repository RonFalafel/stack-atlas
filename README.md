<div align="center">

<img src="skills/stack-atlas/assets/logo.svg" alt="" width="76">

# stack-atlas

**Point your coding agent at your repos. Get a map of the whole system that you can click, search and play.**

[![Tests](https://github.com/RonFalafel/stack-atlas/actions/workflows/test.yml/badge.svg)](https://github.com/RonFalafel/stack-atlas/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-4353dc)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-4353dc)](#requirements)
[![Agent skill](https://img.shields.io/badge/agent-skill-4353dc)](https://agentskills.io)

[**Website**](https://atlas.ronfalafel.com) · [**Live demo**](https://ronfalafel.github.io/stack-atlas/harbor/) · [Install](#install) · [What you get](#what-you-get) · [How it works](#how-it-works) · [Examples](#examples)

<a href="https://ronfalafel.github.io/stack-atlas/harbor/#flow-checkout">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/hero-dark.webp">
    <img src="docs/pictures/hero.webp" alt="A map of 100 services. A flow plays on it: a purchase travels step by step from the web shop through checkout, stock and payment to the parcel" width="100%">
  </picture>
</a>

</div>

> Build an atlas of the repos in ~/code/acme.

The agent reads the code, writes down which services exist and what they send each other, and keeps the line of code that proves each fact. You get **one HTML file**: no server, no account, no tracking. It opens offline, on a phone and in dark mode.

## Install

```bash
npx skills add RonFalafel/stack-atlas
```

Works with Claude Code, Codex, Cursor and [other agents that support skills](https://agentskills.io).

<details>
<summary>Without npx</summary>

```bash
git clone https://github.com/RonFalafel/stack-atlas
mkdir -p ~/.claude/skills
cp -r stack-atlas/skills/stack-atlas ~/.claude/skills/
```

For another agent, copy the folder to where that agent keeps its skills.

</details>

Then ask for it in your own words:

- *"Build an atlas of these four repos."*
- *"Add a flow for what happens when a user signs up."*
- *"Show my idea for a notification service on the atlas."*
- *"Which facts in the atlas are out of date?"*

## What you get

Every picture opens the live page at that spot.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/sock-shop/#svc-orders">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/service-dark.webp">
          <img src="docs/pictures/service.webp" alt="The card of the service orders: nine things it sends and two it gets, while the map lights up its neighbours" width="100%">
        </picture>
      </a>
      <p><b>Every service, with proof</b><br>Click one to see what it sends and gets, whether that runs in production, and a link to the lines of code behind it.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/sock-shop/#proposal-parcel-tracking">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/proposal-dark.webp">
          <img src="docs/pictures/proposal.webp" alt="A proposal drawn on the map: one new service and two new APIs in orange, on top of the services that exist" width="100%">
        </picture>
      </a>
      <p><b>New ideas on today's system</b><br>Draw a feature before anyone builds it. Only what is new is orange, so a reviewer sees at once what it adds and what it touches.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/supabase/#board">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/board-dark.webp">
          <img src="docs/pictures/board.webp" alt="Self-hosted Supabase as a Board: seven cards, such as App services and Data, and thick arrows for what they share" width="100%">
        </picture>
      </a>
      <p><b>Board</b><br>The same facts as one card per group. Good for the first five minutes with a new colleague.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/sock-shop/#metro">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/metro-dark.webp">
          <img src="docs/pictures/metro.webp" alt="The Sock Shop as a Metro: five flows, such as buying socks and logging in, run like train lines through shared stations" width="100%">
        </picture>
      </a>
      <p><b>Metro</b><br>Each flow is a line and each service a stop. Shows which flows share a service.</p>
    </td>
  </tr>
</table>

Also in the page:

- **Flows** that play step by step, on the big map or on their own.
- **Search** for a service, a topic, a team, or a word in a description.
- **An address for everything.** A service, a line, or step 5 of a flow: send the link, and the Back button works.
- **Answers for agents.** The same facts are small text files, one per service. The button *Link for Claude* hands them to an agent, which opens only what it needs.

### From calm to complete

A map of 100 services with every line on it helps nobody. The page starts calm, and one switch goes from **Clean** to **Full**. What a level leaves out comes back when you point at a service, and you choose what each level shows.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/harbor/?level=clean">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/level-clean-dark.webp">
          <img src="docs/pictures/level-clean.webp" alt="100 services without lines, except for one path that runs straight through" width="100%">
        </picture>
      </a>
      <p><b>Clean</b><br>The services and the main path.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/harbor/?level=calm">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/level-calm-dark.webp">
          <img src="docs/pictures/level-calm.webp" alt="The same 100 services with the lines that a flow uses" width="100%">
        </picture>
      </a>
      <p><b>Calm</b><br>Adds the lines of flows, what travels on them, and a legend. This is how it opens.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/harbor/?level=detailed">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/level-detailed-dark.webp">
          <img src="docs/pictures/level-detailed.webp" alt="The same 100 services with nearly all their lines" width="100%">
        </picture>
      </a>
      <p><b>Detailed</b><br>Adds the other lines, and what is not in production.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://ronfalafel.github.io/stack-atlas/harbor/?level=full">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/level-full-dark.webp">
          <img src="docs/pictures/level-full.webp" alt="The same 100 services with all lines, and the card about the map open" width="100%">
        </picture>
      </a>
      <p><b>Full</b><br>Shows everything there is, with every card unfolded.</p>
    </td>
  </tr>
</table>

## Examples

Open them, click around, and look at the folders: each one is a complete atlas.

| Live | What it is | Services | APIs | Read from |
|---|---|--:|--:|---|
| [**Harbor**](https://ronfalafel.github.io/stack-atlas/harbor/) | A made-up marketplace, to show how it handles size | 100 | 223 | [`docs/harbor`](docs/harbor) |
| [**Sock Shop**](https://ronfalafel.github.io/stack-atlas/sock-shop/) | The well-known microservices demo | 29 | 81 | [10 public repos](docs/sock-shop/atlas.json) |
| [**Supabase**](https://ronfalafel.github.io/stack-atlas/supabase/) | The self-hosted setup | 30 | 76 | [10 public repos](docs/supabase/atlas.json) |

These are examples of this tool. Sock Shop and Supabase did not make or review them.

## How it works

```mermaid
flowchart LR
  code["Your repos"] -- "the agent reads" --> facts["facts/*.json<br>one file per repo"]
  facts -- "atlas.py build" --> check{"Checks"}
  check -- "errors" --> facts
  check --> page["index.html<br>for people"]
  check --> text["read/*.md<br>for agents"]
```

1. **The agent reads, the script checks.** `scan` finds leads in the code: routes, topics, databases, calls. The agent opens each one and writes a fact with `repo/path/file.go:41@commit`. The build stops when a flow uses an API that nobody wrote down, or when something looks like a secret. `stale` compares every proof with the code.
2. **The agent arranges, the script draws.** Where a service stands is a decision about meaning, so the agent makes it, in a plain text grid. The script routes the lines around the services and their names.
3. **It stays true.** `stale` lists the facts whose code has changed since someone read it. Change the fact in the same pull request as the code, and the map keeps up.

An atlas is a folder of small text files next to one HTML file, so it lives in git and is reviewed like code:

```
atlas/
  atlas.json          title, areas, groups, the main path
  facts/<repo>.json   services, what they send, and the proof
  flows/  proposals/  the stories to play, the ideas to show
  layout/map.txt      who stands where
  index.html          the page (built)
  read/               the same as text, for agents (built)
```

## Without an agent

Everything the agent runs, you can run too. Build the 100-service example yourself:

```bash
git clone https://github.com/RonFalafel/stack-atlas && cd stack-atlas
python3 tests/data/market.py /tmp/harbor
python3 skills/stack-atlas/scripts/atlas.py icons /tmp/harbor          # optional: brand logos, from the network
python3 skills/stack-atlas/scripts/atlas.py build /tmp/harbor --open
```

| Command | What it does |
|---|---|
| `atlas.py init DIR` | Starts an empty atlas |
| `atlas.py scan REPO...` | Lists leads in the code, with file and line |
| `atlas.py build DIR` | Checks the facts and writes the page |
| `atlas.py hints DIR` | Says which services to move to make the map easier to follow |
| `atlas.py shot DIR` | Takes pictures of the page |
| `atlas.py proof DIR --repos CLONES` | Prints every fact with the code behind it |
| `atlas.py stale DIR --repos CLONES` | Lists the facts whose code has changed |

The fields of every file are in [`references/model.md`](skills/stack-atlas/references/model.md).

## Requirements

- Python 3.9 or newer. No packages to install.
- For `shot` only: [uv](https://docs.astral.sh/uv/) or Playwright, and Chrome.

**What leaves your computer:** nothing from the scripts, except that `icons` downloads logos by name. The page loads nothing from the network. Your agent reads your code the way it always does.

> [!NOTE]
> An atlas shows how a system is built. Ask its owner before you publish one.

## Contributing

Bug reports and ideas are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Every change runs the unit tests on three systems, and more than 600 checks of the page in Chromium, Firefox and WebKit.

## Credits and licenses

- Inspired by [stack-diagram](https://github.com/caru-ini/stack-diagram) by caru-ini, which draws one beautiful picture of a small stack. `fetch_icons.py` comes from there.
- Code and docs: MIT, see [LICENSE](LICENSE). Fonts (Nunito Sans, DM Mono): SIL OFL 1.1. Interface icons: [Lucide](https://lucide.dev), ISC. Details in [NOTICE.md](skills/stack-atlas/NOTICE.md).
- The skill contains no brand logos. `icons` downloads them from public collections when you run it. The example pages in `docs/` show some. All logos and names are trademarks of their owners, and showing them does not mean that they endorse this project.
