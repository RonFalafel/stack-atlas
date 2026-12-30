"""Pictures of an atlas page, taken with the Chrome that is installed. Needs the package playwright:
`uv run --with playwright python scripts/atlas.py shot DIR map board flow-checkout`"""
import json
import re
import sys


def main(folder, views, size="1600x900", dark=False, detail="detailed"):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("needs playwright. With uv: uv run --with playwright python %s" % " ".join(sys.argv))
    w, h = (int(x) for x in size.split("x"))
    out = folder / "shots"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": w, "height": h}, color_scheme="dark" if dark else "light", reduced_motion="reduce")
        page.add_init_script("try { localStorage.setItem('stack-atlas-look', %s) } catch {}" % json.dumps(json.dumps({"level": detail})))       # an empty page has no storage
        problems, missing = [], False
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: m.type == "error" and problems.append(m.text))
        for view in views:
            view = view.lstrip("#")
            page.goto("about:blank")
            page.goto((folder / "index.html").as_uri() + "#" + view)
            page.wait_for_function("document.querySelectorAll('.node').length > 0", timeout=10000)
            page.evaluate("document.fonts.ready")
            got = page.evaluate("decodeURIComponent(location.hash.slice(1))")
            style = view.split("--")[0]
            if view not in ("", "map", "main") and (got in ("", "map", "main") or style in ("board", "metro") and not page.evaluate("(v) => v in D.views", style)):
                missing = True
                names = page.evaluate("[...(['board', 'metro'].filter((v) => D.views[v])), ...D.flows.map((f) => 'flow-' + f.id), ...D.proposals.map((f) => 'proposal-' + f.id), ...D.missions.map((f) => 'mission-' + f.id)]")
                print('no view "%s". There are: map, %s, svc-<service id>, group-<id>, line-<from>--<to>. A flow takes --own or --map, then --<step>' % (view, ", ".join(names)))
                continue
            path = out / (re.sub(r"[^\w-]+", "-", view) + ("" if detail == "detailed" else "-" + detail) + ("" if size == "1600x900" else "-" + size) + ("-dark" if dark else "") + ".png")
            page.screenshot(path=str(path))
            print(path)
        browser.close()
    for t in sorted(set(problems)):
        print("page error: " + t)
    return 1 if problems or missing else 0
