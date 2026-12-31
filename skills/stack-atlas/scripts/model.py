"""Reads the facts of an atlas and says what is wrong with them. Standard library only."""
import difflib
import json
import re
from pathlib import Path

STATUS = ("live", "partial", "dev", "off", "planned", "unknown")
COLORS = ("blue", "green", "purple", "teal", "pink", "gray")          # orange is what is new, in a proposal
PROOF = re.compile(r"^([\w.-]+)/(.+?):(\d+)(?:-(\d+))?@([0-9a-f]{7,40})$")
ID = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")

# What each kind of entry may hold. "text": a string, "texts": a list of strings, "items": a list of objects, "any": checked elsewhere.
STEP = {"from": "text", "to": "text", "api": "text", "title": "text", "text": "text"}
FLOW = {"id": "text", "title": "text", "question": "text", "text": "text", "link": "text", "steps": "items"}
FIELDS = {
    "service": {"id": "text", "name": "text", "area": "text", "group": "text", "role": "text", "text": "text", "icon": "text", "tile": "text", "repo": "text",
                "owners": "texts", "people": "texts", "aliases": "texts", "proof": "texts", "links": "items", "runs": "any"},
    "API": {"from": "text", "to": "text", "kind": "text", "name": "text", "carries": "text", "text": "text", "status": "text", "note": "text", "pulled": "yes or no",
            "example": "items", "proof": "texts"},
    "atlas": {"title": "text", "text": "text", "repos": "object", "areas": "items", "mainPath": "texts", "quiet": "texts", "home": "text", "back": "object"},
    "area": {"id": "text", "name": "text", "color": "text", "text": "text", "many": "text", "groups": "items"},
    "group": {"id": "text", "name": "text", "color": "text", "text": "text"},
    "flow": FLOW, "step": STEP, "change": {"service": "text", "job": "text"},
    "mission": {"id": "text", "title": "text", "note": "text", "services": "texts", "apis": "any"},
    "proposal": dict(FLOW, services="items", apis="items", changes="items"),
    "link": {"label": "text", "url": "text"},
    "message": {"title": "text", "line": "text", "body": "any"},
}
NEEDED = {"service": ("id",), "area": ("id",), "group": ("id",), "flow": ("title", "steps"), "proposal": ("title", "steps"), "mission": ("title",), "change": ("service", "job"), "link": ("url",)}
INSIDE = {"areas": "area", "groups": "group", "steps": "step", "changes": "change", "services": "service", "apis": "API", "links": "link", "example": "message"}

MADE_UP = r"(?![^\s\"']*(?:example|fake|dummy|sample|made-?up|redacted|one-time|your|xxx|\*\*|\.\.\.))(?![<{$%])"
SECRET = [("an email address", re.compile(r"[\w.+-]+@(?!example\.)(?![\w.-]*\.example\b)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.I)),
          ("a key or token", re.compile(r"\b(?:A[KS]IA[0-9A-Z]{16}|xox[a-z]-[\w-]{8}|xapp-[\w-]{8}|gh[pousr]_\w{20}|github_pat_\w{10}|glpat-[\w-]{10}|[srp]k[-_][\w-]{16}|AIza[\w-]{30}|eyJ[\w-]{20,}\.)"
                                          r"|-----BEGIN|hooks\.slack\.com/services/\w+/\w+/\w+")),
          ("a key or token", re.compile(r"(?i)(?:token|secret|api[_-]?key|bearer|authorization)[\\\"']*(?:\s*[:=]\s*|\s+)[\\\"']*(?:bearer\s+)?" + MADE_UP + r"(?=[^\s\"']*\d)(?=[^\s\"']*[a-z])[\w./+=-]{16,}")),
          ("a password", re.compile(r"(?i)(?:password|passwd|pwd)[\\\"']*\s*[:=]\s*[\\\"']*" + MADE_UP + r"[^\s\"',;&\\]{5,}")),
          ("a password in a URL", re.compile(r"://[^/\s:@\"']+:" + MADE_UP + r"[^/\s:@]+@"))]


class Model:
    def __init__(self):
        self.about, self.areas, self.services, self.apis = {}, [], [], []
        self.flows, self.missions, self.proposals = [], [], []
        self.errors, self.warnings = [], []

    def error(self, text):
        self.errors.append(text)

    def warn(self, text):
        self.warnings.append(text)


def near(word, words):
    hit = difflib.get_close_matches(str(word), [str(w) for w in words], 1, 0.6)
    return ' Did you mean "%s"?' % hit[0] if hit else ""


def read_json(m, path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        where = path.name if path.name == "atlas.json" else "%s/%s" % (path.parent.name, path.name)
        m.error("%s: not valid JSON, line %d: %s%s" % (where, e.lineno, e.msg, ". Look at the end of the line before, too" if e.lineno > 1 else ""))
    except OSError as e:
        m.error("%s: %s" % (path, e.strerror))
    return None


def shape(m, where, kind, x, what=None):
    """Checks the names and the types of the fields of one entry, and of the entries in it."""
    if not isinstance(x, dict):
        m.error("%s: %s must be an object {...}, not %s" % (where, what or "a " + kind, json.dumps(x)[:40]))
        return False
    fields, start = FIELDS[kind], len(m.errors)
    what = what or '%s "%s"' % (kind, x.get("id") or x.get("name") or x.get("title") or "?")
    if kind == "API":
        what = "API " + label(x)
    for k, v in x.items():
        if k.startswith("_"):
            continue
        if k not in fields:
            m.error('%s: %s: unknown field "%s".%s' % (where, what, k, near(k, fields)))
            continue
        want = fields[k]
        if want == "text" and not isinstance(v, str):
            m.error('%s: %s: "%s" must be a text, not %s' % (where, what, k, json.dumps(v)[:40]))
        elif want == "texts" and not (isinstance(v, list) and all(isinstance(t, str) for t in v)):
            m.error('%s: %s: "%s" must be a list of texts ["..."], not %s' % (where, what, k, json.dumps(v)[:40]))
        elif want == "yes or no" and not isinstance(v, bool):
            m.error('%s: %s: "%s" is true or false, without quotes' % (where, what, k))
        elif want == "object" and not (isinstance(v, dict) and all(isinstance(t, str) for t in v.values())):
            m.error('%s: %s: "%s" must be an object of texts {"name": "..."}' % (where, what, k))
        elif want == "items":
            if not isinstance(v, list):
                m.error('%s: %s: "%s" must be a list [{...}]' % (where, what, k))
            else:
                for n, item in enumerate(v, 1):
                    shape(m, where, INSIDE[k], item, "step %d" % n if k == "steps" else "%s: message %d of the example" % (what, n) if k == "example" else None)
    for k in NEEDED.get(kind, ()):
        if not x.get(k):
            m.error('%s: %s: needs "%s"' % (where, what, k))
    if "name" in x and not x["name"]:
        m.error('%s: %s: "name" is empty' % (where, what))
    return len(m.errors) == start


def load(folder):
    folder = Path(folder)
    m = Model()
    m.about = read_json(m, folder / "atlas.json")
    if m.about is None:
        m.about = {}
        return m
    if not shape(m, "atlas.json", "atlas", m.about, "the file"):
        m.about = m.about if isinstance(m.about, dict) else {}
        return m
    back = m.about.get("back")
    if back and shape(m, "atlas.json", "link", back, '"back"') and not (back.get("label") and re.match(r"(?i)https?://|[^:]*$", back["url"])):
        m.error('atlas.json: "back" needs a label and a url, a web address or a path such as "../"')
    m.areas = m.about.get("areas", [])
    for path in sorted((folder / "facts").glob("*.json")):
        data, where = read_json(m, path), "facts/" + path.name
        if data is None:
            continue
        if not isinstance(data, dict) or set(data) - {"services", "apis", "note"} or not all(isinstance(data.get(k, []), list) for k in ("services", "apis")):
            m.error("%s: a facts file holds two lists, \"services\" and \"apis\", nothing else" % where)
            continue
        for kind, name in (("services", "service"), ("apis", "API")):
            for x in data.get(kind, []):
                if shape(m, where, name, x):
                    x["_file"] = where
                    getattr(m, kind).append(x)
    for kind in ("flows", "missions", "proposals"):
        for path in sorted((folder / kind).glob("*.json")):
            data, where = read_json(m, path), "%s/%s" % (kind, path.name)
            if data is not None and shape(m, where, kind[:-1], data, "the file"):
                data.setdefault("id", path.stem)
                data["_file"] = where
                if not ID.fullmatch(data["id"]):
                    m.error('%s: the id "%s" must have small letters, digits and single dashes only' % (where, data["id"]))
                getattr(m, kind).append(data)
    if not m.errors:                                 # the rest needs entries that hold what they should
        check(m)
    return m


def check(m):
    groups = {}
    for a in m.areas:
        for x in [a] + a.get("groups", []):
            if x.get("color") == "orange":           # version 1.0.0 offered it
                m.warn('atlas.json: "%s" is orange, the color of what is new in a proposal. Choose one of %s' % (x.get("id"), ", ".join(COLORS)))
            elif x.get("color") and x["color"] not in COLORS:
                m.error('atlas.json: "%s": color must be one of %s' % (x.get("id"), ", ".join(COLORS)))
        for g in a.get("groups", []):
            if g["id"] in groups:
                m.error('atlas.json: group "%s" is listed twice' % g["id"])
            groups[g["id"]] = a["id"]
    both = [a["id"] for a in m.areas]
    for i in sorted({i for i in both if both.count(i) > 1 or i in groups}):
        m.error('atlas.json: "%s" is the id of two areas, or of an area and a group' % i)
    if not m.areas:
        m.error("atlas.json: no areas. An area is a part of the map, such as clients, platform or vendors")
    area_ids = {a.get("id") for a in m.areas}

    ids = {}
    for s in m.services:
        ids.update(check_service(m, s, area_ids, groups, ids))
    seen = {}
    for x in m.apis:
        check_api(m, x, ids, seen)
    busy = {x.get("from") for x in m.apis} | {x.get("to") for x in m.apis}
    for i in ids:
        if i not in busy:
            m.warn('service "%s" has no API to or from it' % i)
    path = m.about.get("mainPath", [])
    for s in path:
        if s not in ids:
            m.error('atlas.json: mainPath: no service "%s".%s' % (s, near(s, ids)))
    bare = [s["id"] for s in m.services if (s.get("repo") or s.get("runs")) and not s.get("proof")]
    if bare:
        m.warn("services without proof that they exist, such as the line that deploys them: %s%s" % (", ".join(bare[:8]), ", ..." if len(bare) > 8 else ""))
    known = m.about.get("repos") or {}
    odd = sorted({PROOF.match(p)[1] for x in m.services + m.apis for p in x.get("proof") or [] if PROOF.match(p)} - set(known))
    if known and odd:
        m.warn('proof names repos that are not in "repos" of atlas.json, so it is no link: %s%s' % (", ".join(odd[:8]), near(odd[0], known)))
    pairs = {(x["from"], x["to"]) for x in seen.values()}
    for a, b in zip(path, path[1:]):
        if a in ids and b in ids and not {(a, b), (b, a)} & pairs:
            m.error("atlas.json: mainPath: there is no API between %s and %s" % (a, b))
    for q in m.about.get("quiet") or []:
        if q not in ids:
            m.error('atlas.json: quiet: no service "%s".%s' % (q, near(q, ids)))
    for f in m.flows:
        check_steps(m, f, ids, seen)
    for x in m.missions:
        for s in x.get("services", []):
            if s not in ids:
                m.error('%s: no service "%s".%s' % (x["_file"], s, near(s, ids)))
        for a in x.get("apis", []) if isinstance(x.get("apis", []), list) else [None]:
            if not isinstance(a, list) or len(a) not in (2, 3) or not all(isinstance(t, str) for t in a):
                m.error('%s: "apis" is a list of ["from", "to"] or ["from", "to", "name"], not %s' % (x["_file"], json.dumps(a)[:60]))
            elif not any(list(k[:len(a)]) == a for k in seen):
                there = ["%s > %s %s" % k if len(a) == 3 else "%s > %s" % k[:2] for k in seen]
                m.error('%s: no API %s.%s' % (x["_file"], json.dumps(a), near("%s > %s %s" % tuple(a) if len(a) == 3 else "%s > %s" % tuple(a), there)))
    for p in m.proposals:
        own, apis = dict(ids), dict(seen)
        for s in p.get("services", []):
            s["_file"] = p["_file"]
            own.update(check_service(m, s, area_ids, groups, own))
        for x in list(p.get("apis", [])):
            x["_file"] = p["_file"]
            x.setdefault("status", "planned")
            if key(x) in seen:                       # it was built: the proposal still plays, the fact is the truth
                m.warn("%s: %s is a fact now. Take it out of the proposal, or delete the proposal" % (p["_file"], label(x)))
                p["apis"].remove(x)
                continue
            check_api(m, x, own, apis)
        for c in p.get("changes", []):
            if c.get("service") not in own:
                m.error('%s: changes: no service "%s".%s' % (p["_file"], c.get("service"), near(c.get("service"), own)))
        check_steps(m, p, own, apis)
    check_private(m, dict(m.about, _file="atlas.json"), "atlas.json")
    for kind in ("flows", "missions", "proposals"):
        for x in getattr(m, kind):
            check_private(m, x, x["id"])
    names = [x["id"] for x in m.flows + m.proposals]
    for i in sorted({i for i in names if names.count(i) > 1}):
        m.error('the id "%s" is used twice in flows and proposals, they share one name space' % i)


def key(x):
    return x.get("from"), x.get("to"), x.get("name")


def label(x):
    return "%s > %s \"%s\"" % (x.get("from"), x.get("to"), x.get("name"))


def check_service(m, s, area_ids, groups, ids):
    where = s["_file"]
    i = s.get("id")
    if not ID.fullmatch(i):
        m.error('%s: a service needs an "id" of small letters, digits and single dashes, not "%s"' % (where, i))
        return {}
    if i in ids:
        m.error('%s: service "%s" is already in %s' % (where, i, ids[i]["_file"]))
        return {}
    s.setdefault("name", i)
    if s.get("group"):
        if s["group"] not in groups:
            m.error('%s: service "%s": no group "%s" in atlas.json.%s' % (where, i, s["group"], near(s["group"], groups)))
        else:
            s.setdefault("area", groups[s["group"]])
            if s["area"] != groups[s["group"]]:
                m.error('%s: service "%s": group "%s" is in area "%s", not "%s"' % (where, i, s["group"], groups[s["group"]], s["area"]))
    if s.get("area") not in area_ids:
        m.error('%s: service "%s": needs an "area" or a "group" that atlas.json has.%s' % (where, i, near(s.get("area"), area_ids)))
    if not s.get("text"):
        m.warn('service "%s" has no text: say in one or two sentences what it does' % i)
    check_proof(m, s, 'service "%s"' % i)
    check_private(m, s, 'service "%s"' % i)
    return {i: s}


def check_api(m, x, ids, seen):
    where = x["_file"]
    missing = [k for k in ("from", "to", "kind", "name") if not x.get(k)]
    if missing:
        m.error("%s: API %s has no %s" % (where, label(x), ", ".join(missing)))
        return
    ok = True
    for end in ("from", "to"):
        if x[end] not in ids:
            m.error('%s: API %s: no service "%s".%s' % (where, label(x), x[end], near(x[end], ids)))
            ok = False
    if x["from"] == x["to"]:
        m.error("%s: API %s goes to itself. Leave out what happens inside one service" % (where, label(x)))
        ok = False
    x.setdefault("status", "live")
    if x["status"] not in STATUS:
        m.error('%s: API %s: status must be one of %s' % (where, label(x), ", ".join(STATUS)))
    if len(x.get("carries", "")) > 24:
        m.warn('API %s: "carries" is a label, keep it under 25 characters' % label(x))
    if x["status"] in ("live", "partial") and not x.get("proof"):
        m.warn("API %s has no proof in the code" % label(x))
    if key(x) in seen:
        m.error("%s: API %s is already in %s" % (where, label(x), seen[key(x)]["_file"]))
        ok = False
    if ok:
        seen[key(x)] = x
    check_proof(m, x, "API " + label(x))
    check_private(m, x, "API " + label(x))


def check_steps(m, f, ids, seen):
    where = f["_file"]
    for n, s in enumerate(f.get("steps", []), 1):
        a, b = s.get("from"), s.get("to")
        bad = [x for x in (a, b) if x not in ids]
        if bad:
            m.error('%s: step %d: no service "%s".%s' % (where, n, bad[0], near(bad[0], ids)))
            continue
        between = [k[2] for k in seen if k[:2] == (a, b)]
        if not s.get("api") and len(between) == 1:
            s["api"] = between[0]
        if (a, b, s.get("api")) not in seen:
            back = [k[2] for k in seen if k[:2] == (b, a)]
            hint = ' From %s to %s there is: %s.' % (a, b, "; ".join('"%s"' % x for x in between)) if between else \
                ' The facts have it the other way round (%s > %s).' % (b, a) if back else \
                ' The facts have no API from %s to %s.' % (a, b)
            if s.get("api"):
                m.error('%s: step %d: no API "%s".%s' % (where, n, s["api"], hint))
            elif between:
                m.error('%s: step %d: say which one with "api".%s' % (where, n, hint))
            else:
                m.error('%s: step %d:%s' % (where, n, hint))


def check_proof(m, x, what):
    for p in x.get("proof") or []:
        if not PROOF.match(p):
            m.error('%s: %s: proof "%s" must look like repo/path/file.go:12@abc1234' % (x["_file"], what, p))
    if not all("line" in e or "body" in e for e in x.get("example", [{"body": ""}])) or x.get("example") == []:
        m.error('%s: %s: every message of an example has a "line", a "body" or both' % (x["_file"], what))


def check_private(m, x, what):
    text = json.dumps({k: v for k, v in x.items() if k not in ("proof", "_file")}, ensure_ascii=False)
    for name, pattern in SECRET:
        hit = pattern.search(text)
        if hit:
            m.error("%s: %s: looks like %s (%s…). Use a made-up value that says so, such as %s" % (
                x["_file"], what, name, hit.group()[:8], "ada@example.com" if "email" in name else "example-token"))
