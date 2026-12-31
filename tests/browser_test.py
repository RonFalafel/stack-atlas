"""Clicks through the page of an atlas in a real browser.

    uv run --with playwright python tests/browser_test.py [DIR] [--browser chromium|firefox|webkit]

Without DIR it builds the made-up marketplace with 100 services. Chromium means the installed Chrome when there is one."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "skills/stack-atlas/scripts/atlas.py"


def build():
    sys.path.insert(0, str(ROOT / "tests/data"))
    import market
    folder = Path(tempfile.mkdtemp()) / "market"
    market.write(folder)
    subprocess.run([sys.executable, str(ATLAS), "build", str(folder)], check=True, capture_output=True)
    return folder


def corners():
    """A small atlas with what the others don't have: a planned API inside a card, a service without a role, an area that exists many times, two ideas for one place."""
    folder = Path(tempfile.mkdtemp()) / "corners"
    api = lambda a, b, **more: dict({"from": a, "to": b, "kind": "http", "name": "GET /" + b, "carries": b, "proof": ["r/a.go:1@abc1234"]}, **more)  # noqa: E731
    idea = lambda n: {"title": "Idea " + n, "services": [{"id": "new", "name": n + "-store", "group": "one", "text": "t"}], "apis": [api("a", "new")], "steps": [{"from": "a", "to": "new"}]}  # noqa: E731
    files = {"atlas.json": {"title": "Corners", "areas": [{"id": "shops", "name": "Shops", "many": "one per street"}, {"id": "office", "name": "Office", "groups": [{"id": "one", "name": "One"}, {"id": "two", "name": "Two"}]}]},
             "facts/a.json": {"services": [{"id": "till", "area": "shops", "text": "t"}, *({"id": i, "group": "one", "text": "t"} for i in "abc"), {"id": "d", "group": "two", "role": "keeps things", "text": "t"}],
                              "apis": [api("till", "a"), api("a", "b", status="planned"), api("a", "c", pulled=True), api("c", "d"), api("d", "c", status="planned")]},
             "flows/f.json": {"title": "F", "steps": [{"from": "till", "to": "a"}, {"from": "a", "to": "c"}, {"from": "c", "to": "d"}, {"from": "d", "to": "c"}]},
             "proposals/red.json": idea("red"), "proposals/blue.json": idea("blue")}
    for name, body in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(json.dumps(body), encoding="utf-8")
    (folder / "layout").mkdir()
    (folder / "layout/map.txt").write_text("till a c d\n. b . .\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ATLAS), "build", str(folder)], check=True, capture_output=True)
    return folder


def leave(page):
    """To an empty page, so that the next address loads the atlas again. Firefox sometimes stops the first try."""
    for last in (False, False, True):
        try:
            return page.goto("about:blank")
        except Error:
            if last:
                raise
            page.wait_for_timeout(200)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("dir", nargs="?", type=Path)
    args.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = args.parse_args()
    folder = args.dir.resolve() if args.dir else build()
    url, fails, done = (folder / "index.html").as_uri(), [], 0
    with sync_playwright() as p:
        try:
            browser = getattr(p, args.browser).launch(**({"channel": "chrome"} if args.browser == "chromium" else {}))
        except Exception:
            browser = getattr(p, args.browser).launch()
        problems = []

        def fresh(w=1440, h=810, **more):
            page = browser.new_page(viewport={"width": w, "height": h}, **{"reduced_motion": "reduce", **more})
            page.set_default_timeout(8000)
            page.set_default_navigation_timeout(30000)
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("console", lambda m: m.type == "error" and problems.append(m.text))
            page.on("request", lambda r: None if r.url.startswith(("file:", "data:", "about:")) else problems.append("asks for " + r.url))
            return page

        def check(name, ok):
            nonlocal done
            done += 1
            if not ok:
                fails.append(name)
                print("FAIL " + name)
        page = fresh()
        page.goto(url)
        d = page.evaluate("""({views: Object.keys(D.views), services: Object.keys(D.services), flows: D.flows.map(f => [f.id, f.steps.length]), proposals: D.proposals.map(f => [f.id, f.steps.length]),
            missions: D.missions.map(m => m.id), main: D.mainPath, status: [...new Set(D.apis.map(x => x.status))]})""")
        address = lambda: page.evaluate("decodeURIComponent(location.hash)")  # noqa: E731
        shown = lambda sel: page.locator(sel).first.is_visible()  # noqa: E731
        styles = [s for s in ("map", "board", "metro") if s in d["views"]]
        word = {"map": "main", "board": "board", "metro": "metro"}

        def open_(where, on=page):
            leave(on)
            on.goto(url + ("#" + where if where else ""))

        def wheel(x, y, by):
            """Turns the wheel, and waits until the page has heard it: a slow browser needs a moment."""
            page.mouse.move(x, y)
            page.evaluate("window.turned = false; addEventListener('wheel', () => { turned = true; }, {once: true})")
            page.mouse.wheel(0, by)
            page.wait_for_function("turned")
        inside = """() => { const s = document.getElementById('stage').getBoundingClientRect();
            return [...document.querySelectorAll('.node .tile, .area')].every(n => { const r = n.getBoundingClientRect(); return r.left >= s.left - 1 && r.right <= s.right + 1 && r.top >= s.top - 1 && r.bottom <= s.bottom + 1; }); }"""
        # the legend covers nothing: no box, no name, no line
        clear = """() => { const e = document.getElementById('legend'); if (getComputedStyle(e).display === 'none') return ''; const l = e.getBoundingClientRect(), hit = (r) => r.left < l.right && r.right > l.left && r.top < l.bottom && r.bottom > l.top;
            for (const n of document.querySelectorAll('.node .tile, .node text, .area')) if (hit(n.getBoundingClientRect())) return n.textContent || n.className.baseVal;
            for (const p of document.querySelectorAll('.link:not(.off) .line')) { const m = p.getScreenCTM(); for (let i = 0, n = p.getTotalLength(); i <= n; i += 4) { const q = p.getPointAtLength(i).matrixTransform(m); if (hit({left: q.x, right: q.x, top: q.y, bottom: q.y})) return 'a line'; } }
            return ''; }"""

        # the three styles
        check("opens on the main path, with every service", page.evaluate("view") == "map" and page.locator(".node").count() == len(d["services"]))
        for s in styles:
            open_(word[s])
            check("%s opens by its address" % s, page.evaluate("view") == s and (s == "map" or address() == "#" + s))
            check("the whole %s is on the screen" % s, page.evaluate(inside))
            wide = page.evaluate("""() => [...document.querySelectorAll('.title')].filter(e => { const [x, , w] = e.dataset.area ? V().areas[e.dataset.area] : V().groups[e.dataset.group], b = e.getBBox(); return b.x + b.width > x + w + 1; }).map(e => e.textContent)""")
            check("every title fits its box in %s: %s" % (s, wide), not wide)
            covered = page.evaluate(clear)
            check("the legend covers nothing in %s: %s" % (s, covered), not covered)
        if "board" in styles:
            open_("board")
            check("the Board lists every service", page.locator(".node.row").count() == len(d["services"]))
            page.locator(".node.box").first.click(position={"x": 20, "y": 14})
            check("a card opens its group", shown("#card .pick") and address().startswith("#board--group-"))
        if "metro" in styles:
            open_("metro")
            check("the Metro lists every flow", page.locator("#legend [data-flow]").count() == len(d["flows"]) and page.locator(".start").count() == len(d["flows"]))
            page.locator("#legend [data-flow]").first.click()
            check("and opens one on the Metro", page.evaluate("view") == "metro" and shown("#player"))

        # every service, in every style: its card, its lines, its tags
        for s in styles:
            open_(word[s])
            bad = page.evaluate("""() => { const bad = []; for (const id of Object.keys(D.services)) { if (!spot(id)) continue; pickService(id);
                const n = D.apis.filter(x => x.from === id || x.to === id), cards = document.querySelectorAll('#card details.api').length, near = new Set(n.map(x => x.from === id ? x.to : x.from));
                const lines = V().lines.filter(l => inLine(l, id)).length, lit = document.querySelectorAll('.link.lit[data-line]').length, tags = document.querySelectorAll('#tags span').length;
                const seen = [...document.querySelectorAll('.link.lit')].every(e => getComputedStyle(e).display !== 'none');
                const all = view === 'metro' ? tags <= near.size : tags === near.size;
                if (cards !== n.length || lit !== lines || !all || !seen || !els.node[id].classList.contains('sel')) bad.push([id, cards, n.length, lit, lines, tags, near.size]); } clear(); return bad; }""")
            check("%s: each service lights its lines and lists its APIs: %s" % (s, bad[:3]), not bad)
            bad = page.evaluate("() => { const bad = []; V().lines.forEach((l, i) => { pickLine(i); if (document.querySelectorAll('#card .api').length !== l.apis.length) bad.push(i); }); clear(); return bad; }")
            check("%s: each line lists its APIs: %s" % (s, bad[:5]), not bad)

        # a group, an area, a list: the card stands next to its services, not on them. Labels cover no service and no other label
        apart = """(a, b) => { const p = a.getBoundingClientRect(), q = b.getBoundingClientRect(); return p.right <= q.left + 1 || q.right <= p.left + 1 || p.bottom <= q.top + 1 || q.bottom <= p.top + 1; }"""
        for s in styles[:2]:
            open_(word[s])
            bad = page.evaluate("""() => { const apart = %s, bad = [], card = document.getElementById('card'); const look = (what, ids) => { for (const id of ids) if (els.node[id] && !apart(els.node[id].querySelector('.tile'), card)) { bad.push(what); return; } };
                for (const id of Object.keys(GROUP)) if (!id.startsWith('~') && GROUP_OF[id]) { fit(); pickGroup(id); look(id, GROUP_OF[id]); clear(); }
                for (const id of Object.keys(AREA)) { fit(); pickArea(id); look(id, Object.values(D.services).filter(x => x.area === id).map(x => x.id)); clear(); }
                return bad; }""" % apart)
            check("%s: the card covers nothing it describes: %s" % (s, bad[:5]), not bad)
        open_("main")
        bad = page.evaluate("""() => { const apart = %s, bad = []; for (const id of Object.keys(D.services)) { lightService(id);
            const tags = [...document.querySelectorAll('#tags span')], tiles = [...document.querySelectorAll('.node.lit .tile')];
            if (tags.some((t, i) => tags.some((u, j) => j > i && !apart(t, u)) || tiles.some(n => !apart(t, n)))) bad.push(id); } relight(); return bad; }""" % apart)
        check("no label covers another one: %d of %d services, %s" % (len(bad), len(d["services"]), bad[:6]), len(bad) <= len(d["services"]) * 0.02)

        # with the keyboard alone
        inside_of = lambda sel: page.evaluate("(q) => !!document.activeElement.closest(q)", sel)  # noqa: E731
        open_("")
        page.keyboard.press("Tab")
        check("the first Tab is in the top bar", inside_of("header"))
        page.keyboard.press("/")
        page.keyboard.type(d["services"][0][:5])
        page.keyboard.press("Enter")
        page.keyboard.press("Tab")
        check("after a search, Tab goes into the card or the bar", inside_of("#card") or inside_of("#player"))
        open_("")
        page.locator(".node").first.focus()
        page.keyboard.press("Enter")
        check("Enter opens a service, and the card has the focus", inside_of("#card"))
        page.keyboard.press("Escape")
        check("Esc gives the focus back to the service", inside_of(".node"))
        if d["flows"]:
            page.locator('[data-menu="Flows"]').focus()
            page.keyboard.press("Enter")
            check("a menu opened with Enter has the focus", inside_of("#menu"))
            page.keyboard.press("Escape")
            check("and gives it back", inside_of('[data-menu="Flows"]'))
            page.keyboard.press("Enter")
            page.keyboard.press("Enter")
            check("the bar of a flow gets the focus", inside_of("#player") and shown("#player"))
            page.keyboard.press("Tab")
            page.keyboard.press("Enter")
            page.keyboard.press("Enter")
            check("the next button keeps it", page.evaluate("flow.step") == 2 and inside_of('[data-go="1"]'))
            page.evaluate("pickService(flow.f.steps[1].from)")
            check("a service chosen in a flow is shown without the numbers of the flow", page.evaluate("getComputedStyle($('steps')).display") == "none")
            page.keyboard.press("Escape")
            check("and Esc goes back to the step", shown(".step.now") and page.evaluate("flow.step") == 2)
        if "metro" in styles:
            open_("metro")
            other = page.evaluate("Object.keys(D.services).find(id => !D.views.metro.nodes[id])")
            if other:
                page.evaluate("pickService(%r)" % other)
                check("a service that is not on the Metro says so", "Metro" in page.locator("#card .hint").first.inner_text())
                page.keyboard.press("Escape")
                check("and closing it goes back to the Metro", page.evaluate("view") == "metro")

        open_("")
        one = d["main"][len(d["main"]) // 2] if d["main"] else d["services"][0]
        page.locator('.node[data-svc="%s"]' % one).click()
        check("a click opens the card", shown("#card") and address() == "#svc-" + one)
        check("the chosen service is beside the card", page.evaluate("""(id) => { const r = els.node[id].querySelector('.tile').getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(), c = document.getElementById('card').getBoundingClientRect(); return r.left >= s.left && r.right <= c.left && r.top >= s.top && r.bottom <= s.bottom; }""", one))
        page.keyboard.press("Escape")
        check("Esc closes it", not shown("#card") and address() == "#map")
        spot_ = page.evaluate("""() => { const p = document.querySelector('.link.r0 .hit') || document.querySelector('.link .hit'), q = p.getPointAtLength(p.getTotalLength() / 2).matrixTransform(p.getScreenCTM()); return [q.x, q.y]; }""")
        page.mouse.click(*spot_)
        check("clicking a line lists what it carries", shown("#card .api") and address().startswith("#line-"))
        page.keyboard.press("Escape")

        # search
        page.keyboard.press("/")
        page.keyboard.type(one[:6])
        check("search finds it", page.locator("#hits .pick").count() > 0)
        page.keyboard.press("Enter")
        check("Enter takes the first hit", shown("#card") or shown("#player"))
        page.keyboard.press("Escape")
        page.keyboard.press("Escape")
        page.locator("#q").fill("zzzz nothing")
        check("search says when there is nothing", "Nothing here" in page.locator("#hits").inner_text())
        page.keyboard.press("Escape")

        # flows and proposals: every step is on the screen, in every style and on its own
        step_ok = """(k) => { const s = document.querySelector('.step.now'), t = document.getElementById('stage').getBoundingClientRect(), f = flow.f.steps[k - 1]; if (!s || s.dataset.step !== String(k)) return 'no step';
            for (const e of [s, els.node[f.from], els.node[f.to]]) { const r = (e.querySelector('.tile') || e).getBoundingClientRect(); if (r.left < t.left - 1 || r.right > t.right + 1 || r.top < t.top - 1 || r.bottom > t.bottom + 1) return 'off the screen'; }
            const say = [...document.querySelectorAll('#tags .saying')].find(e => e.style.visibility !== 'hidden')?.getBoundingClientRect(), hit = (r) => r.left < say.right - 2 && r.right > say.left + 2 && r.top < say.bottom - 3 && r.bottom > say.top + 3;
            if (say) for (const id of new Set(flow.f.steps.flatMap(x => [x.from, x.to]))) for (const e of els.node[id].querySelectorAll('.tile, text')) if (view !== 'board' && hit(e.getBoundingClientRect())) return 'its label covers ' + id;
            return document.querySelector('#player [aria-current="step"]')?.dataset.step === String(k) && document.querySelector('#player .said b').textContent.startsWith(k + '.') ? '' : 'not in the bar'; }"""
        ways = [("flow", i, n, w) for i, n in d["flows"] for w in ["own"] + styles] + [("proposal", i, n, w) for i, n in d["proposals"] for w in ("own", "map")]
        for kind, i, n, where in ways:
            open_("%s-%s--own" % (kind, i) if where == "own" else ("%s--" % word[where] if where != "map" else "") + "%s-%s--map" % (kind, i))
            check("%s %s %s opens, with one legend" % (kind, i, where), shown("#player") and page.locator(".step").count() == n and not shown("#legend"))
            for step in range(1, n + 1):
                page.keyboard.press("ArrowRight")
                ok = page.evaluate(step_ok, step)
                check("%s %s %s step %d %s" % (kind, i, where, step, ok), not ok)
            check("%s %s: the address holds the step" % (kind, i), address().endswith("--%s--%d" % ("own" if where == "own" else "map", n)))
            page.keyboard.press("Escape")
            check("Esc closes the %s" % kind, not shown("#player"))
        if d["flows"]:
            open_("")
            page.locator('[data-menu="Flows"]').click()
            page.locator("#menu button").first.click()
            check("a flow opens on the map", shown("#player") and page.evaluate("view") == "map" and "Flow: " in page.locator("#crumb").inner_text())
            wide = page.evaluate("document.getElementById('player').getBoundingClientRect().width / innerWidth")
            check("the bar is as wide as the page", wide > 0.99)
            page.locator("[data-play]").click()
            page.wait_for_timeout(100)
            check("play starts at step 1", page.locator(".step.now").count() == 1 and page.locator("[data-play]").get_attribute("aria-label") == "Pause")
            page.locator("[data-play]").click()
            page.locator("[data-about]").click()
            check("About lists the steps", page.locator("#card [data-step]").count() == d["flows"][0][1])
            page.locator('[data-where="own"]').click()
            check("on its own", page.evaluate("view").startswith("flow:"))
            page.locator("[data-end]").click()
            check("Close goes back to the map", page.evaluate("view") == "map" and not shown("#player"))
        for m in d["missions"]:
            open_("mission-" + m)
            check("mission %s lights its services" % m, page.locator(".node.lit").count() > 0)
        for s, kind in (("dashed", ("dev", "off", "planned")), ("dotted", ("unknown",))):
            open_("status-" + s)
            check("the list of %s APIs" % s, (page.locator("#card .api").count() > 0) == bool(set(kind) & set(d["status"])))

        # a step at the edge of the map does not leave half of the screen empty
        for f, steps in d["flows"][:3]:
            open_("flow-%s--map--1" % f)
            for n in range(1, steps + 1):
                page.evaluate("goStep(%d)" % n)
                empty = page.evaluate("""(() => { const { w, h } = room(), [W, H] = V().size.map((x) => x * box.k), gap = (at, screen, map) => (map <= screen ? 0 : Math.max(at, screen - at - map));
                    return Math.max(gap(box.x, w, W), gap(box.y, h, H)); })()""")
                if empty > 31:
                    break
            check("step %d of %s keeps the map on the screen: %d px empty" % (n, f, empty), empty <= 31)

        # the labels around a service: as wide as their text, and off the titles
        busy_first = page.evaluate("Object.keys(D.services).sort((a, b) => D.apis.filter(x => x.from === b || x.to === b).length - D.apis.filter(x => x.from === a || x.to === a).length).slice(0, 12)")
        open_("")
        seen, over, loose = 0, [], []
        for i in busy_first:
            page.evaluate("pickService(%r)" % i)
            for text, hits, spare in page.evaluate("""[...$('tags').children].map((e) => {
                    const r = e.getBoundingClientRect(), range = document.createRange(), cut = (b) => Math.max(0, Math.min(r.right, b.right) - Math.max(r.left, b.left)) * Math.max(0, Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top));
                    range.selectNodeContents(e);
                    return [e.textContent, [...world.querySelectorAll('.title')].reduce((sum, t) => sum + cut(t.getBoundingClientRect()), 0) / (r.width * r.height), r.width - Math.max(...[...range.getClientRects()].map((x) => x.width))];
                })"""):
                seen += 1
                over += [(i, text)] if hits > 0.1 else []
                loose += [(i, text)] if spare > 16 else []
        check("%d of %d labels cover a title: %s" % (len(over), seen, over[:3]), len(over) <= seen * 0.05)
        check("a label is as wide as its text: %s" % loose[:3], not loose)

        # orange says new, so no flow and no area may look like it
        orange = page.evaluate("""() => {
            const paint = document.createElement('canvas').getContext('2d'), out = [];
            const hsv = name => { paint.fillStyle = getComputedStyle(document.documentElement).getPropertyValue(name).trim(); const [r, g, b] = [1, 3, 5].map(i => parseInt(paint.fillStyle.slice(i, i + 2), 16) / 255), v = Math.max(r, g, b), d = v - Math.min(r, g, b);
                return [(d ? v === r ? (g - b) / d : v === g ? 2 + (b - r) / d : 4 + (r - g) / d : 0) * 60, v && d / v, v]; };
            const names = [...Array(10).keys()].map(n => '--f' + n).concat(D.areas.flatMap(a => [a, ...a.groups]).filter(x => x.color).map(x => '--' + x.color)), was = document.documentElement.dataset.theme;
            for (const theme of ['light', 'dark']) { document.documentElement.dataset.theme = theme; const [fresh] = hsv('--fresh');
                for (const n of names) { const [h, s, v] = hsv(n); if (Math.abs(h - fresh) < 14 && s > .5 && v > .6) out.push(theme + n); } }
            document.documentElement.dataset.theme = was; return out; }""")
        check("only what is new is orange: %s" % orange, not orange)

        # the link for Claude
        open_("")
        page.wait_for_function("folder")
        page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: async (t) => { window.copied = t; }}})")
        page.locator("#menus [data-ask]").click()
        text = page.evaluate("window.copied")
        check("the link for Claude names a file that is there", str(folder) + "/read/index.md" in text and (folder / "read/index.md").exists())
        page.evaluate("pickService(%r)" % one)
        page.locator("#card [data-ask]").click()
        text = page.evaluate("window.copied")
        check("and the one of a service too", "%s/read/services/%s.md" % (folder, one) in text and (folder / ("read/services/%s.md" % one)).exists())

        # a frame that refuses the clipboard, and two fast clicks
        open_("")
        page.wait_for_function("folder")
        page.evaluate("""() => { Object.defineProperty(navigator, 'clipboard', {value: {writeText: () => Promise.reject(new Error('no'))}});
            window.copied = ''; addEventListener('copy', (e) => { window.copied = e.clipboardData.getData('text/plain'); }); }""")
        ask = page.locator("#menus [data-ask]")
        label = ask.locator("span").text_content()
        ask.click()
        ask.click()
        page.wait_for_function("window.copied")
        check("without the clipboard the text is copied too", "/read/index.md" in page.evaluate("window.copied") and ask.locator("span").text_content() == "Copied" and page.evaluate("getSelection().isCollapsed"))
        page.wait_for_timeout(2300)
        check("two clicks don't leave the button on Copied", ask.locator("span").text_content() == label != "Copied")

        # settings
        open_("")
        page.locator('[data-menu="Settings"]').click()
        check("three styles to choose from", page.locator(".looks button").count() == 3)
        for s in reversed(styles):
            page.locator('[data-set="style"][data-to="%s"]' % word[s]).click()
            check("the settings change the style to %s" % s, page.evaluate("view") == s)
        page.locator('[data-set="theme"][data-to="dark"]').click()
        check("dark theme", page.evaluate("document.documentElement.dataset.theme") == "dark")
        page.locator('[data-set="style"][data-to="%s"]' % word[styles[-1]]).click()
        page.reload()
        check("settings are remembered", page.evaluate("document.documentElement.dataset.theme") == "dark" and page.evaluate("view") == styles[-1])
        page.evaluate("localStorage.clear()")
        page.reload()
        page.evaluate("document.documentElement.dataset.theme = 'dark'")
        page.wait_for_timeout(30)
        check("the theme of the site around it", page.evaluate("getComputedStyle(document.body).colorScheme") == "dark" and page.evaluate("settings.theme") == "auto")
        page.evaluate("document.documentElement.dataset.theme = 'light'")

        # how much it shows: Clean, Calm, Detailed, Full
        level = lambda to: page.locator('[data-set="level"][data-to="%s"]' % to).first.click()  # noqa: E731
        lines_seen = lambda: page.evaluate("[...document.querySelectorAll('.link[data-line]')].filter(e => getComputedStyle(e).display !== 'none').length")  # noqa: E731
        asked = """() => { const bad = []; for (const id of Object.keys(D.services)) { if (!spot(id)) continue; lightService(id);
            const mine = V().lines.map((l, i) => [l, i]).filter(([l]) => inLine(l, id)); if (mine.some(([, i]) => getComputedStyle(els.line[i]).display === 'none')) bad.push(id); } relight(); return bad; }"""
        for s in styles[:2]:
            open_(word[s])
            page.locator('[data-menu="Settings"]').click()
            check("%s starts calm" % s, page.locator('[data-set="level"][aria-pressed="true"]').inner_text() == "Calm")
            seen = []
            for to in ("clean", "calm", "detailed", "full"):
                level(to)
                seen.append(lines_seen())
                bad = page.evaluate(asked)
                check("%s %s: pointing at a service shows all its lines: %s" % (s, to, bad[:4]), not bad)
                covered = page.evaluate(clear)
                check("%s %s: the legend covers nothing: %s" % (s, to, covered), not covered)
                check("%s %s: the whole map is on the screen" % (s, to), page.evaluate(inside))
            check("%s: each level shows more: %s" % (s, seen), seen == sorted(seen) and seen[0] < seen[3] and seen[3] == page.evaluate("V().lines.length"))
            check("%s: Clean has only the main path" % s, seen[0] == page.evaluate("V().lines.filter(l => !l.rank).length"))
            level("calm")
        open_("")
        page.locator('[data-menu="Settings"]').click()
        page.locator('[data-page="levels"]').click()
        rows = page.locator("#menu tbody th[scope=row]").count()
        check("the gear opens a table of %d things in four levels" % rows, rows >= 15 and page.locator("#menu input").count() == rows * 4)
        before = lines_seen()
        page.locator('[data-tick="flows"][data-at="1"]').focus()
        page.keyboard.press("Space")
        check("a tick changes the map at once, and keeps the focus", lines_seen() < before and inside_of('[data-tick="flows"][data-at="1"]'))
        page.locator('[data-tick="legend"][data-at="1"]').click()
        check("and the legend", not shown("#legend"))
        page.locator('[data-tick="legend"][data-at="0"]').click()
        check("a tick for another level changes nothing now", not shown("#legend"))
        level("clean")
        check("a level is chosen in the table too", shown("#legend"))
        level("calm")
        page.reload()
        check("the ticks are remembered", lines_seen() < before and not shown("#legend"))
        page.locator('[data-menu="Settings"]').click()
        check("the settings say that something was changed", "own changes" in page.locator(".about-level").inner_text())
        page.locator('[data-page="levels"]').click()
        page.locator("[data-reset]").click()
        check("back to the defaults", lines_seen() == before and shown("#legend") and page.locator("[data-reset]").count() == 0)
        every = page.evaluate("""() => { const seen = []; for (const key of Object.keys(USUAL)) { change('shows', {[key]: USUAL[key][1] === '1' ? '0000' : '1111'}); again();
            seen.push([key, document.querySelectorAll('.node').length]); } change('shows', {}); again(); return seen; }""")
        check("every row can be switched alone", len(every) >= rows and all(n == len(d["services"]) for _, n in every))
        page.evaluate("localStorage.setItem('stack-atlas-look', JSON.stringify({level: 'loud', shows: {flows: 'x', nothing: '1111'}}))")
        page.reload()
        check("a broken memory does no harm", page.evaluate("settings.level + JSON.stringify(settings.shows)") == "calm{}")
        page.evaluate("localStorage.setItem('stack-atlas-look', JSON.stringify({level: 'full'}))")
        open_("")
        check("Full opens with the card about the map", shown("#card") and address() == "#about")
        open_("svc-" + one)
        check("but not over what a link asks for", address() == "#svc-" + one and page.locator("#card details.api:not([open])").count() == 0)
        # a link may ask for a level, for that visit only
        now, kept = "settings.level", "JSON.parse(localStorage.getItem('stack-atlas-look')).level"
        page.evaluate("localStorage.setItem('stack-atlas-look', JSON.stringify({level: 'detailed'}))")
        leave(page)
        page.goto(url + "?level=clean#svc-" + one)
        check("a link opens the page at its level, and at its place", page.evaluate(now) == "clean" and address() == "#svc-" + one)
        page.evaluate("change('theme', 'dark')")
        check("which is not kept for the next visit", page.evaluate(now) == "clean" and page.evaluate(kept) == "detailed")
        page.evaluate("change('level', 'full')")
        check("unless the reader picks a level", page.evaluate(kept) == "full")
        for odd in ("loud", "toString", ""):
            leave(page)
            page.goto(url + "?level=" + odd)
            check("a level that does not exist changes nothing: %r" % odd, page.evaluate(now) == "full" and page.locator(".node").count() == len(d["services"]))
        back = page.evaluate("D.back")
        check("the way back is there when the atlas has one", shown("#back") == bool(back))
        if back:
            check("it says where it leads", page.locator("#back").inner_text() == back["label"] and page.locator("#back").get_attribute("href") == back["url"])
            check("the title still fits next to it", page.evaluate("(e => e.scrollWidth <= e.clientWidth)(document.getElementById('title'))"))
        page.evaluate("localStorage.clear()")

        # the card about the map
        open_("")
        page.locator("#info").click()
        text = page.locator("#card").inner_text()
        check("About tells how big it is and what the main path is", "%d service" % len(d["services"]) in text and page.locator("#card .way [data-svc]").count() == len(d["main"]))
        page.evaluate("els.node[%r].dispatchEvent(new PointerEvent('pointerover', {bubbles: true}))" % one)
        check("the map still answers while it is open", page.locator(".node.lit").count() > 0)
        page.locator("#card [data-area]").first.click()
        check("a part of the map opens from there", address().startswith("#area-"))
        page.go_back()
        check("Back goes to About", address() == "#about" and page.evaluate("sel.kind") == "about")

        # Back, and where the map stands
        box_ = lambda: page.evaluate("[box.x, box.y, box.k].map(v => Math.round(v * 100) / 100)")  # noqa: E731
        open_("")
        page.evaluate("pickService(%r)" % one)
        page.wait_for_timeout(20)
        if d["flows"]:
            i, n = d["flows"][0]
            page.evaluate("openFlow(%r)" % i)
            page.wait_for_timeout(20)
            for _ in range(n):
                page.keyboard.press("ArrowRight")
            page.go_back()
            check("Back leaves a flow in one go", address() == "#svc-" + one and not shown("#player") and shown("#card"))
            page.go_forward()
            check("Forward goes to the step where it was", address().endswith("--%d" % n) and shown(".step.now"))
            page.go_back()
        page.go_back()
        check("Back closes the card", address() == "#map" and not shown("#card"))
        ends = page.evaluate("Object.keys(D.views.map.nodes).sort((a, b) => D.views.map.nodes[b].x - D.views.map.nodes[a].x)[0]")
        zoomed = lambda: page.evaluate("{ zoomAt(500, 300, 1.2); }") or box_()  # noqa: E731
        home = zoomed()
        page.evaluate("pickService(%r)" % ends)
        moved = box_()
        page.keyboard.press("Escape")
        check("a card that moved the map puts it back", moved != home and box_() == home)
        page.evaluate("pickService(%r)" % ends)
        wheel(400, 300, -120)
        mine_ = box_()
        page.keyboard.press("Escape")
        check("but not after the reader moved it", box_() == mine_)
        if d["flows"]:
            page.evaluate("openFlow(%r)" % d["flows"][0][0])
            page.keyboard.press("Escape")
            check("a flow puts it back too", box_() == mine_)
            open_("flow-%s--map--1" % d["flows"][0][0])
            page.keyboard.press("Escape")
            check("a flow that a link opened leaves the whole map", page.evaluate(inside))

        # what goes back, and what stays, in odd orders
        def same(a, b, near=0.02):
            return all(abs(x - y) <= near * max(1, abs(y)) for x, y in zip(a, b))
        if d["flows"]:
            open_("")
            page.evaluate("openFlow(%r); goStep(1)" % d["flows"][0][0])
            wheel(600, 300, -200)
            mine_ = box_()
            page.keyboard.press("Escape")
            check("a map that the reader moved during a flow stays there", box_() == mine_ and shown("#legend"))
        open_("")
        whole_ = box_()
        page.evaluate("change('level', 'detailed'); again()")
        check("another level still shows the whole map", page.evaluate("atRest()") and page.evaluate(inside))
        home = zoomed()
        page.evaluate("change('level', 'calm'); again()")
        check("another level keeps the reader's zoom", box_() == home)
        open_("")
        page.evaluate("change('level', 'clean'); again(); pickService(%r); change('level', 'calm'); again()" % ends)
        page.keyboard.press("Escape")
        check("a card closed after a change of level leaves the whole map", same(box_(), whole_) and not page.evaluate(clear))
        for s in styles[1:]:
            open_("")
            page.evaluate("change('style', %r); setStyle(%r)" % (s, s))
            home = zoomed()
            topic = topics_ = page.evaluate("TOPICS.length ? (pickTopic(TOPICS[0]), TOPICS[0].id) : (pickApis('status-dotted', 'x', '', [0]), 'status-dotted')")
            page.wait_for_timeout(20)
            check("a topic is shown on the main map, also from %s" % s, page.evaluate("view") == "map" and address() == "#" + topic)
            page.evaluate("pickService(D.apis[0].from)")
            page.wait_for_timeout(20)
            page.go_back()
            page.wait_for_timeout(20)
            check("Back goes to it from there", address() == "#" + topic and page.evaluate("view") == "map")
            page.keyboard.press("Escape")
            check("and closing it goes back to %s, where it was" % s, page.evaluate("view") == s and same(box_(), home))
            page.evaluate("localStorage.clear()")
        if "board" in styles:
            open_("board")
            page.evaluate("pickLine(0)")
            page.wait_for_timeout(20)
            check("an arrow of the Board has an address: " + address(), address().startswith("#board--line-"))
            there = address()
            page.go_back()
            page.wait_for_timeout(20)
            check("Back closes its card", address() == "#board" and not shown("#card"))
            open_(there[1:])
            check("its address opens it again", page.evaluate("sel.kind + sel.i + view") == "line0board")
        if "metro" in styles:
            open_("metro")
            says = page.evaluate("(els.line[0].dispatchEvent(new PointerEvent('pointerover', {bubbles: true})), document.querySelectorAll('#tags .saying').length)")
            check("a line of the Metro says what it carries", says == 1)
        open_("")
        page.evaluate("change('level', 'clean'); again(); pickService(%r)" % one)
        check("Clean: a chosen service has its labels", page.locator("#tags span").count() > 0)
        page.evaluate("clear(); lightService(%r)" % one)
        check("Clean: one that is only pointed at has none", page.locator("#tags span").count() == 0)
        box__ = page.evaluate("Object.keys(GROUP).find(g => !g.startsWith('~') && GROUP_OF[g])")
        if box__:
            check("Clean has no boxes around groups", page.locator(".zone.inner:visible").count() == 0)
            page.evaluate("pickGroup(%r)" % box__)
            check("but the one that was asked for", page.locator(".zone.inner:visible").count() == 1 and page.locator('.title[data-group="%s"]' % box__).is_visible())
        page.evaluate("localStorage.setItem('stack-atlas-look', JSON.stringify({shows: {about: '1111'}}))")
        open_("")
        check("About at the start", shown("#card") and page.evaluate("sel.kind") == "about")
        page.keyboard.press("Escape")
        page.reload()
        check("and after a reload", shown("#card") and page.evaluate("sel.kind") == "about")
        page.evaluate("localStorage.clear()")
        open_("svc-" + one)
        page.locator("#card details.api > summary .chip").first.click()
        was = page.evaluate("[...document.querySelectorAll('#card .api')].map(e => e.open)")
        page.evaluate("change('level', 'detailed'); again()")
        check("what the reader unfolded or folded stays so", page.evaluate("[...document.querySelectorAll('#card .api')].map(e => e.open)") == was)
        page.evaluate("localStorage.clear()")

        # search: a topic once, words in descriptions, what a proposal adds
        open_("")
        topics = page.evaluate("TOPICS.map(t => [t.id, t.name, t.list.length])")
        check("a topic has more than one API, and its own address", all(n > 1 for _, _, n in topics) and len({i for i, _, _ in topics}) == len(topics))
        odd_ = page.evaluate("TOPICS.filter(t => t.list.some(i => D.apis[i].status !== 'live' && D.apis[i].status !== 'partial')).map(t => [t.name, STATUS[t.list.map(i => D.apis[i].status).find(s => s !== 'live' && s !== 'partial')]])")
        for name, status in odd_[:3]:
            page.locator("#q").fill(status)
            check("search for '%s' finds %s" % (status, name), page.evaluate("(n) => hits.some(h => h.t === n)", name))
        for i, name, n in topics[:12]:
            page.locator("#q").fill(name)
            same = page.evaluate("(t) => hits.filter(h => h.t === t[1] && TOPICS.some(x => x.name === h.t && x.kind === h.k && x.who === h.sub)).length", [i, name])
            open_(i)
            check("the topic %s is one hit and lists its %d APIs" % (name, n), same >= 1 and page.locator("#card details.api").count() == n and page.locator(".link.lit").count() > 0)
        open_("")
        rare = page.evaluate("""() => { const named = index.flatMap(e => e.words).join(' ').toLowerCase(); for (const s of Object.values(D.services)) for (const w of (s.text || '').toLowerCase().match(/[a-z]{6,}/g) || []) if (!named.includes(w)) return [s.name, w]; }""")
        if rare:
            page.locator("#q").fill(rare[1])
            hit = page.locator("#hits .pick", has=page.locator("b", has_text=rare[0])).first
            check("a word from a description finds %s: %s" % tuple(rare), hit.count() == 1 and rare[1] in hit.inner_text().lower())
        for i, n in d["proposals"]:
            new = page.evaluate("(i) => { const p = flowById[i]; return [p.services || [], p.apis || [], p.changes || []].map(x => x.length).concat((p.services || []).map(s => s.name)); }", i)
            open_("proposal-" + i)
            text = page.locator("#player .key").inner_text()
            check("the proposal says how much is new: " + text, all(("%d new %s" % (n_, w)) in text for n_, w in zip(new[:3], ("service", "API", "job")) if n_))
            check("and its colours", "there today" in text or page.evaluate("flow.f.steps.every(s => !D.apis.includes(apiOf(s)))"))
            for name in new[3:]:
                open_("")
                page.locator("#q").fill(name)
                page.locator("#hits .pick", has_text="New in").first.dispatch_event("mousedown")
                check("search opens the new service %s in its proposal" % name, shown("#player") and shown("#card .top .chip.new") and page.locator("#card details.api .chip.new").count() > 0)

        # lines and steps say what they carry
        open_("main")
        page.evaluate("pickLine(V().lines.findIndex(l => !waits(l)))")
        check("a chosen line says what it carries", page.locator("#tags .saying").count() == 1 and page.locator("#tags .saying").inner_text() != "")
        page.locator("#card h2 [data-svc]").first.click()
        check("the title of a line opens its services", address().startswith("#svc-"))
        busy = page.evaluate("Object.keys(D.services).map(id => [id, D.apis.filter(x => x.from === id).length, D.apis.filter(x => x.to === id).length]).filter(x => x[1] && x[2] && x[1] + x[2] > 6).sort((a, b) => b[1] - a[1])[0]")
        if busy:
            open_("svc-" + busy[0])
            page.locator('[data-jump="gets"]').click()
            check("a long card jumps to what it gets", page.evaluate("(() => { const c = document.getElementById('card'), h = c.querySelector('[data-part=gets]').getBoundingClientRect(), r = c.getBoundingClientRect(); return h.top >= r.top && h.bottom <= r.bottom; })()"))
            page.locator("#card details.api summary").first.click()
            check("an API opens under its line", page.locator("#card details.api[open] .name").first.is_visible())
            page.locator("#card details.api summary .ends button").first.click()
            check("the name in the line goes to that service", address() != "#svc-" + busy[0] and address().startswith("#svc-"))
        if d["flows"]:
            i, n = d["flows"][0]
            open_("flow-%s--map--1" % i)
            page.locator("[data-details]").click()
            check("Details shows the API of the step", page.locator("#card details.api[open]").count() == 1)
            page.keyboard.press("ArrowRight")
            check("and of the next one", n < 2 or "step 2" in page.locator("#card .top").inner_text())
            page.locator("#card details.api > summary").focus()
            page.keyboard.press("Space")
            check("Space on an API folds it and plays nothing", page.locator("#card details.api[open]").count() == 0 and not page.evaluate("!!flow.timer"))
            page.keyboard.press("Escape")
            check("Esc closes the details and stays in the flow", not shown("#card") and shown("#player"))
            page.evaluate("change('level', 'detailed'); again()")
            says = page.locator("#player .said small").inner_text()
            check("Detailed names both ends and the API: " + says, "→" in says and page.evaluate("apiOf(flow.f.steps[flow.step - 1]).name") in says)
            page.evaluate("change('level', 'clean'); again()")
            check("Clean has no titles under the steps and no dot", page.locator("#player li span").first.bounding_box()["height"] < 2 and page.locator(".parcel").count() == 0)
            page.evaluate("localStorage.clear(); settings.level = 'calm'")

        # moving about
        open_("")
        k = page.evaluate("box.k")
        wheel(700, 400, -300)
        check("the wheel zooms", page.evaluate("box.k") > k)
        x = page.evaluate("box.x")
        page.mouse.down()
        page.mouse.move(800, 450, steps=4)
        page.mouse.up()
        check("dragging moves the map and picks nothing", abs(page.evaluate("box.x") - x - 100) < 2 and not shown("#card"))
        page.keyboard.press("0")
        check("0 shows all", page.evaluate(inside))
        open_("svc-no-such-thing")
        check("an old link still opens the map", page.locator(".node").count() == len(d["services"]))
        for w, h in ((1920, 1080), (1280, 720), (820, 1100), (390, 800)):
            small = fresh(w, h)
            for s in styles:
                open_(word[s], small)
                check("%s fits at %dx%d" % (s, w, h), small.evaluate(inside))
                covered = small.evaluate(clear)
                check("the legend covers nothing in %s at %dx%d: %s" % (s, w, h, covered), not covered)
            check("no sideways scroll at %d" % w, small.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            open_("svc-" + one, small)
            check("a card at %d" % w, small.locator("#card").is_visible())
            out = small.evaluate("[...document.querySelectorAll('header button, #back, #q, #card .x')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < 0 || r.right > innerWidth); }).map(e => e.textContent || e.id)")
            check("every button is on the screen at %d: %s" % (w, out), not out)
            open_("", small)
            small.locator('[data-menu="Settings"]').click()
            small.locator('[data-page="levels"]').click()
            out = small.evaluate("[...document.querySelectorAll('#menu input, #menu button')].filter(e => { const r = e.getBoundingClientRect(); return r.left < 0 || r.right > innerWidth; }).length + (document.querySelector('#menu').scrollWidth > document.querySelector('#menu').clientWidth)")
            check("the table of levels fits at %d" % w, not out)
            if d["flows"]:
                open_("flow-%s--map--1" % d["flows"][0][0], small)
                out = small.evaluate("[...document.querySelectorAll('#player button')].filter(e => { const r = e.getBoundingClientRect(); return r.left < 0 || r.right > innerWidth || r.bottom > innerHeight; }).map(e => e.textContent || e.title)")
                check("every button of a flow is on the screen at %d: %s" % (w, out), not out)
                ok = small.evaluate(step_ok, 1)
                check("a flow at %d %s" % (w, ok), not ok)
            small.close()

        for w in (768, 900, 1024, 1280):
            small = fresh(w, 800)
            for kind, i, n in [("flow", *d["flows"][0])] * bool(d["flows"]) + [("proposal", *x) for x in d["proposals"]]:
                open_("%s-%s--map" % (kind, i), small)
                high = small.evaluate("[document.getElementById('player').offsetHeight, document.querySelector('#player .said').offsetWidth]")
                check("the bar of %s stays low at %d: %s" % (i, w, high), high[0] < 190 and high[1] > 250)
            small.close()
        # the map moves in these: a phone that resizes the page, and a computer that is slow to draw
        ends = page.evaluate("(() => { const l = V().lines.find(l => !waits(l)); return [l.a, l.b].join('--').replace(/~/g, ''); })()")
        picks = ["line-" + ends, "area-" + page.evaluate("D.areas[0].id")] + page.evaluate("[...Object.keys(GROUP_OF).filter(g => !g.startsWith('~')).slice(0, 1).map(g => 'group-' + g), ...TOPICS.slice(0, 1).map(t => t.id)]")
        small, calm_ = fresh(390, 844, reduced_motion="no-preference"), fresh(390, 780)
        for where in ["svc-" + one] + picks:
            small.set_viewport_size({"width": 390, "height": 844})
            open_(where, small)
            small.wait_for_timeout(500)
            small.set_viewport_size({"width": 390, "height": 780})
            small.wait_for_timeout(600)
            if where in picks:
                open_(where, calm_)
                got, want = small.evaluate("[box.k, box.x, box.y]"), calm_.evaluate("[box.k, box.x, box.y]")
                # up to a line of text apart: a new page places the map before its fonts are there, and then its card can be a line higher
                check("%s stands where a new page shows it when a phone resizes the page: %s %s" % (where, got, want), all(abs(a - b) < 20 for a, b in zip(got, want)) and abs(got[0] - want[0]) < 0.01)
            else:
                seen = small.evaluate("""() => { const n = document.querySelector('.node.sel').getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(), c = document.getElementById('card').getBoundingClientRect();
                    return n.top >= s.top && n.bottom <= c.top && n.left >= 0 && n.right <= innerWidth && box.k > 0.6; }""")
                check("a chosen service stays in view when a phone resizes the page", seen)
        small.close()
        calm_.close()
        slow = fresh(reduced_motion="no-preference")
        slow.add_init_script("{ const real = requestAnimationFrame.bind(window); window.requestAnimationFrame = f => real(t => f(t - 900)); }")
        try:
            slow.goto(url + "#svc-" + one, timeout=8000)
            slow.wait_for_function("box.k > 0 && document.querySelector('.node.sel')", timeout=8000)
            slow.wait_for_timeout(1500)
            slow.wait_for_function("box.k > 0", timeout=8000)
            alive = True
        except Error:
            alive = False
        check("a frame that comes late does not freeze the page", alive)
        slow.close()
        around = Path(tempfile.mkdtemp()) / "around.html"
        around.write_text('<iframe style="width:0;height:0;border:0" src="%s"></iframe>' % url, encoding="utf-8")
        outer = fresh()
        try:
            outer.goto(around.as_uri(), timeout=8000)
            outer.frames[1].wait_for_function("document.querySelectorAll('.node').length", timeout=8000)
            alive = True
        except Error:
            alive = False
        check("a frame without a size does not freeze the page", alive)
        outer.close()

        r = subprocess.run([sys.executable, str(ATLAS), "shot", str(corners()), "nothing"], capture_output=True, encoding="utf-8")
        check("shot fails for a view that is not there", r.returncode == 1 and 'no view "nothing"' in r.stdout)
        r = subprocess.run([sys.executable, str(ATLAS), "shot", str(corners()), "map", "board", "--detail", "calm"], capture_output=True, encoding="utf-8")
        check("pictures without a page error: " + (r.stdout + r.stderr)[-200:], r.returncode == 0 and "error" not in r.stdout and r.stdout.count(".png") == 2)

        # what only the small atlas has
        odd = corners()
        page.goto((odd / "index.html").as_uri() + "#board--flow-f--map--2")
        check("a step inside a card is as blue as the others", page.evaluate("getComputedStyle(document.querySelector('#joints .link.now')).color === getComputedStyle(document.querySelector('.step.now circle')).fill"))
        leave(page)
        page.goto((odd / "index.html").as_uri() + "#board--svc-a")
        check("inside a card, a planned API is a dashed line and a live one is not", page.evaluate("[...document.querySelectorAll('#joints .link')].map(e => e.classList.contains('dashed')).sort().join()") == "false,true")
        rails = page.evaluate("[...document.querySelectorAll('#joints .line')].map(e => e.getBBox()).map(b => Math.round(b.x + b.width))")
        check("and each has its own rail: %s" % rails, len(set(rails)) == 2)
        check("the label of a row leaves the name free", page.evaluate("""() => tagged.every((t, i) => { const name = els.node[t.at].querySelector('text').getBoundingClientRect(), tag = $('tags').children[i].getBoundingClientRect(); return tag.top >= name.bottom - 4; })"""))
        check("a card says that there are many of it", "one per street" in page.locator('.box[data-group="~shops"]').text_content() and page.locator('.box[data-group="~shops"] .behind').count() == 2)
        check("a card tells who picks it up", "comes and takes it" in page.locator("#card").text_content())
        for n in ("red", "blue"):
            leave(page)
            page.goto((odd / "index.html").as_uri() + "#proposal-" + n)
            check("the proposal %s shows its own service" % n, page.locator('.node[data-svc="new"] text').first.text_content() == n + "-store")
        leave(page)
        page.goto((odd / "index.html").as_uri() + "#flow-f--metro")
        page.goto((odd / "index.html").as_uri() + "#metro--flow-f--map")
        near = page.evaluate("""[...document.querySelectorAll('.step')].map(e => e.getBoundingClientRect()).some((a, i, all) => all.some((b, j) => j > i && Math.hypot(a.x - b.x, a.y - b.y) < a.width * .95))""")
        check("two lines between two services have their numbers apart", page.locator(".step").count() == 4 and not near)

        # the page alone, far from its folder
        far = Path(tempfile.mkdtemp()) / "index.html"
        shutil.copy(folder / "index.html", far)
        alone = browser.new_page()
        alone.goto(far.as_uri())
        alone.wait_for_timeout(150)
        alone.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: async (t) => { window.copied = t; }}})")
        alone.locator("#menus [data-ask]").click()
        text = alone.evaluate("window.copied")
        check("without its folder, the page copies the facts and no dead path", "file:" not in text and str(far.parent) not in text and text.count("\n- ") >= len(d["services"]))
        alone.close()

        check("no errors in the console: %s" % sorted(set(problems))[:3], not problems)
        browser.close()
    print("%d checks, %d failed" % (done, len(fails)))
    sys.exit(bool(fails))


if __name__ == "__main__":
    main()
