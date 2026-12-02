"""Render the README pictures from what build_page.py wrote into _render/, with headless Chromium:

    readme/map.png          the static map (click-through to the interactive one)
    readme/cards/<repo>.png one card per repository

    python src/render_readme.py                       render the pictures
    python src/render_readme.py --write A/README.md   also replace the block between the org-map markers in each README

Chromium: set CHROME to a chrome or chrome-headless-shell executable, or install Playwright's browsers
(python -m playwright install chromium-headless-shell); the newest one found there is used.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RENDER = ROOT / "_render"
OUT = ROOT / "readme"
SCALE = 2


def chrome() -> str:
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".cache")) / "ms-playwright"
    if not base.is_dir():
        base = Path.home() / ".cache" / "ms-playwright"
    found = sorted(base.glob("chromium_headless_shell-*/*/chrome-headless-shell*"), reverse=True)
    found = [p for p in found if p.suffix in (".exe", "")]
    if not found:
        sys.exit("No Chromium found: set CHROME or run: python -m playwright install chromium-headless-shell")
    return str(found[0])


def shot(page: Path, out: Path, w: int, h: int) -> Image.Image:
    cmd = [chrome(), "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           f"--force-device-scale-factor={SCALE}", "--default-background-color=00000000",
           f"--window-size={w},{h}", "--virtual-time-budget=20000", "--run-all-compositor-stages-before-draw",
           f"--screenshot={out}", page.resolve().as_uri()]
    subprocess.run(cmd, check=True, capture_output=True, timeout=180)
    return Image.open(out).convert("RGBA")


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "cards").mkdir(exist_ok=True)

    # the map: render tall, then trim to the poster's own edges (the page around it is transparent)
    im = shot(RENDER / "poster.html", RENDER / "poster_raw.png", 1250, 1100)
    bbox = im.getchannel("A").getbbox()
    im = im.crop(bbox)
    im.save(OUT / "map.png", optimize=True)
    print("map.png", im.size, f"{(OUT / 'map.png').stat().st_size / 1e3:.0f} kB")

    # the cards: one page, cropped per card
    spec = json.loads((RENDER / "cards.json").read_text(encoding="utf-8"))
    sheet = shot(RENDER / "cards.html", RENDER / "cards_raw.png", *spec["size"])
    total = 0
    for n, (x, y, w, h) in spec["boxes"].items():
        c = sheet.crop((x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE))
        p = OUT / "cards" / f"{n}.png"
        c.save(p, optimize=True)
        total += p.stat().st_size
    print(len(spec["boxes"]), "cards", f"{total / 1e3:.0f} kB")

    args = sys.argv[1:]
    if args and args[0] == "--write":
        block = (OUT / "snippet.md").read_text(encoding="utf-8").strip()
        pat = re.compile(r"<!-- org-map:start.*?<!-- org-map:end -->", re.S)
        for f in args[1:]:
            p = Path(f)
            s = p.read_text(encoding="utf-8")
            if not pat.search(s):
                print("no org-map markers in", p)
                continue
            p.write_text(pat.sub(lambda _: block, s), encoding="utf-8", newline="\n")
            print("updated", p)


if __name__ == "__main__":
    main()
