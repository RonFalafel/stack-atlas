#!/usr/bin/env python3
"""Builds an atlas: a page that shows the services of a system and what they send each other.

  atlas.py init DIR                 a new, empty atlas in DIR
  atlas.py build DIR [--open]       checks the facts and writes DIR/index.html and DIR/read/
  atlas.py hints DIR                what to move in DIR/layout/map.txt to make the map easier to follow
  atlas.py shot DIR [VIEW ...]      pictures of the page, to look at it without a screen
  atlas.py icons DIR                fetches the brand logos that the services name
  atlas.py scan REPO [REPO ...]     leads to read first in a repo: what it runs, serves and calls
  atlas.py proof DIR [ID ...] --repos CLONES  prints the code behind the facts, to check them
  atlas.py stale DIR --repos CLONES which proof in the code has changed since it was read

Python 3.9 or newer, no packages. Only `icons` uses the network.
"""
import argparse
import base64
import copy
import datetime
import html
import json
import re
import subprocess
import sys
import unicodedata
import webbrowser
from pathlib import Path

sys.dont_write_bytecode = True                        # the folder of a skill stays as it was installed
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid  # noqa: E402
import lines  # noqa: E402
import model  # noqa: E402

SKILL = Path(__file__).resolve().parents[1]
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
CELL, TILE, LINE, NAME = 112, 36, 14, 12.5     # a service: width with its name, the tile, one line of the name, its letters
ROW, ROW_W, CARD_HEAD, SCREEN = 42, 196, 32, (1580, 830)  # Board: a service in a card, the title of the card, the usual screen
STATION, TRACK = 34, 9                                   # Metro: a stop, the room of one line


# ---------------------------------------------------------------- names

# how wide each letter of the bold font is, in hundredths of its size
LETTERS = dict(zip(map(chr, range(32, 127)), (
    27, 25, 45, 60, 60, 94, 73, 24, 36, 36, 45, 60, 25, 43, 25, 31, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 25, 25, 60, 60, 60, 46,
    95, 74, 69, 68, 76, 60, 56, 74, 77, 28, 35, 66, 56, 87, 75, 79, 65, 79, 69, 63, 62, 74, 71, 111, 67, 62, 60, 35, 31, 35, 60, 50,
    50, 55, 60, 47, 60, 54, 36, 60, 58, 26, 26, 54, 32, 88, 58, 58, 60, 60, 39, 49, 38, 58, 53, 85, 55, 53, 47, 39, 29, 39, 60)))


def text_width(text, size=NAME):
    return sum(LETTERS.get(c) or (105 if unicodedata.east_asian_width(c) in "WF" else 62) for c in text) * size / 100


def mono_width(text, size=11):
    return len(text) * size * 0.6


def cut_text(text, room, size=NAME):
    if text_width(text, size) <= room:
        return text
    while text and text_width(text + "…", size) > room:
        text = text[:-1]
    return text.rstrip(" -_./") + "…"


def name_lines(name, room=CELL, most=3):
    """Breaks a name at spaces, dashes and the like, so that it fits under its tile."""
    parts = [p for p in re.split(r"(?<=[\s\-_./:])|(?<=[a-z])(?=[A-Z])", name) if p]
    out = [""]
    for p in parts:
        while text_width(p.rstrip()) > room:       # one long word
            cut = next(n for n in range(len(p), 0, -1) if text_width(p[:n]) <= room - 6)
            if out[-1]:
                out.append("")
            out[-1] = p[:cut]
            out.append("")
            p = p[cut:]
        if text_width((out[-1] + p).rstrip()) > room:
            out.append("")
        out[-1] += p
    out = [x.strip() for x in out if x.strip()] or [name]
    if len(out) > most:
        out = out[:most]
        out[-1] = out[-1][:-1] + "…"
    return out


# ---------------------------------------------------------------- the drawings

def style_of(apis):
    status = {x["status"] for x in apis}
    return "on" if status & {"live", "partial"} else "dashed" if status - {"unknown"} else "dotted"


def pick_quiet(m):
    """Services that nearly everything talks to, such as metrics or settings: {service: the sides to hide}.
    Those lines show only when someone points at them. A side with up to three lines stays."""
    out, into = {}, {}
    for x in m.apis:
        out.setdefault(x["from"], set()).add(x["to"])
        into.setdefault(x["to"], set()).add(x["from"])
    least = max(min(12, max(6, 0.45 * len(m.services))), 0.14 * len(m.services))
    chosen = m.about.get("quiet")
    if chosen is None:
        chosen = [s["id"] for s in m.services if s["id"] not in m.about.get("mainPath", [])
                  and len(out.get(s["id"], set()) | into.get(s["id"], set())) >= least]
    return {s: {side for side, near in (("out", out), ("in", into)) if len(near.get(s, ())) > 3} for s in chosen}


def hides(quiet, a, b):
    return "out" in quiet.get(a, ()) or "in" in quiet.get(b, ())


def merge(apis, main=(), flows=(), quiet=None):
    """One link for each pair of services, with the numbers of its APIs."""
    pairs = {}
    for i, x in enumerate(apis):
        a, b = x["from"], x["to"]
        k = (b, a) if (b, a) in pairs else (a, b)
        pairs.setdefault(k, []).append(i)
    for a, b in list(pairs):                         # one way is live and the other is not: two lines, not one that lies
        there = [i for i in pairs[a, b] if apis[i]["from"] == a]
        back = [i for i in pairs[a, b] if apis[i]["from"] == b]
        if there and back and style_of([apis[i] for i in there]) != style_of([apis[i] for i in back]):
            pairs[a, b], pairs[b, a] = there, back
    main = set(main)
    main |= {(b, a) for a, b in main if (b, a) not in pairs or (a, b) not in pairs}
    out = []
    for (a, b), idx in pairs.items():
        ways = {(apis[i]["from"], apis[i]["to"]) for i in idx}
        rank = 0 if (a, b) in main else 1 if ways & set(flows) else 3 if all(hides(quiet or {}, *w) for w in ways) else 2
        l = lines.Link(a, b, len(ways) > 1, style_of([apis[i] for i in idx]), rank)
        l.apis = idx
        out.append(l)
    return out


def outline(places, titled):
    """Cells under a group's title and spots where a line would cross it."""
    top, cross = [], []
    for g, (c, r, w, h) in places.group.items():
        if g not in titled:
            continue
        reach = text_width(titled[g], 11.5) + 16
        if reach > CELL / 2 - 6:
            top.append((c, r))
        if reach > CELL:
            cross.append((c + 1, r))
    return top, cross


def render(places, links, box, groups, areas, alone=False, look=lines.Look, many=None, above=None):
    """Routes the links and returns the drawing as plain data. alone: no two links share a stretch.
    many: words after the title of an area. above: more room over a row."""
    if alone:
        for i, l in enumerate(links):
            l.net = (i,)
    lines.make_nets([l for l in links if l.net is None])
    router = lines.Router(places.cols, places.rows, places.cell, *outline(places, groups))
    router.route([l for l in links if l.rank < 3])
    router.route([l for l in links if l.rank == 3])
    wide = {g: text_width(groups[g], 11.5) + 18 for g in groups}
    wide.update({a: text_width(areas[a], 14.5) + 24 + (mono_width(many[a]) + 8 if a in (many or {}) else 0) for a in areas})
    out = lines.draw(places, links, box, set(groups), set(areas), look, wide, above or {})
    mids = []
    for l in links:
        mids.append(middle(l, links, mids))
    out["lines"] = [{"a": l.a, "b": l.b, "both": l.both, "rank": l.rank, "style": l.style, "apis": l.apis, **({} if l.flow is None else {"flow": l.flow}),
                     "pts": l.points, "mid": mid} for l, mid in zip(links, mids)]
    return out


def middle(link, links, there=()):
    """A point on a line for a step's number: on its longest stretch that no other line covers, away from the numbers that are there."""
    def on(p, a, b):
        return min(a[0], b[0]) - .5 <= p[0] <= max(a[0], b[0]) + .5 and min(a[1], b[1]) - .5 <= p[1] <= max(a[1], b[1]) + .5
    pts, best = link.points, None
    others = [(p, q) for l in links if l is not link and l.net == link.net for p, q in zip(l.points, l.points[1:])]
    for a, b in zip(pts, pts[1:]):
        length = abs(a[0] - b[0]) + abs(a[1] - b[1])
        for t in (0.5, 0.75, 0.25, 0.62, 0.38):
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            free = not any(on(p, c, d) for c, d in others)
            apart = not any(abs(p[0] - x) < 21 and abs(p[1] - y) < 21 for x, y in there)
            value = (free, apart, length - 20 * (t != 0.5) - 20 * (t in (0.25, 0.75)))
            if best is None or value > best[0]:
                best = (value, p)
    return [round(best[1][0], 1), round(best[1][1], 1)]


class Atlas:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.m = model.load(self.folder)
        self.names = {} if self.m.errors else {s["id"]: name_lines(s["name"]) for s in self.m.services}

    def box(self, more=()):
        """The size of a service on a drawing. more: new services of a proposal. Returns their names in lines too."""
        extra = {s["id"]: name_lines(s["name"]) for s in more}
        return lambda s: (CELL, TILE, TILE, 6 + LINE * len(extra.get(s) or self.names[s])), extra

    def layout(self, name, known, start):
        """The cells of layout/NAME.txt, or of `start` when nobody wrote that file. Says if the file is there."""
        path = self.folder / "layout" / (name + ".txt")
        if not path.exists():
            return start(), False
        text = path.read_text(encoding="utf-8")
        if name == "board":                          # an area without groups stands there under its own id
            text = re.sub(r"\S+", lambda x: "~" + x[0] if "~" + x[0] in known else x[0], text)
        cell, notes = grid.read(text, known, "layout/%s.txt" % name)
        self.notes += notes
        return cell, True

    def draw(self):
        m = self.m
        self.notes, self.fresh, self.drafts, self.quiet = [], [], [], pick_quiet(m)
        self.service = {s["id"]: s for s in m.services}
        self.area_of = {s["id"]: s["area"] for s in m.services}
        self.group_of = {s["id"]: s.get("group") or "~" + s["area"] for s in m.services}     # "~" is a group without a title
        self.area_name = {a["id"]: a.get("name", a["id"]) for a in m.areas}
        self.many = {a["id"]: a["many"] for a in m.areas if a.get("many")}
        self.titles = {g["id"]: g.get("name", g["id"]) for a in m.areas for g in a.get("groups", [])}
        self.members = {}
        for a in m.areas:
            for g in ["~" + a["id"]] + [g["id"] for g in a.get("groups", [])]:
                ids = [s for s in self.group_of if self.group_of[s] == g]
                if ids:
                    self.members[g] = ids
        path = m.about.get("mainPath") or []
        in_flow = {(s["from"], s["to"]) for f in m.flows for s in f["steps"]}
        links = merge(m.apis, zip(path, path[1:]), in_flow, self.quiet)
        base = self.place_map([(l.a, l.b) for l in links])
        self.base, self.links = base, links
        look = lines.Dense if len(m.services) > 60 else lines.Look
        views = {"map": render(base, links, self.box()[0], self.titles, self.area_name, look=look, many=self.many)}
        if len(self.members) > 1:
            views["board"] = self.board(path)
        if m.flows:
            views["metro"] = self.metro()
        for f in m.flows:
            views["flow:" + f["id"]] = self.steps(f, m.apis)
        for p in m.proposals:
            views["proposal:" + p["id"]] = self.proposal(p, base, links)
            views["flow:" + p["id"]] = self.steps(p, m.apis + p.get("apis", []))
        return views

    def place_map(self, pairs):
        """The map as it was written, with a cell for every service that is not in it yet."""
        def start():
            return grid.draft([[self.members[g] for g in self.members if self.area_of[self.members[g][0]] == a] for a in self.area_name])
        cell, written = self.layout("map", self.area_of, start)
        if not written or grid.DRAFT in (self.folder / "layout/map.txt").read_text(encoding="utf-8"):
            self.drafts.append("map")
        places = grid.Places(cell).outline(self.group_of, self.area_of)
        for s in self.area_of:
            if s not in places.cell:
                self.fresh.append(s)
                grid.add(places, s, self.group_of[s], self.area_of[s], pairs, dict(self.group_of), dict(self.area_of),
                         self.m.about.get("mainPath") or [])
        return places

    def board(self, path):
        """The groups as cards that list their services, with one arrow for everything two cards send each other."""
        m, group, members = self.m, self.group_of, self.members
        in_flow = {(s["from"], s["to"]) for f in m.flows for s in f["steps"]}
        apis = [{"from": group[x["from"]], "to": group[x["to"]], "status": x["status"], "i": i}
                for i, x in enumerate(m.apis)
                if group[x["from"]] != group[x["to"]] and ((x["from"], x["to"]) in in_flow or not hides(self.quiet, x["from"], x["to"]))]
        way = [group[s] for s in path]
        main, seen = [], set()
        for a, b in zip(way, way[1:]):              # the main path may come back to a group: draw it once
            if a != b and b not in seen:
                main.append((a, b))
            seen |= {a, b}
        links = merge(apis, main, {(group[a], group[b]) for a, b in in_flow})
        for l in links:
            l.apis = [apis[i]["i"] for i in l.apis]
        home = {g: self.area_of[ids[0]] for g, ids in members.items()}
        cell, written = self.layout("board", members, lambda: grid.draft(
            [[[g] for g in members if home[g] == a] for a in self.area_name], 1.1))
        if not written:
            self.drafts.append("board")
        places = grid.Places(cell).outline(home, home)
        places.group = {}
        for g in members:
            if g not in places.cell:
                self.notes.append('layout/board.txt: "%s" is not there, it got a cell' % g.lstrip("~"))
                grid.add(places, g, None, home[g], [(l.a, l.b) for l in links], {}, dict(home))
        places.group = {}                            # an area with one card is that card, it needs no box
        self.notes += ["layout/board.txt: " + x for x in grid.split(places, {}, home, self.area_name, "cards")]
        places.area = {a: r for a, r in places.area.items() if "~" + a not in members or sum(h == a for h in home.values()) > 1}

        def shape(g, most):
            columns = -(-len(members[g]) // most)
            return columns, -(-len(members[g]) // columns)

        def drawing(most):
            """The Board when a card has at most this many services on top of each other, and its size on a screen."""
            def box(g):
                columns, rows = shape(g, most)
                many = "" if g in self.titles else self.many.get(home[g], "")
                wide = max(columns * ROW_W + 12, text_width(self.titles.get(g, self.area_name[home[g]]), 13) + 28 + (mono_width(many) + 8) * bool(many))
                return wide, wide, CARD_HEAD + ROW * rows + 6, 0
            out = render(places, copy.deepcopy(links), box, {}, self.area_name, look=lines.Cards, many=self.many)
            return min(1.2, SCREEN[0] / out["size"][0], SCREEN[1] / out["size"][1]), most, out
        _, most, out = max((drawing(n) for n in (3, 4, 5, 6, 7, 8)), key=lambda d: d[:2])
        out["rows"] = {}
        for g, ids in members.items():
            b, (_, rows) = out["nodes"][g], shape(g, most)
            for i, s in enumerate(sorted(ids, key=lambda s: (self.base.cell[s][1], self.base.cell[s][0]))):
                out["rows"][s] = {"x": round(b["x"] - b["w"] / 2 + 6 + i // rows * ROW_W, 1), "y": b["y"] + CARD_HEAD + i % rows * ROW,
                                  "w": ROW_W, "h": ROW, "in": g, "name": cut_text(self.service[s]["name"], ROW_W - 52),
                                  "role": cut_text(self.service[s].get("role", ""), ROW_W - 44, 10.5)}
        return out

    def metro(self):
        """Every flow as a line of its own colour through its services."""
        m, links, stops = self.m, [], {}
        find = {(x["from"], x["to"], x["name"]): i for i, x in enumerate(m.apis)}
        for n, f in enumerate(m.flows):
            used = sorted({find[(s["from"], s["to"], s["api"])] for s in f["steps"]})
            for l in merge([m.apis[i] for i in used]):   # what is live and what is not never share a line
                l.apis, l.rank, l.net, l.flow = [used[i] for i in l.apis], 1, ("flow", n, l.style), n
                links.append(l)
                stops.update({l.a: 0, l.b: 0})
        cell, _ = self.layout("metro", stops, lambda: grid.squeeze({s: self.base.cell[s] for s in stops}))
        places = grid.Places(cell).outline(self.group_of, self.area_of)
        for s in stops:
            if s not in places.cell:
                grid.add(places, s, None, self.area_of[s], [(l.a, l.b) for l in links], {}, dict(self.area_of))
        places.group = {}
        sides = {}

        def box(s):
            most = max((len(x) for (at, _), x in sides.items() if at == s), default=1)
            return CELL, STATION, max(STATION, 20 + TRACK * (most - 1) + 10 * (most > 1)), 6 + LINE * len(self.names[s])
        router = lines.Router(places.cols, places.rows, places.cell)
        router.route(links)
        for l in links:                              # a stop is as high as the lines that come in at one side
            for s, (p, q) in ((l.a, l.path[:2]), (l.b, l.path[:-3:-1])):
                if p[1] == q[1]:
                    sides.setdefault((s, q[0] > p[0]), set()).add(l.net)
        say, above = {}, {}
        for s in stops:                              # the name stands where no line ends, if there is such a side
            ways = {(q[0] - p[0], q[1] - p[1]) for l in links for t, p, q in ((l.a, *l.path[:2]), (l.b, *l.path[:-3:-1])) if t == s}
            c, r = places.cell[s]
            beside = (1, 0) not in ways and ((c + 1, r) not in places.cell.values() or max(map(text_width, self.names[s])) < 92)
            say[s] = "under" if (0, 1) not in ways else "over" if (0, -1) not in ways else "right" if beside else "under"
            if say[s] == "over":                     # room for the name, under the title of the area
                above[r] = max(above.get(r, 0), LINE * len(self.names[s]) - 2)
        out = render(places, links, box, {}, self.area_name, look=lines.Metro, many=self.many, above=above)
        for s, b in out["nodes"].items():
            b["say"] = say[s]
        out["left"] = len(m.services) - len(stops)
        return out

    def steps(self, f, apis):
        """One flow, or one proposal, on its own."""
        box, names = self.box(f.get("services", []))
        find = {(x["from"], x["to"], x["name"]): i for i, x in enumerate(apis)}
        pairs = [(s["from"], s["to"]) for s in f["steps"]]
        there = {s for p in pairs for s in p}
        cell, _ = self.layout("flow-" + f["id"], there, lambda: grid.steps(pairs))
        places = grid.Places(cell)
        for s in sorted(there - set(cell)):
            grid.add(places, s, None, None, pairs, {}, {})
        used = sorted({find[(s["from"], s["to"], s["api"])] for s in f["steps"]})
        links = merge([apis[i] for i in used])
        for l in links:
            l.apis, l.rank = [used[i] for i in l.apis], 1
            if all(i >= len(self.m.apis) for i in l.apis):
                l.style = "new"
        return dict(render(places, links, box, {}, {}, alone=True, look=lines.Roomy), names=names)

    def proposal(self, p, base, links):
        """Today's map with what the proposal adds."""
        extra = merge(p.get("apis", []))
        box, names = self.box(p.get("services", []))
        places, group_of, area_of = copy.deepcopy(base), dict(self.group_of), dict(self.area_of)
        for s in p.get("services", []):
            grid.add(places, s["id"], s.get("group") or "~" + s["area"], s["area"], [(l.a, l.b) for l in extra], group_of, area_of,
                     self.m.about.get("mainPath") or [])
        for l in extra:
            l.apis, l.style, l.rank = [i + len(self.m.apis) for i in l.apis], "new", 1
        old = copy.deepcopy(links)
        now, moved = places.cell, any(places.cell[s] != spot for s, spot in base.cell.items())
        new = {(2 * now[s["id"]][0] + 1, 2 * now[s["id"]][1] + 1) for s in p.get("services", [])}
        for l in old:                                # today's lines stay as they are, unless something new is in the way
            if moved or new & set(l.path):
                l.path = []
        look = lines.Dense if len(self.m.services) > 60 else lines.Look
        return dict(render(places, old + extra, box, self.titles, self.area_name, look=look, many=self.many), names=names)

    def save(self):
        """Writes the map back when it has a service that was not in it, so that its cell stays the same."""
        path = self.folder / "layout/map.txt"
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        if any(x.startswith("layout/map.txt") and "Did you mean" in x for x in self.notes):
            self.notes.append("layout/map.txt was left as it is, because of the name that looks like a typo")
        elif self.fresh or not old:
            path.parent.mkdir(exist_ok=True)
            path.write_text(grid.write(self.base, old or grid.HEAD + grid.DRAFT), encoding="utf-8")

    def complaints(self):
        return self.notes + grid.split(self.base, self.group_of, self.area_of, dict(self.titles, **self.area_name))

    # ------------------------------------------------------------ the page

    def icons(self):
        """The picture of every service, as data. Says which are missing."""
        out, missing = {}, []
        for s in self.m.services + [s for p in self.m.proposals for s in p.get("services", [])]:
            name = s.get("icon") or "box"
            f = self.icon_file(name)
            if not f:
                missing.append((s["id"], name))
                f, name = SKILL / "assets/icons/box.svg", "box"
            s["_icon"] = name
            if name not in out:
                data = f.read_bytes()
                if f.parent == SKILL / "assets/icons":
                    data = data.replace(b"currentColor", b"#2b3650").replace(b'stroke-width="2"', b'stroke-width="1.75"')
                out[name] = "data:%s;base64,%s" % (MIME[f.suffix], base64.b64encode(data).decode())
        return out, missing

    def icon_file(self, name):
        own = [self.folder / "icons" / (icon_name(name) + ext) for ext in MIME]
        return next((f for f in own + [SKILL / "assets/icons" / (name + ".svg")] if f.exists()), None)

    def data(self, views):
        m = self.m
        icons, missing = self.icons()
        if missing:
            names = sorted({n for _, n in missing})
            m.warn("%d icons are not there yet, a plain box stands in: %s%s. Run `atlas.py icons`, or name one from assets/icons" % (
                len(names), ", ".join(names[:12]), ", ..." if len(names) > 12 else ""))

        def clean(x):
            return {k: v for k, v in x.items() if k == "_icon" or not k.startswith("_")}
        areas = [{"id": a["id"], "name": a.get("name", a["id"]), "text": a.get("text", ""),
                  "color": a.get("color") or model.COLORS[n % len(model.COLORS)], "many": a.get("many", ""),
                  "groups": [clean(g) for g in a.get("groups", [])]} for n, a in enumerate(m.areas)]
        return {"title": m.about.get("title", "Atlas"), "text": m.about.get("text", ""), "repos": m.about.get("repos", {}), "home": m.about.get("home", ""), "back": m.about.get("back"),
                "date": datetime.date.today().isoformat(), "areas": areas,
                "mainPath": m.about.get("mainPath", []), "quiet": sorted(self.quiet), "names": self.names,
                "services": {s["id"]: clean(s) for s in m.services}, "apis": [clean(x) for x in m.apis],
                "flows": [clean(f) for f in m.flows], "missions": [clean(f) for f in m.missions],
                "proposals": [clean(f) for f in m.proposals], "views": views, "icons": icons}

    def page(self, data):
        a = SKILL / "assets"
        text = (a / "page.html").read_text(encoding="utf-8")
        blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        fonts = {n: base64.b64encode((a / "fonts" / f).read_bytes()).decode()
                 for n, f in (("SANS", "NunitoSans.woff2"), ("MONO", "DMMono-400.woff2"), ("MONO5", "DMMono-500.woff2"))}
        css = (a / "page.css").read_text(encoding="utf-8")
        for n, v in fonts.items():
            css = css.replace("%%" + n + "%%", v)
        logo = "data:image/svg+xml;base64," + base64.b64encode((a / "logo.svg").read_bytes()).decode()
        parts = {"TITLE": html.escape(data["title"]), "TEXT": html.escape(data["text"]), "LOGO": logo, "CSS": css, "JS": (a / "page.js").read_text(encoding="utf-8"), "DATA": blob}
        return re.sub(r"%%(TITLE|TEXT|LOGO|CSS|JS|DATA)%%", lambda x: parts[x[1]], text)      # in one pass: a value may hold such a word


def icon_name(name):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", re.sub(r"^https?://", "", name)).strip("-")


# ---------------------------------------------------------------- text for agents

def code(text):
    """A name as Markdown code: `*` and `_` in it stay as they are."""
    return "`` %s ``" % text if "`" in text else "`%s`" % text


def write_read(atlas):
    """Small text files, so that an agent can open only the services it needs."""
    m, folder = atlas.m, atlas.folder / "read"
    (folder / "services").mkdir(parents=True, exist_ok=True)
    area = {a["id"]: a.get("name", a["id"]) for a in m.areas}
    group = {g["id"]: g.get("name", g["id"]) for a in m.areas for g in a.get("groups", [])}
    out = ["# %s: index" % m.about.get("title", "Atlas"), "",
           "Built by atlas.py from the facts. Don't edit it. Open only the services on your path.", ""]
    for a in m.areas:
        mine = [s for s in m.services if s["area"] == a["id"]]
        if mine:
            out += ["## " + area[a["id"]], ""]
            out += ["- [%s](services/%s.md): %s" % (s["name"], s["id"], s.get("role") or s.get("text", "")) for s in mine]
            out.append("")
    files = {}
    for title, items in (("Flows", m.flows), ("Proposals, not built", m.proposals)):
        if items:
            out += ["## " + title, ""] + ["- [%s](flows/%s.md): %s" % (f["title"], f["id"], f.get("question", "")) for f in items] + [""]
        for f in items:
            t = ["# " + f["title"], "", f.get("question", ""), "", f.get("text", ""), ""]
            t += ["%d. %s(%s > %s, %s) %s" % (n, "**%s** " % s["title"] if s.get("title") else "", s["from"], s["to"], code(s["api"]), s.get("text", ""))
                  for n, s in enumerate(f["steps"], 1)]
            t += ["", *("- New: %s. %s" % (s["id"], s.get("text", "")) for s in f.get("services", [])),
                  *("- %s: %s" % (c["service"], c["job"]) for c in f.get("changes", []))]
            files["flows/%s.md" % f["id"]] = re.sub(r"\n{3,}", "\n\n", "\n".join(t)).rstrip() + "\n"
    files["index.md"] = "\n".join(out).rstrip() + "\n"
    for s in m.services:
        t = ["# " + s["name"], "", s.get("text", ""), "",
             "- Where: " + " / ".join(x for x in (area[s["area"]], group.get(s.get("group"))) if x)]
        for k in ("repo", "runs"):
            if s.get(k):
                t.append("- %s: %s" % (k.capitalize(), s[k] if isinstance(s[k], str) else json.dumps(s[k])))
        for k in ("owners", "people", "aliases", "proof"):
            if s.get(k):
                t.append("- %s: %s" % (k.capitalize(), ", ".join(s[k])))
        for title, end, other, word in (("Gets", "to", "from", "from"), ("Sends", "from", "to", "to")):
            some = [x for x in m.apis if x[end] == s["id"]]
            if some:
                t += ["", "## " + title, ""]
            for x in some:
                t.append("- %s (%s) %s [%s](%s.md), %s. %s" % (
                    code(x["name"]), x["kind"], word, x[other], x[other], x["status"], " ".join(filter(None, (x.get("text"), x.get("note"), "%s comes and takes it." % x["to"] if x.get("pulled") else "")))))
                if x.get("proof"):
                    t.append("  - Proof: " + ", ".join("`%s`" % p for p in x["proof"]))
                for e in x.get("example", []):
                    body = e.get("body", "")
                    t.append("  - Example, %s: %s %s" % (e.get("title", "message"), code(e["line"]) if e.get("line") else "",
                                                          body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)))
        files["services/%s.md" % s["id"]] = "\n".join(t).rstrip() + "\n"
    (folder / "flows").mkdir(exist_ok=True)
    for old in folder.glob("*/*.md"):
        if "%s/%s" % (old.parent.name, old.name) not in files:
            old.unlink()
    files["here.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>\n'      # tells the page that this folder is next to it
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")


# ---------------------------------------------------------------- commands

def report(m, limit=25):
    for e in m.errors:
        print("error: " + e)
    for w in m.warnings[:limit]:
        print("warn:  " + w)
    if len(m.warnings) > limit:
        print("warn:  … and %d more" % (len(m.warnings) - limit))


def loaded(folder):
    """The atlas, or the reasons why not."""
    if not (Path(folder) / "atlas.json").exists():
        sys.exit("there is no atlas in %s (no atlas.json): nothing done. Start one with: atlas.py init %s" % (Path(folder).resolve(), folder))
    atlas = Atlas(folder)
    if atlas.m.errors:
        report(atlas.m)
        sys.exit("%d errors, nothing done" % len(atlas.m.errors))
    return atlas


def drawn(folder):
    """The atlas and its views."""
    atlas = loaded(folder)
    if not atlas.m.services:
        sys.exit("no services yet: add files to %s/facts" % folder)
    return atlas, atlas.draw()


def cmd_build(args):
    atlas, views = drawn(args.dir)
    m = atlas.m
    page = atlas.page(atlas.data(views))
    (atlas.folder / "index.html").write_text(page, encoding="utf-8")
    atlas.save()
    write_read(atlas)
    report(m)
    if "map" in atlas.drafts:
        print("map:   layout/map.txt is only a list so far. Arrange it (see references/layout.md), delete its line about that, then build again")
    elif atlas.fresh:
        print("map:   new in layout/map.txt: %s. Look if they stand well" % ", ".join(atlas.fresh))
    if "board" in atlas.drafts:
        print("map:   the Board is a draft. Write layout/board.txt, a grid of these: %s" % " ".join(g.lstrip("~") for g in atlas.members))
    for x in atlas.complaints():
        print("map:   " + x)
    if atlas.quiet:
        print("quiet: most lines of %s show only when pointed at" % ", ".join(sorted(atlas.quiet)))
    print("%s: %d services, %d APIs (%d with proof, %d with an example), %d flows. %s (%d KB)" % (
        m.about.get("title", "Atlas"), len(m.services), len(m.apis), sum(bool(x.get("proof")) for x in m.apis),
        sum(bool(x.get("example")) for x in m.apis), len(m.flows), atlas.folder / "index.html", len(page.encode()) // 1024))
    if args.open:
        webbrowser.open((atlas.folder / "index.html").as_uri() + ("#" + args.view if args.view else ""))


def cmd_hints(args):
    atlas, views = drawn(args.dir)
    links = [(l.a, l.b, l.both) for l in atlas.links if l.rank < 3]
    for x in atlas.complaints() + grid.hints(atlas.base, links, atlas.m.about.get("mainPath") or [], views["map"]["size"]):
        print(x)


def cmd_init(args):
    folder = Path(args.dir)
    if (folder / "atlas.json").exists():
        sys.exit("%s already has an atlas" % folder)
    for d in ("facts", "flows", "missions", "proposals", "icons", "layout"):
        (folder / d).mkdir(parents=True, exist_ok=True)
    about = {"title": args.title or "Atlas", "text": "", "repos": {}, "mainPath": [], "areas": [
        {"id": "clients", "name": "Clients", "color": "orange", "groups": []},
        {"id": "platform", "name": "Platform", "color": "blue", "groups": []},
        {"id": "stores", "name": "Data stores", "color": "green", "groups": []},
        {"id": "vendors", "name": "Third parties", "color": "purple", "groups": []}]}
    (folder / "atlas.json").write_text(json.dumps(about, indent=2) + "\n", encoding="utf-8")
    (folder / ".gitignore").write_text("shots/\n", encoding="utf-8")
    print("made %s. Next: edit atlas.json, then add one file per repo to facts/" % folder)


def cmd_icons(args):
    atlas = loaded(args.dir)
    specs = {}
    for s in atlas.m.services + [s for p in atlas.m.proposals for s in p.get("services", [])]:
        name = s.get("icon")
        if name and not atlas.icon_file(name):
            specs[icon_name(name)] = "%s%s%s" % (icon_name(name), "=" if name.startswith("http") else ":", name)
    if not specs:
        print("every icon is there")
        return
    sys.exit(subprocess.run([sys.executable, str(SKILL / "scripts/fetch_icons.py"), str(atlas.folder / "icons"), *specs.values()]).returncode)


def cmd_stale(args):
    import stale
    sys.exit(stale.main(loaded(args.dir).m, Path(args.repos)))


def cmd_proof(args):
    import stale
    stale.show(loaded(args.dir).m, Path(args.repos), args.id)


def cmd_scan(args):
    import scan
    scan.main(args.repo, 10 ** 6 if args.all else 40)


def cmd_shot(args):
    import shot
    sys.exit(shot.main(Path(args.dir).resolve(), args.view, args.size, args.dark, args.detail))


def main():
    for stream in (sys.stdout, sys.stderr):          # code and names can have letters that the terminal doesn't know
        stream.reconfigure(errors="backslashreplace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("init")
    c.add_argument("dir")
    c.add_argument("--title")
    for name in ("build", "hints", "icons"):
        c = sub.add_parser(name)
        c.add_argument("dir")
        if name == "build":
            c.add_argument("--open", action="store_true")
            c.add_argument("--view", default="", help="open at a view, such as flow-checkout")
    c = sub.add_parser("shot")
    c.add_argument("dir")
    c.add_argument("view", nargs="*", default=["map"], help="what comes after # in the address, such as board or flow-checkout")
    c.add_argument("--size", default="1600x900")
    c.add_argument("--dark", action="store_true")
    c.add_argument("--detail", default="detailed", choices=["clean", "calm", "detailed", "full"], help="how much it shows. A reader begins with calm")
    c = sub.add_parser("scan")
    c.add_argument("repo", nargs="+")
    c.add_argument("--all", action="store_true", help="no limit of 40 lines a section")
    for name in ("stale", "proof"):
        c = sub.add_parser(name)
        c.add_argument("dir")
        c.add_argument("--repos", required=True, help="the folder that holds a clone of each repo")
    c.add_argument("id", nargs="*", help="only what touches these services")
    args, more = p.parse_known_args()
    if more:                                         # older Pythons don't take names after an option
        if args.cmd not in ("proof", "shot") or any(x.startswith("-") for x in more):
            p.error("unknown: %s" % " ".join(more))
        name = "id" if args.cmd == "proof" else "view"
        setattr(args, name, ([] if getattr(args, name) == ["map"] else getattr(args, name)) + more)
    {"init": cmd_init, "build": cmd_build, "hints": cmd_hints, "shot": cmd_shot, "icons": cmd_icons,
     "scan": cmd_scan, "stale": cmd_stale, "proof": cmd_proof}[args.cmd](args)


if __name__ == "__main__":
    main()
