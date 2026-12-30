"""Builds the three example atlases again and takes the pictures of the README.

    uv run --with playwright --with pillow python docs/pictures.py [NAME...]

Without names it makes all of them. The names are the functions with @picture below."""
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent
OUT = DOCS / "pictures"
ATLAS = DOCS.parent / "skills/stack-atlas/scripts/atlas.py"
EXAMPLES = ("harbor", "sock-shop", "supabase")
PICTURES = {}
FRAMES = 14                                              # pictures a second, in the moving one


def picture(make):
    PICTURES[make.__name__] = make
    return make


def open_page(browser, name, view="", dark=False, size=(1440, 810), scale=2, level="calm", moving=False):
    page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, color_scheme="dark" if dark else "light",
                            reduced_motion="no-preference" if moving else "reduce")
    page.add_init_script("localStorage.setItem('stack-atlas-look', %s)" % json.dumps(json.dumps({"level": level})))
    if moving:
        page.clock.install(time=0)
    page.goto((DOCS / name / "index.html").as_uri() + ("#" + view if view else ""))
    page.evaluate("document.fonts.ready")
    return page


def grab(page):
    return Image.open(io.BytesIO(page.screenshot())).convert("RGB")


def framed(img, dark, scale=2):
    """Round corners and a thin border, on nothing."""
    w, h = img.size
    big = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 24 * scale, fill=255)
    out = img.convert("RGBA")
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w - 1, h - 1), 12 * scale, outline="#3f4460" if dark else "#d6d8e6", width=max(1, round(scale)))
    out.putalpha(big.resize((w, h), Image.LANCZOS))
    return out


def save(img, name, dark, width=1800):
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    path = OUT / (name + ("-dark" if dark else "") + ".webp")
    img.save(path, quality=88, method=6)
    print("%s  %d KB" % (path.name, path.stat().st_size // 1024))


def still(browser, name, dark, *where, **more):
    save(framed(grab(open_page(browser, *where, dark=dark, **more)), dark), name, dark)


@picture
def hero(browser, dark):
    """The checkout of the made-up marketplace, played on the whole map. The clock of the page stands still between two pictures."""
    page = open_page(browser, "harbor", dark=dark, size=(1280, 720), scale=1.25, moving=True)
    page.clock.run_for(500)
    frames, times = [], []

    def take(ms):
        frame = grab(page)
        if frames and not ImageChops.difference(frames[-1], frame).getbbox():
            times[-1] += ms
        else:
            frames.append(frame)
            times.append(ms)
    tick = 1000 // FRAMES
    take(1500)
    page.evaluate("openFlow('checkout', 'map', 1)")
    for step in range(1, page.evaluate("flow.f.steps.length") + 1):
        if step > 1:
            page.evaluate("goStep(%d)" % step)
        for _ in range(int(1.35 * FRAMES)):
            page.clock.run_for(tick)
            take(tick)
    take(1400)
    frames = [framed(f, dark, 1.25) for f in frames]
    path = OUT / ("hero" + ("-dark" if dark else "") + ".webp")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times, loop=0, quality=72, method=4)
    print("%s  %d KB, %d frames, %.0f s" % (path.name, path.stat().st_size // 1024, len(frames), sum(times) / 1000))


@picture
def service(browser, dark):
    still(browser, "service", dark, "sock-shop", "svc-orders", size=(1280, 800))


@picture
def proposal(browser, dark):
    still(browser, "proposal", dark, "sock-shop", "proposal-parcel-tracking", size=(1280, 800))


@picture
def board(browser, dark):
    still(browser, "board", dark, "supabase", "board", size=(1280, 800))


@picture
def metro(browser, dark):
    still(browser, "metro", dark, "sock-shop", "metro", size=(1280, 800))


@picture
def levels(browser, dark):
    """The same 100 services at the four levels of detail."""
    shots = [grab(open_page(browser, "harbor", dark=dark, size=(1440, 810), level=n)) for n in ("clean", "calm", "detailed", "full")]
    w, h = 1000, round(1000 * 810 / 1440)
    sheet = Image.new("RGBA", (w * 2 + 40, h * 2 + 40), (0, 0, 0, 0))
    for i, shot in enumerate(shots):
        sheet.paste(framed(shot.resize((w, h), Image.LANCZOS), dark, 1.2), (i % 2 * (w + 40), i // 2 * (h + 40)))
    save(sheet, "levels", dark)


@picture
def cards(browser, dark):
    """For the demo site: the examples as they open."""
    for name in EXAMPLES:
        img = grab(open_page(browser, name, dark=dark, size=(1280, 800), scale=1)).resize((800, 500), Image.LANCZOS)
        img.save(OUT / (name + ("-dark" if dark else "") + ".webp"), quality=86, method=6)


@picture
def social(browser, dark):
    """The preview that a chat shows for the link. It has one theme and a fixed size."""
    if dark:
        return
    page = browser.new_page(viewport={"width": 1280, "height": 640})
    shot = (OUT / "harbor.webp").as_uri()
    (OUT / "social.html").write_text("""<body style="margin:0;height:640px;overflow:hidden;background:#f8f8fc;color:#16182b;font-family:ui-sans-serif,system-ui,sans-serif">
        <div style="position:absolute;left:72px;top:150px;width:440px"><img src="logo.svg" width="92"><h1 style="font-size:62px;margin:22px 0 14px;letter-spacing:-.02em">stack-atlas</h1>
        <p style="font-size:29px;line-height:1.35;margin:0;color:#3f4460">A map of your whole system, read from the code by your agent.</p></div>
        <img src="%s" style="position:absolute;left:570px;top:70px;width:900px;border:1px solid #d6d8e6;border-radius:16px;box-shadow:0 20px 60px #16182b26"></body>""" % shot, encoding="utf-8")
    page.goto((OUT / "social.html").as_uri())
    page.wait_for_timeout(200)
    page.screenshot(path=str(OUT / "social.png"))
    (OUT / "social.html").unlink()


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "logo.svg").write_bytes((DOCS.parent / "skills/stack-atlas/assets/logo.svg").read_bytes())
    sys.path.insert(0, str(DOCS.parent / "tests/data"))
    import market
    market.write(DOCS / "harbor")
    for name in EXAMPLES:
        subprocess.run([sys.executable, str(ATLAS), "build", str(DOCS / name)], check=True, stdout=subprocess.DEVNULL)
    names = sys.argv[1:] or list(PICTURES)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        for name in names:
            for dark in (False, True):
                PICTURES[name](browser, dark)
        browser.close()


if __name__ == "__main__":
    main()
