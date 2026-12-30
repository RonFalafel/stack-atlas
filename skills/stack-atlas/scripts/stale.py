"""Compares the facts with the code they came from: `stale` finds proof that has changed since it was read,
`show` prints the lines behind the facts, so that they can be checked."""
import re
import subprocess
import sys
from collections import Counter

import model


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else None


def words(text):
    return " ".join(text.split())


class Clones:
    def __init__(self, folder):
        if not folder.is_dir():
            sys.exit("%s is not a folder" % folder)
        self.folder, self.texts, self.changes = folder, {}, {}

    def has(self, repo, sha="HEAD"):
        key = (repo, sha)
        if key not in self.changes:
            names = git(self.folder / repo, "diff", "-z", "--name-only", "--no-renames", sha, "HEAD")
            self.changes[key] = None if names is None else set(names.split("\0"))
        return self.changes[key]

    def shallow(self, repo):
        return (git(self.folder / repo, "rev-parse", "--is-shallow-repository") or "").strip() == "true"

    def missing(self, m):
        """{repo: its proofs} for the repos that have no clone here. Stops when that is all of them."""
        want = Counter(model.PROOF.match(p)[1] for _, x in facts(m) for p in x.get("proof") or [])
        gone = {r: n for r, n in want.items() if self.has(r) is None}
        if want and len(gone) == len(want):
            sys.exit("no clone of any repo in %s. It must hold one folder for each repo, with the name that the proofs use: %s" % (self.folder, ", ".join(sorted(want))))
        return gone

    def lines(self, repo, sha, path):
        key = (repo, sha, path)
        if key not in self.texts:
            text = git(self.folder / repo, "show", "%s:%s" % (sha, path))
            self.texts[key] = None if text is None else text.splitlines()
        return self.texts[key]


def look(clones, proof):
    """(what is wrong or "", the lines) of one proof."""
    repo, path, a, b, sha = model.PROOF.match(proof).groups()
    a, b = int(a), int(b or a)
    if clones.has(repo) is None:
        return "no clone of %s" % repo, []
    if clones.has(repo, sha) is None:
        return "the clone does not have commit %s: run git fetch%s there" % (sha, " --unshallow" if clones.shallow(repo) else ""), []
    text = clones.lines(repo, sha, path)
    if text is None:
        return "there is no such file in that commit", []
    was = text[a - 1:b]
    if not any(l.strip() for l in was):
        return "nothing on that line, the file has %d lines" % len(text), []
    if path in clones.has(repo, sha):
        now = clones.lines(repo, "HEAD", path)
        if now is None:
            return "the file is gone", was
        if "\n".join(map(words, was)) not in "\n".join(map(words, now)):
            return "changed", was
    return "", was


OPENS = re.compile(r"\b(func|def|class|function|fn|interface|module|service|resource|route|location|const|kind|name)\b|[\w-]+:\s*$|\)\s*\{\s*$|=>\s*\{?\s*$")


def around(clones, proof):
    """The line that opens the block of this proof: which function it is in. In YAML all the keys above it."""
    repo, path, a, _, sha = model.PROOF.match(proof).groups()
    text = clones.lines(repo, sha, path) or []
    a, keys = int(a) - 1, []
    if a >= len(text):
        return ""
    deep = len(text[a]) - len(text[a].lstrip())
    for l in reversed(text[:a]):
        l = l.rstrip()
        indent, said = len(l) - len(l.lstrip()), l.strip()
        if not said or indent >= deep or said.startswith(("//", "#", "*", "/*", "--", "<!--")):
            continue
        if path.endswith((".yml", ".yaml")):
            key = re.match(r"(?:- )?([\w./\"'-]+):", said)
            if key:
                keys.insert(0, key[1])
                deep = indent
        elif OPENS.search(l) and not said.endswith(";"):
            return said
    return " > ".join(keys)


def facts(m):
    for x in m.services + m.apis:
        yield ("service " + x["id"] if "id" in x else "API " + model.label(x)), x


def main(m, folder):
    clones, count, bad = Clones(folder), 0, {}
    gone = clones.missing(m)
    for name, x in facts(m):
        for p in x.get("proof") or []:
            count += 1
            if model.PROOF.match(p)[1] in gone:
                continue
            why, was = look(clones, p)
            if why:
                bad.setdefault(name, []).append("%s  %s%s" % (p, why, ", was: " + words(" ".join(was))[:100] if was else ""))
    for name, items in sorted(bad.items()):
        print(name)
        for line in items:
            print("  " + line)
    for repo, n in sorted(gone.items()):
        print("no clone of %s in %s: %d not checked" % (repo, folder, n))
    print("%d proofs, %d to read again, in %d facts%s" % (count, sum(map(len, bad.values())), len(bad), ", %d not checked" % sum(gone.values()) if gone else ""))
    return 1 if bad or gone else 0


def show(m, folder, ids):
    known = {s["id"] for s in m.services}
    for i in ids:
        if i not in known:
            sys.exit('no service "%s".%s' % (i, model.near(i, known)))
    clones = Clones(folder)
    clones.missing(m)
    for name, x in facts(m):
        if ids and not {x.get("id"), x.get("from"), x.get("to")} & set(ids):
            continue
        extra = "" if "id" in x else "  (%s, %s)" % (x["kind"], x["status"])
        if "id" in x and not x.get("proof"):
            continue
        print("\n" + name + extra)
        if x.get("text"):
            print("  says: " + x["text"])
        for p in x.get("proof") or ["-"]:
            if p == "-":
                print("  no proof")
                continue
            why, was = look(clones, p)
            print("  %s%s" % (p.rsplit("@", 1)[0], "  !! " + why if why else ""))
            place = around(clones, p)
            if place:
                print("    in: " + place[:150])
            was = [l.expandtabs(4).rstrip() for l in was]
            left = min((len(l) - len(l.lstrip()) for l in was if l), default=0)
            for l in was[:15]:
                print("    | " + l[left:][:150])
            if len(was) > 15:
                print("    | … %d more lines. A proof is better when it is short" % (len(was) - 15))
