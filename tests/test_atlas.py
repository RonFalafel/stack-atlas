"""python3 -m unittest discover tests"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/stack-atlas"
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "tests/data")]
import atlas  # noqa: E402
import grid  # noqa: E402
import lines  # noqa: E402
import market  # noqa: E402
import model  # noqa: E402


def small(folder, **changes):
    """An atlas with four services. changes: file name -> content."""
    files = {
        "atlas.json": {"title": "T", "mainPath": ["web", "api", "db"], "areas": [
            {"id": "out", "name": "Out"}, {"id": "in", "name": "In", "groups": [{"id": "g", "name": "G"}, {"id": "h", "name": "H"}]}]},
        "facts/a.json": {"services": [{"id": "web", "area": "out", "text": "t"}, {"id": "api", "group": "g", "text": "t"},
                                      {"id": "db", "group": "h", "text": "t"}, {"id": "mail", "area": "out", "text": "t"}],
                         "apis": [{"from": "web", "to": "api", "kind": "http", "name": "GET /", "proof": ["r/a.go:1@abc1234"]},
                                  {"from": "api", "to": "db", "kind": "sql", "name": "t", "proof": ["r/a.go:1@abc1234"]},
                                  {"from": "api", "to": "mail", "kind": "http", "name": "POST /mail", "proof": ["r/a.go:1@abc1234"]}]},
        "flows/f.json": {"title": "F", "steps": [{"from": "web", "to": "api"}, {"from": "api", "to": "db"}]},
        "layout/map.txt": "web api db\nmail . .\n"}
    files.update(changes)
    for name, body in files.items():
        path = Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body if isinstance(body, str) else json.dumps(body), encoding="utf-8")
    return Path(folder)


def crossing(points, boxes):
    """The boxes that a line runs through."""
    out = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for name, (l, t, r, b) in boxes.items():
            if min(x1, x2) < r and max(x1, x2) > l and min(y1, y2) < b and max(y1, y2) > t:
                out.append(name)
    return out


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)


class Drawing(Temp):
    def check(self, a, view, look):
        """No line through a service or a name, right angles only, ends at its services, nets side by side."""
        boxes, tiles = {}, {}
        for s, n in view["nodes"].items():
            _, _, h, name = look(s)
            tiles[s] = (n["x"] - n["w"] / 2, n["y"], n["x"] + n["w"] / 2, n["y"] + h + name)
            boxes[s] = (n["x"] - n["w"] / 2 + 1, n["y"] + 1, n["x"] + n["w"] / 2 - 1, n["y"] + h + name - 1)
        flat = {}
        for i, l in enumerate(view["lines"]):
            self.assertEqual(crossing(l["pts"], boxes), [], "%s > %s" % (l["a"], l["b"]))
            for (x1, y1), (x2, y2) in zip(l["pts"], l["pts"][1:]):
                self.assertTrue(abs(x1 - x2) < .06 or abs(y1 - y2) < .06, "slanted: %s > %s %s" % (l["a"], l["b"], l["pts"]))
            for end, p in ((l["a"], l["pts"][0]), (l["b"], l["pts"][-1])):
                x0, y0, x1, y1 = tiles[end]
                self.assertTrue(x0 - 4 <= p[0] <= x1 + 4 and y0 - 4 <= p[1] <= y1 + 4, "%s > %s does not end at %s" % (l["a"], l["b"], end))
            if l["rank"] < 3:
                for p, q in zip(l["pts"], l["pts"][1:]):
                    k = 0 if abs(p[1] - q[1]) < .06 else 1
                    flat.setdefault((k, p[1 - k]), []).append((min(p[k], q[k]), max(p[k], q[k]), i))
        w, h = view["size"]
        for l in view["lines"]:
            self.assertTrue(all(0 <= x <= w and 0 <= y <= h for x, y in l["pts"]))
        return flat

    def check_board(self, a, v):
        """Every service stands once, in the card of its group, and no arrow crosses a card."""
        self.assertEqual(set(v["rows"]), set(a.service))
        cards = {g: (b["x"] - b["w"] / 2, b["y"], b["x"] + b["w"] / 2, b["y"] + b["h"]) for g, b in v["nodes"].items()}
        for s, r in v["rows"].items():
            l, t, right, bottom = cards[r["in"]]
            self.assertTrue(l <= r["x"] and r["x"] + r["w"] <= right and t <= r["y"] and r["y"] + r["h"] <= bottom, s)
            self.assertEqual(r["in"].lstrip("~"), a.group_of[s].lstrip("~"))
        self.assertEqual(len({(r["x"], r["y"]) for r in v["rows"].values()}), len(v["rows"]))
        inside = {g: (l + 1, t + 1, r - 1, b - 1) for g, (l, t, r, b) in cards.items()}
        for l in v["lines"]:
            self.assertEqual(crossing(l["pts"], inside), [], "%s > %s" % (l["a"], l["b"]))
            for g, (x, y) in ((l["a"], l["pts"][0]), (l["b"], l["pts"][-1])):
                c = cards[g]
                self.assertTrue(c[0] - 5 <= x <= c[2] + 5 and c[1] - 5 <= y <= c[3] + 5, "%s > %s does not end at %s" % (l["a"], l["b"], g))

    def check_metro(self, a, v):
        """Every flow has its own line through all of its services, and through no other stop."""
        for n, f in enumerate(a.m.flows):
            mine = [l for l in v["lines"] if l["flow"] == n]
            self.assertEqual({frozenset((l["a"], l["b"])) for l in mine}, {frozenset((s["from"], s["to"])) for s in f["steps"]}, f["id"])
        for l in v["lines"]:
            others = {s: (b["x"] - b["w"] / 2 + 1, b["y"] + 1, b["x"] + b["w"] / 2 - 1, b["y"] + b["h"] - 1) for s, b in v["nodes"].items() if s not in (l["a"], l["b"])}
            self.assertEqual(crossing(l["pts"], others), [], "%s > %s" % (l["a"], l["b"]))
        self.assertEqual(v["left"], len(a.service) - len(v["nodes"]))
        self.assertTrue(all(b["say"] in ("under", "over", "right") for b in v["nodes"].values()))

    def test_squeeze(self):
        self.assertEqual(grid.squeeze({"a": (1, 5), "b": (4, 5), "c": (4, 9)}), {"a": (0, 0), "b": (1, 0), "c": (1, 1)})

    def test_the_styles_of_a_small_atlas(self):
        a = atlas.Atlas(small(self.dir))
        views = a.draw()
        self.check_board(a, views["board"])
        self.check_metro(a, views["metro"])
        (self.dir / "flows/f.json").unlink()
        self.assertNotIn("metro", atlas.Atlas(self.dir).draw(), "no flows, no Metro")

    def test_the_board_knows_which_arrows_a_flow_uses(self):
        more = {"services": [{"id": "log", "area": "out", "text": "t"}], "apis": [{"from": "db", "to": "log", "kind": "http", "name": "POST /log", "proof": ["r/a.go:1@abc1234"]}]}
        steps = [{"from": "web", "to": "api"}]
        for step, rank in (({"from": "api", "to": "db"}, 2), ({"from": "db", "to": "log"}, 1)):
            f = small(self.dir, **{"facts/more.json": more, "flows/f.json": {"title": "F", "steps": steps + [step]}})
            board = atlas.Atlas(f).draw()["board"]
            self.assertEqual({(l["a"], l["b"]): l["rank"] for l in board["lines"]}, {("~out", "g"): 0, ("g", "h"): 0, ("h", "~out"): rank})

    def test_places_for_board_and_metro_written_by_hand(self):
        f = small(self.dir, **{"layout/board.txt": "h . out\n. g .\n", "layout/metro.txt": "db\napi\nweb\n"})
        a = atlas.Atlas(f)
        v = a.draw()
        b, m = v["board"]["nodes"], v["metro"]["nodes"]
        self.assertLess(b["h"]["x"], b["g"]["x"])
        self.assertLess(b["g"]["x"], b["~out"]["x"])
        self.assertLess(m["db"]["y"], m["api"]["y"])
        self.assertLess(m["api"]["y"], m["web"]["y"])
        self.assertEqual(a.m.errors + a.complaints(), [])

    def test_many_and_home_reach_the_page(self):
        f = small(self.dir)
        d = json.loads((f / "atlas.json").read_text(encoding="utf-8"))
        d["home"], d["areas"][1]["many"] = "https://git.example/atlas", "one per shop"
        (f / "atlas.json").write_text(json.dumps(d), encoding="utf-8")
        a = atlas.Atlas(f)
        data = a.data(a.draw())
        self.assertEqual((data["home"], [x["many"] for x in data["areas"]]), ("https://git.example/atlas", ["", "one per shop"]))

    def test_back_reaches_the_page_and_must_be_an_address(self):
        f = small(self.dir)
        d = json.loads((f / "atlas.json").read_text(encoding="utf-8"))

        def errors(back):
            (f / "atlas.json").write_text(json.dumps(dict(d, back=back)), encoding="utf-8")
            return atlas.Atlas(f).m.errors
        for good in ({"label": "Docs", "url": "https://docs.example"}, {"label": "Docs", "url": "../"}):
            self.assertEqual(errors(good), [])
        a = atlas.Atlas(f)
        self.assertEqual(a.data(a.draw())["back"], {"label": "Docs", "url": "../"})
        for bad in ({"label": "Docs", "url": "javascript:alert(1)"}, {"url": "https://docs.example"}, {"label": "Docs"}, "https://docs.example"):
            self.assertIn('"back"', " ".join(errors(bad)), bad)

    def test_random_maps(self):
        for n in (5, 14, 40, 90, 150):
            rng = random.Random(n)
            cols = max(3, round((n * 1.25 * 1.6) ** 0.5))
            spots = rng.sample([(c, r) for c in range(cols) for r in range(-(-n * 5 // 4) // cols + 1)], n)
            p = grid.Places({"s%d" % i: x for i, x in enumerate(spots)})
            pairs = {tuple(sorted(rng.sample(range(n), 2))) for _ in range(int(n * 1.8))}
            links = [lines.Link("s%d" % a, "s%d" % b, rng.random() < .1, rng.choice(("on", "on", "dashed")), rng.choice((1, 2, 2, 3))) for a, b in pairs]
            for l in links:
                l.apis = []
            view = atlas.render(p, links, lambda s: (126, 46, 46, 21), {}, {})
            flat = self.check(None, view, lambda s: (126, 46, 46, 21))
            nets = {i: l.net for i, l in enumerate(links)}
            for spans in flat.values():              # two nets never lie on top of each other
                spans.sort()
                for (a, b, i), (c, d, j) in zip(spans, spans[1:]):
                    self.assertFalse(c < b - 1 and nets[i] != nets[j], "%s covers %s (%d services)" % (nets[i], nets[j], n))

    def test_market(self):
        market.write(self.dir)
        a = atlas.Atlas(self.dir)
        views = a.draw()
        self.assertEqual(a.m.errors + a.complaints(), [])
        self.assertEqual(len(views["map"]["nodes"]), 100)
        self.assertEqual(sum(len(l["apis"]) for l in views["map"]["lines"]), len(a.m.apis))
        for name, v in views.items():
            if name not in ("board", "metro"):
                self.check(a, v, a.box(p for p in a.m.proposals[0]["services"])[0])
        self.check_board(a, views["board"])
        self.check_metro(a, views["metro"])
        ys = {views["map"]["nodes"][s]["y"] for s in a.m.about["mainPath"]}
        self.assertEqual(len(ys), 1, "the main path is on one row")
        self.assertEqual(sum(l["rank"] == 0 for l in views["map"]["lines"]), len(a.m.about["mainPath"]) - 1)
        before = {s: n["x"] for s, n in views["map"]["nodes"].items()}
        for s, n in views["proposal:slots"]["nodes"].items():
            if s != "slot-service":
                self.assertLess(abs(n["x"] - before[s]), 60, "a proposal leaves %s where it is" % s)

    def test_a_blue_main_path_whichever_way_the_data_goes(self):
        f = small(self.dir)
        d = json.loads((f / "facts/a.json").read_text(encoding="utf-8"))
        d["apis"].insert(0, {"from": "api", "to": "web", "kind": "ws", "name": "push", "proof": ["r/a.go:1@abc1234"]})
        (f / "facts/a.json").write_text(json.dumps(d), encoding="utf-8")
        self.assertEqual(sum(l["rank"] == 0 for l in atlas.Atlas(f).draw()["map"]["lines"]), 2)


    def test_a_planned_answer_is_not_drawn_as_live(self):
        for status, want in (("live", [("web", "api", True, "on")]), ("planned", [("web", "api", False, "on"), ("api", "web", False, "dashed")])):
            f = small(self.dir, **{"facts/b.json": {"apis": [{"from": "api", "to": "web", "kind": "ws", "name": "push", "status": status}]}})
            got = [(l["a"], l["b"], l["both"], l["style"]) for l in atlas.Atlas(f).draw()["map"]["lines"] if {l["a"], l["b"]} == {"web", "api"}]
            self.assertEqual(sorted(got), sorted(want))

    def test_the_metro_never_hides_a_line(self):
        """Two services of one flow with a live way and a planned way back: two lines side by side, and two numbers apart."""
        f = small(self.dir, **{"facts/b.json": {"apis": [{"from": "db", "to": "api", "kind": "sql", "name": "push", "status": "planned"}]},
                               "flows/f.json": {"title": "F", "steps": [{"from": "web", "to": "api"}, {"from": "api", "to": "db"}, {"from": "db", "to": "api"}]}})
        views = atlas.Atlas(f).draw()
        for name in ("map", "metro", "flow:f"):
            one, two = [l for l in views[name]["lines"] if {l["a"], l["b"]} == {"api", "db"}]
            self.assertEqual({one["style"], two["style"]}, {"on", "dashed"})
            self.assertGreater(abs(one["mid"][0] - two["mid"][0]) + abs(one["mid"][1] - two["mid"][1]), 20, name)
            self.assertFalse({(x, y) for x, y in one["pts"]} & {(x, y) for x, y in two["pts"]}, name)

    def test_titles_get_their_room(self):
        f = small(self.dir)
        about = json.loads((f / "atlas.json").read_text(encoding="utf-8"))
        about["areas"][0].update(name="Tills in all the shops", many="one for each checkout")
        (f / "atlas.json").write_text(json.dumps(about), encoding="utf-8")
        views = atlas.Atlas(f).draw()
        need = atlas.text_width("Tills in all the shops", 14.5) + atlas.mono_width("one for each checkout") + 20
        self.assertGreater(views["map"]["areas"]["out"][2], need)
        self.assertGreater(views["board"]["nodes"]["~out"]["w"], atlas.text_width("Tills in all the shops", 13) + atlas.mono_width("one for each checkout") + 20)

    def test_a_long_name_over_a_stop(self):
        long = "the service with a very long name for one stop"
        f = small(self.dir, **{"facts/b.json": {"services": [{"id": "top", "name": long, "area": "out", "text": "t"}],
                                                "apis": [{"from": "top", "to": "mail", "kind": "http", "name": "x", "proof": ["r/a.go:1@abc1234"]}]},
                               "flows/f.json": {"title": "F", "steps": [{"from": "top", "to": "mail"}]}, "layout/map.txt": "top api db\nmail . .\nweb . .\n"})
        a = atlas.Atlas(f)
        v = a.draw()["metro"]
        b, lines_ = v["nodes"]["top"], len(a.names["top"])
        self.assertEqual((b["say"], lines_), ("over", 3))
        self.assertGreater(b["y"] - 8 - (lines_ - 1) * 14 - 10, v["areas"]["out"][1] + 21)

    def test_two_proposals_for_the_same_place(self):
        p = {"title": "P", "apis": [{"from": "api", "to": "new", "kind": "http", "name": "x"}], "steps": [{"from": "api", "to": "new"}]}
        f = small(self.dir, **{"proposals/%s.json" % n: dict(p, services=[{"id": "new", "name": n, "group": "g", "text": "t"}]) for n in ("one", "two")})
        views = atlas.Atlas(f).draw()
        for n in ("one", "two"):
            for v in ("proposal:", "flow:"):
                self.assertEqual(views[v + n]["names"]["new"], [n])

    def test_a_star_of_thirty(self):
        cell = grid.steps([("hub", "s%d" % i) for i in range(30)])
        self.assertEqual((len(cell), len(set(cell.values()))), (31, 31))

    def test_odd_texts(self):
        bad = "<!--<script>%%DATA%%</script>\u2028"
        f = small(self.dir, **{"facts/b.json": {"services": [{"id": "odd", "name": "注文サービスの長い名前です🙂", "area": "out", "text": bad}]}})
        about = json.loads((f / "atlas.json").read_text(encoding="utf-8"))
        (f / "atlas.json").write_text(json.dumps(dict(about, title=bad)), encoding="utf-8")
        a = atlas.Atlas(f)
        page = a.page(a.data(a.draw()))
        data = json.loads(page.split('<script id="data" type="application/json">')[1].split("</script>")[0])
        self.assertEqual((data["title"], data["services"]["odd"]["text"]), (bad, bad))
        self.assertGreater(len(data["names"]["odd"]), 1)


class Grid(Temp):
    def test_text(self):
        cell, notes = grid.read("# note\n\na b .\n. x a\n", {"a", "b"}, "map.txt")
        self.assertEqual(cell, {"a": (0, 0), "b": (1, 0)})
        self.assertEqual(len(notes), 2)
        self.assertEqual(grid.read(grid.write(grid.Places(cell)), {"a", "b"}, "")[0], cell)
        self.assertTrue(grid.write(grid.Places(cell), "# mine\nold").startswith("# mine\n"))

    def test_a_new_service_leaves_the_rest(self):
        rng = random.Random(4)
        for _ in range(60):
            home = {"s%d" % i: "g%d" % (i % 4) for i in range(16)}
            cell = {s: (int(g[1]) * 2 + k % 2, k // 2) for g in ("g0", "g1", "g2", "g3") for k, s in enumerate(x for x in home if home[x] == g)}
            for s in rng.sample(sorted(cell), 3):
                del cell[s]
            area = dict.fromkeys(home, "a")
            p = grid.Places(cell).outline(home, area)
            old = dict(p.cell)
            for new, g in (("n1", "g1"), ("n2", "g9"), ("n3", "g1")):
                grid.add(p, new, g, "a", [("s1", new)], home, area)
            self.assertEqual(len(set(p.cell.values())), len(p.cell), "one service per cell")
            self.assertEqual(grid.split(p, home, area, {}), [])
            self.assertEqual(sorted(old, key=lambda s: old[s][::-1]), sorted(old, key=lambda s: p.cell[s][::-1]), "the order stays")
            self.assertTrue(all(p.cell[s][0] == old[s][0] for s in old), "nobody changes column")

    def test_split_group_is_named(self):
        f = small(self.dir, **{"layout/map.txt": "api web db\nmail . .\n"})
        a = atlas.Atlas(f)
        a.draw()
        self.assertTrue(any('area "In" has web' in x for x in a.complaints()), a.complaints())

    def test_a_typo_in_the_map(self):
        f = small(self.dir, **{"layout/map.txt": "web apii db\nmail . .\n"})
        a = atlas.Atlas(f)
        a.draw()
        a.save()
        self.assertTrue(any('Did you mean "api"' in x for x in a.complaints()), a.complaints())
        self.assertIn("apii", (f / "layout/map.txt").read_text(encoding="utf-8"))

    def test_drafts(self):
        f = small(self.dir)
        (f / "layout/map.txt").unlink()
        a = atlas.Atlas(f)
        a.draw()
        a.save()
        self.assertEqual((a.drafts, a.complaints()), (["map", "board"], []))
        self.assertIn("api", (f / "layout/map.txt").read_text(encoding="utf-8"))


class Facts(Temp):
    def errors(self, **changes):
        return " | ".join(model.load(small(self.dir, **changes)).errors)

    def test_good(self):
        self.assertEqual(self.errors(), "")

    def test_messages(self):
        api = {"from": "web", "to": "api", "kind": "http", "name": "x", "proof": ["r/a.go:1@abc1234"]}
        for change, want in (
                ({"apis": [dict(api, to="apy")]}, 'Did you mean "api"'), ({"apis": [dict(api, statsu="live")]}, 'Did you mean "status"'),
                ({"apis": [dict(api, proof=["a.go:1"])]}, "must look like"), ({"apis": [dict(api, to="web")]}, "goes to itself"),
                ({"apis": [dict(api, name="GET /")]}, "already in"), ({"services": [{"id": "Web", "area": "out"}]}, "small letters"),
                ({"services": [{"id": "new", "group": "gg"}]}, "no group"), ({"apis": [dict(api, text="ask joe@acme.com")]}, "email"),
                ({"apis": [dict(api, note="postgres://u:secret@db/x")]}, "password"), ({"apis": [dict(api, status="done")]}, "one of")):
            self.assertIn(want, self.errors(**{"facts/b.json": change}), change)
        self.assertEqual(self.errors(**{"facts/b.json": {"apis": [dict(api, to="mail", text="ada@example.com")]}}), "")
        self.assertIn("line 1", self.errors(**{"facts/b.json": "{oops"}))
        (self.dir / "facts/b.json").unlink()

    def test_flows(self):
        two = {"facts/b.json": {"apis": [{"from": "web", "to": "api", "kind": "http", "name": "POST /"}]}}
        self.assertIn('say which one with "api"', self.errors(**two))
        (self.dir / "facts/b.json").unlink()
        self.assertIn("other way round", self.errors(**{"flows/f.json": {"title": "F", "steps": [{"from": "db", "to": "api"}]}}))
        self.assertIn("password", self.errors(**{"flows/f.json": {"title": "F", "steps": [{"from": "web", "to": "api", "text": "http://a:b@c/"}]}}))

    def test_missions(self):
        def mission(apis):
            return self.errors(**{"missions/m.json": {"title": "M", "apis": apis}})
        self.assertEqual(mission([["web", "api"], ["api", "db", "t"]]), "")
        self.assertIn('Did you mean "api > db t"', mission([["api", "db", "tt"]]))
        self.assertIn("no API", mission([["web", "db"]]))
        self.assertIn("is a list of", mission("web"))
        self.assertIn("is a list of", mission([{"from": "web"}]))

    def test_messages_of_an_example(self):
        api = {"from": "web", "to": "mail", "kind": "http", "name": "x", "proof": ["r/a.go:1@abc1234"]}
        for change, want in (({"example": {"messages": []}}, "must be a list"), ({"example": []}, "every message"), ({"example": [{"title": "Request"}]}, "every message"),
                             ({"example": [{"url": "GET /"}]}, 'unknown field "url"'), ({"pulled": "to"}, "true or false")):
            self.assertIn(want, self.errors(**{"facts/b.json": {"apis": [dict(api, **change)]}}), change)
        self.assertEqual(self.errors(**{"facts/b.json": {"apis": [dict(api, pulled=True, example=[{"title": "Request", "line": "GET /", "body": {"a": 1}}])]}}), "")

    def test_secrets(self):
        api = {"from": "web", "to": "api", "kind": "http", "name": "x", "proof": ["r/a.go:1@abc1234"]}
        flow = {"title": "F", "steps": [{"from": "api", "to": "db"}]}
        letters = "abcdefghijklmnop1234567890ABCDEFGHIJKLMNOP"
        for bad in ("sk_" + "live_" + letters, "sk-" + "ant-api03-" + letters, "sk-" + "proj-" + letters, "AI" + "za" + letters[:35], "github" + "_pat_" + letters, "gl" + "pat-" + letters[:20],
                    "AS" + "IA" + "ABCDEFGH12345678", "xa" + "pp-1-" + letters, "https://hooks.slack" + ".com/services/T0AB/B0CD/" + letters, "password=hunter22!", "Authorization: Bearer 0a1b2c3d4e5f6a7b8c9d",
                    "JOE.Doe@ACME.CO.UK", "postgres://app:hunter2@db/x", '{"password": "hunter22"}'):
            self.assertIn("looks like", self.errors(**{"facts/b.json": {"apis": [dict(api, text="see " + bad)]}, "flows/f.json": flow}), bad)
            self.assertIn("looks like", self.errors(**{"facts/b.json": {"apis": [dict(api, example=[{"body": {"a": bad}}])]}, "flows/f.json": flow}), bad)
        self.assertIn("looks like", self.errors(**{"facts/b.json": {"apis": [dict(api, example=[{"body": {"password": "hunter22"}}])]}, "flows/f.json": flow}))
        for good in ("ada@example.com", "password=example-password", "token: one-time-token", "Authorization: Bearer <token>", "the secret of a good map", "Bearer example-token-1234567",
                     "postgres://user:example@db/x", "password: {password}", "api key in the header", "GET /tokens/{id}", "secret: ${DB_SECRET_1234567890}", "sk-example"):
            self.assertEqual(self.errors(**{"facts/b.json": {"apis": [dict(api, text=good)]}, "flows/f.json": flow}), "", good)

    def test_wrong_shapes(self):
        about = json.loads((small(self.dir) / "atlas.json").read_text(encoding="utf-8"))
        s = {"id": "n", "area": "out"}
        cases = [("atlas.json", dict(about, mainpath=[]), '"mainPath"'), ("atlas.json", dict(about, mainPath=["web", "mail"]), "no API between web and mail"),
                 ("atlas.json", dict(about, areas=[{"name": "x"}]), 'needs "id"'), ("atlas.json", [], "must be an object"),
                 ("facts/b.json", {"services": [dict(s, owners="Payments")]}, "must be a list"), ("facts/b.json", {"services": [dict(s, links={})]}, "must be a list"),
                 ("facts/b.json", {"services": [dict(s, name="")]}, "empty"), ("facts/b.json", {"services": [dict(s, icon=3)]}, "must be a text"),
                 ("facts/b.json", {"services": {}}, "two lists"), ("facts/b.json", {"services": [dict(s, id="a--b")]}, "single dashes"),
                 ("flows/f.json", [], "must be an object"), ("flows/f.json", {"title": "F", "questoin": "", "steps": [{"from": "web", "to": "api"}]}, '"question"'),
                 ("flows/f.json", {"title": "F", "steps": [{"from": "web", "to": "api", "tilte": ""}]}, "step 1"), ("missions/m.json", {"title": "M", "servics": []}, '"services"'),
                 ("proposals/p.json", {"title": "P", "steps": [{"from": "web", "to": "api"}], "changes": [{"service": "api"}]}, 'needs "job"'),
                 ("proposals/f.json", {"title": "P", "steps": [{"from": "web", "to": "api"}]}, "used twice")]
        for name, body, want in cases:
            with tempfile.TemporaryDirectory() as t:
                self.assertIn(want, " | ".join(model.load(small(t, **{name: body})).errors), (name, body))

    def test_a_built_proposal_is_only_a_warning(self):
        f = small(self.dir, **{"proposals/p.json": {"title": "P", "apis": [{"from": "web", "to": "api", "kind": "http", "name": "GET /"}], "steps": [{"from": "web", "to": "api"}]}})
        m = model.load(f)
        self.assertEqual(m.errors, [])
        self.assertTrue(any("is a fact now" in w for w in m.warnings))

    def test_orange_is_kept_for_what_is_new(self):
        about = json.loads((small(self.dir) / "atlas.json").read_text(encoding="utf-8"))
        about["areas"][0]["color"] = "orange"
        (self.dir / "atlas.json").write_text(json.dumps(about), encoding="utf-8")
        m = model.load(self.dir)
        self.assertEqual(m.errors, [])
        self.assertTrue(any("is orange" in w for w in m.warnings))
        self.assertNotIn("orange", model.COLORS)


class Commands(Temp):
    def run_atlas(self, *args, ok=True, terminal="utf-8"):
        r = subprocess.run([sys.executable, str(SKILL / "scripts/atlas.py"), *map(str, args)], capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING=terminal))
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout + r.stderr

    def test_init_and_build(self):
        out = self.dir / "new"
        self.run_atlas("init", out, "--title", "Acme")
        self.assertIn("no services yet", self.run_atlas("build", out, ok=False))
        self.assertIn("already", self.run_atlas("init", out, ok=False))
        f = small(self.dir / "s", **{"facts/z.json": {"services": [{"id": "late", "group": "g", "text": "</script><b>"}]}})
        said = self.run_atlas("build", f)
        self.assertIn("new in layout/map.txt: late", said)
        self.assertIn("late", (f / "layout/map.txt").read_text(encoding="utf-8"))
        self.assertNotIn("new in layout", self.run_atlas("build", f))
        page = (f / "index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("</script>"), 2)
        self.assertNotIn("%%", page)
        self.assertIn("[api](services/api.md)", (f / "read/index.md").read_text(encoding="utf-8"))
        self.assertIn("1. ", (f / "read/flows/f.md").read_text(encoding="utf-8"))
        (f / "facts/z.json").unlink()
        self.assertIn('no "late". Its cell', self.run_atlas("build", f))
        self.assertFalse((f / "read/services/late.md").exists())
        self.assertIn("columns", self.run_atlas("hints", f))

    def test_scan_and_stale(self):
        repo = self.dir / "clones/r"
        (repo / "src").mkdir(parents=True)
        (repo / "a.go").write_text('r.Methods("GET").Path("/things")\nurl := "http://billing/pay"\n', encoding="utf-8")
        (repo / "src/app.py").write_text('@app.post("/orders")\nTOKEN = "hunter2hunter2"\nsend(topic="orders.v1")\n', encoding="utf-8")
        (repo / "docker-compose.yml").write_text("services:\n    db:\n        image: postgres:16\n        environment:\n            DB_HOST: main-db\n            DB_PASSWORD_URL: s3cr3tvalue\n", encoding="utf-8")
        (repo / ".env.example").write_text("DATABASE_PASSWORD=correct-horse-battery\nBROKER_PASSWORD=kafka-prod-pw\nQUEUE_TOKEN=tok-abc.def\nKAFKA_BROKERS=kafka:9092\n"
                                           "ALERT_URL=https://hooks.slack.com/services/T0ABCDEF/B0ABCDEF/abcdefgh\nMETRICS_URL=http://admin:12345@metrics/x\n"
                                           "BOT_URL=http://bots:80/bot77:AAExyzAAExyzAAExyzAAExyz/send\nHOOK_URL=http://hooks:80/0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d\n", encoding="utf-8")
        (repo / "src/été.kt").write_text('class A {\n  @PostMapping("/pay")\n  @RequestMapping(method = RequestMethod.PUT, path = "/put")\n  fun a() {}\n}\n', encoding="utf-8")

        def git(*args):
            return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], capture_output=True, encoding="utf-8", check=True).stdout.strip()
        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "one")
        sha = git("rev-parse", "HEAD")[:10]
        said = self.run_atlas("scan", repo)
        for want in ("r@" + sha, "GET /things  [a.go:1]", "POST /orders", "- billing", "orders.v1", "- db ", "postgres:16", "DB_HOST = main-db", "KAFKA_BROKERS = kafka:9092", "hooks.slack.com", "METRICS_URL",
                     "POST /pay  [src/été.kt:2]", "PUT /put"):
            self.assertIn(want, said)
        self.assertIn("t\\xe9.kt:2", self.run_atlas("scan", repo, terminal="ascii"))
        for secret in ("hunter2", "s3cr3t", "battery", "prod-pw", "tok-abc", "T0ABCDEF", "12345", "AAExyz", "0a1b2c3d"):
            self.assertNotIn(secret, said)
        api = {"from": "web", "to": "api", "kind": "http"}
        f = small(self.dir / "s", **{"facts/a.json": {"services": [{"id": "web", "area": "out"}, {"id": "api", "group": "g"}, {"id": "db", "group": "h"}], "apis": [
            dict(api, name="moved", proof=["r/a.go:1@" + sha]), dict(api, name="changed", proof=["r/a.go:2@" + sha]),
            dict(api, name="gone", proof=["r/src/app.py:1@" + sha]), dict(api, name="wrong line", proof=["r/a.go:99@" + sha]),
            dict(api, name="wrong file", proof=["r/b.go:1@" + sha]), dict(api, name="wrong commit", proof=["r/a.go:1@1234567"]),
            dict(api, name="no clone", proof=["q/a.go:1@" + sha]), dict(api, name="accent", proof=["r/src/été.kt:2@" + sha]), {"from": "api", "to": "db", "kind": "sql", "name": "t"}]},
            "flows/f.json": {"title": "F", "steps": [{"from": "api", "to": "db"}]}})
        self.assertIn("8 proofs, 3 to read again, in 3 facts, 1 not checked", self.run_atlas("stale", f, "--repos", self.dir / "clones", ok=False))
        (repo / "a.go").write_text('// a new line\n  r.Methods("GET").Path("/things")\nurl := "http://money/pay"\n', encoding="utf-8")
        (repo / "src/app.py").unlink()
        (repo / "src/été.kt").write_text("class A\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "two")
        said = self.run_atlas("stale", f, "--repos", self.dir / "clones", ok=False)
        self.assertIn("8 proofs, 6 to read again", said)
        self.assertNotIn('"moved"', said)
        for want in ("changed, was: url", "the file is gone", "the file has 2 lines", "no such file", "does not have commit", "no clone of q"):
            self.assertIn(want, said)
        for args in (("proof", f, "web", "--repos", self.dir / "clones"), ("proof", f, "--repos", self.dir / "clones", "web")):
            said = self.run_atlas(*args)
            self.assertIn('| url := "http://billing/pay"', said)
            self.assertIn("in: class A {", said)
        (f / "facts/broken.json").write_text("{", encoding="utf-8")
        for cmd in (("stale", f, "--repos", self.dir / "clones"), ("proof", f, "--repos", self.dir / "clones"), ("icons", f), ("hints", f), ("icons", self.dir / "nowhere")):
            self.assertIn("nothing done", self.run_atlas(*cmd, ok=False))
        self.assertIn("facts/broken.json: not valid JSON", self.run_atlas("build", f, ok=False))
        (f / "facts/broken.json").unlink()
        said = self.run_atlas("stale", f, "--repos", repo, ok=False)
        self.assertIn("one folder for each repo, with the name that the proofs use: q, r", said)
        self.assertEqual(len(said.splitlines()), 1)
        subprocess.run(["git", "clone", "-q", "--depth", "1", repo.as_uri(), str(self.dir / "thin/r")], check=True, capture_output=True)
        self.assertIn("run git fetch --unshallow there", self.run_atlas("stale", f, "--repos", self.dir / "thin", ok=False))
        self.assertIn("Did you mean", self.run_atlas("proof", f, "--repos", self.dir / "clones", "wep", ok=False))

    def test_scan_spring(self):
        repo = self.dir / "clinic"
        (repo / "src").mkdir(parents=True)
        lib = "<dependency>\n<artifactId>%s</artifactId>\n%s</dependency>\n"
        (repo / "pom.xml").write_text(lib % ("junit", "<scope>test</scope>\n") + lib % ("mysql-connector", "") + lib % ("mongodb-memory", "<scope>test</scope>\n"), encoding="utf-8")
        (repo / "package.json").write_text('{\n"devDependencies": {\n"redis-mock": "1"\n},\n"dependencies": {\n"kafkajs": "2"\n}\n}\n', encoding="utf-8")
        (repo / "src/application.yml").write_text("spring:\n  datasource:\n    url: jdbc:mysql://root:hunter2@localhost:3306/clinic\n  cloud:\n    gateway:\n      routes:\n        # the vets\n        - id: vets\n"
                                                  "          uri: lb://vets-service\n          predicates:\n            - Path=/api/vet/**\n", encoding="utf-8")
        (repo / "src/app.js").write_text('fetch("/api/owners").then(show); fetch("/api/owners");\n$http.get("api/visits/" + id);\nsend(`/api/pets/${id}`);\napp.get("/api/own", x);\n', encoding="utf-8")
        said = self.run_atlas("scan", repo)
        for want in ("- mysql  [pom.xml:6]", "- kafka  [package.json:6]", "- mysql at localhost", "- vets-service", "- /api/vet/**", "- /api/owners  [src/app.js:1]\n", "- api/visits/", "- /api/pets/${id}  [src/app.js:3]", "GET /api/own"):
            self.assertIn(want, said)
        for no in ("- mongodb", "- redis", "hunter2", "- /api/own "):
            self.assertNotIn(no, said)

    def test_proof_says_where_it_is(self):
        repo = self.dir / "clones/r"
        repo.mkdir(parents=True)
        (repo / "a.yml").write_text("spring:\n  cloud:\n    # a note: here\n    routes:\n      - id: vets\n        uri: lb://vets\n        filters:\n          - Strip\n", encoding="utf-8")
        (repo / "A.java").write_text("class A {\n  private final Logger name = x();\n  // interface of all\n    call(b);\n}\n", encoding="utf-8")
        for args in (("init", "-q"), ("add", "-A"), ("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "one")):
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        api = {"from": "web", "to": "mail", "kind": "http"}
        f = small(self.dir / "s", **{"facts/b.json": {"apis": [dict(api, name="y", proof=["r/a.yml:6-8@HEAD000"]), dict(api, name="j", proof=["r/A.java:4@HEAD000"])]}})
        sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short=10", "HEAD"], check=True, capture_output=True, encoding="utf-8").stdout.strip()
        for file in (f / "facts/a.json", f / "facts/b.json"):
            file.write_text(file.read_text(encoding="utf-8").replace("HEAD000", sha), encoding="utf-8")
        said = self.run_atlas("proof", f, "web", "--repos", self.dir / "clones")
        self.assertIn("in: spring > cloud > routes > id\n    | uri: lb://vets\n    | filters:\n    |   - Strip\n", said)
        self.assertIn("in: class A {\n    | call(b);", said)

    def test_first_steps(self):
        """What a new user meets: a folder without an atlas, a list that is no map yet, a skill folder that stays clean."""
        self.assertIn("atlas.py init", self.run_atlas("build", self.dir, ok=False))
        skill = shutil.copytree(SKILL, self.dir / "skill", ignore=shutil.ignore_patterns("__pycache__"))
        env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        subprocess.run([sys.executable, str(skill / "scripts/atlas.py"), "init", str(self.dir / "new")], check=True, capture_output=True, env=env)
        self.assertEqual((self.dir / "new/.gitignore").read_text(encoding="utf-8"), "shots/\n")
        f = small(self.dir / "s")
        (f / "layout/map.txt").unlink()
        subprocess.run([sys.executable, str(skill / "scripts/atlas.py"), "build", str(f)], check=True, capture_output=True, env=env)
        self.assertEqual(list(skill.rglob("__pycache__")), [])
        self.assertIn("only a list so far", self.run_atlas("build", f))
        text = (f / "layout/map.txt").read_text(encoding="utf-8")
        (f / "layout/map.txt").write_text(text.replace(grid.DRAFT, ""), encoding="utf-8")
        self.assertNotIn("only a list so far", self.run_atlas("build", f))

    def test_proof_that_is_missing(self):
        f = small(self.dir, **{"facts/b.json": {"services": [{"id": "job", "group": "g", "text": "t", "repo": "r"}], "apis": [{"from": "job", "to": "db", "kind": "sql", "name": "GET /a/**", "proof": ["rr/a.go:1@abc1234"]}]}})
        about = json.loads((f / "atlas.json").read_text(encoding="utf-8"))
        (f / "atlas.json").write_text(json.dumps(dict(about, repos={"r": "https://example.com/r"})), encoding="utf-8")
        said = self.run_atlas("build", f)
        self.assertIn("services without proof that they exist, such as the line that deploys them: job", said)
        self.assertIn('not in "repos" of atlas.json, so it is no link: rr Did you mean "r"?', said.replace("rr. ", "rr "))
        self.assertIn("`GET /a/**` (sql)", (f / "read/services/db.md").read_text(encoding="utf-8"))

    def test_quiet_in_a_small_system(self):
        ids = ["s%d" % i for i in range(12)]
        proof = ["r/a.go:1@abc1234"]
        f = small(self.dir, **{"facts/b.json": {"services": [{"id": i, "group": "g", "text": "t"} for i in ids] + [{"id": "settings", "group": "h", "text": "t"}],
                                                "apis": [{"from": "settings", "to": i, "kind": "http", "name": "GET /settings", "proof": proof} for i in ids]},
                               "flows/s.json": {"title": "S", "steps": [{"from": "settings", "to": "s3"}]}})
        a = atlas.Atlas(f)
        views = a.draw()
        self.assertEqual(sorted(a.quiet), ["settings"])
        ranks = sorted(l["rank"] for l in views["map"]["lines"] if l["a"] == "settings")
        self.assertEqual(ranks, [1] + [3] * 11)
        line = [l for l in views["board"]["lines"] if {l["a"], l["b"]} == {"g", "h"}][0]
        self.assertIn("s3", {a.m.apis[i]["to"] for i in line["apis"]})     # a flow uses it, so the Board has it
        self.assertNotIn("s4", {a.m.apis[i]["to"] for i in line["apis"]})


if __name__ == "__main__":
    unittest.main()
