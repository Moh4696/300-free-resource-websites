#!/usr/bin/env python3
"""Render the README banner and the social preview image with Playwright.

    python3 scripts/render_images.py      # needs: pip install playwright && playwright install webkit

Writes docs/assets/banner.png (README header) and docs/assets/og.png (link previews),
both in the site's Riso Print look.
"""
import html
import json
import sys
from datetime import date
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build import INKS  # noqa: E402  same category inks as the site


def page(w, h, tools, cats, meta):
    n = len(tools)
    counts = {c["slug"]: sum(t["cat"] == c["slug"] for t in tools) for c in cats}
    big = sorted(cats, key=lambda c: (-counts[c["slug"]], cats.index(c)))[:6]
    blocks = "".join(
        f'<div class="blk" style="background:{INKS[c["ink"]][0]}"><span class="n">{cats.index(c) + 1:02d} · {counts[c["slug"]]}</span>'
        f'<b>{html.escape(c["short"])}</b><i>{counts[c["slug"]]}</i></div>'
        for c in big)
    free = sum(t["cost"] == "free" for t in tools)
    tier = sum(t["cost"] == "tier" for t in tools)
    oss = sum(t["oss"] for t in tools)
    grey = sum(t["cost"] == "grey" for t in tools)
    checked = meta.get("checked")
    day = date.fromisoformat(checked).strftime("%b %-d") if checked else ""
    s = h / 660  # scale everything from the banner size
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=DM+Mono:wght@500&display=swap" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: {w}px; height: {h}px; overflow: hidden; position: relative; color: #141414; font-family: "Bricolage Grotesque", sans-serif;
  background: #fbfaf7; background-image: radial-gradient(rgba(20,20,20,.08) 1px, transparent 1.3px); background-size: 7px 7px; }}
.wrap {{ position: absolute; inset: {int(54 * s)}px {int(60 * s)}px; display: grid; grid-template-columns: 1.15fr 1fr; gap: {int(46 * s)}px; align-items: center; }}
.logo {{ display: flex; align-items: center; gap: 12px; font-weight: 800; font-size: {int(24 * s)}px; letter-spacing: -.035em; margin-bottom: {int(30 * s)}px; }}
.logo i {{ width: {int(28 * s)}px; height: {int(28 * s)}px; border-radius: 50%; background: #ff3d2e; mix-blend-mode: multiply; box-shadow: {int(9 * s)}px 0 0 #2f56e8; margin-right: {int(9 * s)}px; }}
h1 {{ font-weight: 800; font-size: {int(126 * s)}px; line-height: .86; letter-spacing: -.055em; white-space: nowrap; }}
h1 .mis {{ display: block; color: #ff3d2e; mix-blend-mode: multiply; text-shadow: .052em .038em 0 rgba(47,86,232,.85); }}
h1 .sub {{ display: block; font-size: .56em; letter-spacing: -.045em; margin-top: .16em; }}
.hl {{ background: #ffd23f; padding: 0 .08em; -webkit-box-decoration-break: clone; mix-blend-mode: multiply; }}
.chips {{ display: flex; gap: {int(9 * s)}px; margin-top: {int(30 * s)}px; flex-wrap: wrap; }}
.chip {{ display: inline-flex; align-items: center; gap: 7px; padding: {int(6 * s)}px {int(13 * s)}px {int(6 * s)}px {int(10 * s)}px; border-radius: 999px; border: 2px solid #141414; background: #fff; font-weight: 700; font-size: {int(16 * s)}px; white-space: nowrap; }}
.chip span {{ width: {int(11 * s)}px; height: {int(11 * s)}px; border-radius: 50%; }}
.right {{ position: relative; }}
.blocks {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: {int(13 * s)}px; }}
.blk {{ position: relative; overflow: hidden; height: {int(150 * s)}px; border-radius: {int(18 * s)}px; padding: {int(14 * s)}px {int(16 * s)}px; display: flex; flex-direction: column; justify-content: space-between; mix-blend-mode: multiply; }}
.blk::after {{ content: ""; position: absolute; inset: 0; background-image: radial-gradient(rgba(20,20,20,.17) 1.1px, transparent 1.5px); background-size: 6px 6px;
  -webkit-mask-image: linear-gradient(140deg, transparent 42%, #000 100%); }}
.blk .n {{ font: 500 {int(13 * s)}px "DM Mono", monospace; }}
.blk b {{ position: relative; z-index: 1; font-weight: 800; font-size: {int(23 * s)}px; line-height: 1; letter-spacing: -.03em; max-width: 6.5em; }}
.blk i {{ position: absolute; right: 8px; bottom: {int(-16 * s)}px; font-style: normal; font-weight: 800; font-size: {int(88 * s)}px; line-height: 1; letter-spacing: -.06em; opacity: .2; }}
.sticker {{ position: absolute; z-index: 2; right: {int(-24 * s)}px; top: {int(-96 * s)}px; width: {int(122 * s)}px; height: {int(122 * s)}px; border-radius: 50%; background: #ffd23f; border: 2px solid #141414;
  display: grid; place-items: center; text-align: center; font-weight: 800; font-size: {int(16 * s)}px; line-height: 1.04; letter-spacing: -.02em; transform: rotate(-12deg); }}
.strip {{ display: flex; gap: 3px; height: {int(14 * s)}px; margin-top: {int(22 * s)}px; }}
.strip i {{ border-radius: 3px; mix-blend-mode: multiply; }}
.url {{ position: absolute; left: {int(60 * s)}px; right: {int(60 * s)}px; bottom: {int(26 * s)}px; display: flex; justify-content: space-between; font: 500 {int(14 * s)}px "DM Mono", monospace; color: #67635a; letter-spacing: .03em; }}
</style></head><body>
<div class="wrap">
  <div>
    <div class="logo"><i></i>free300</div>
    <h1><span class="mis">{n} free</span><span class="sub">websites <span class="hl">worth</span><br><span class="hl">knowing.</span></span></h1>
    <div class="chips">
      <span class="chip"><span style="background:#3ccf8e"></span>{free} free</span>
      <span class="chip"><span style="background:#ffd23f"></span>{tier} free tier</span>
      <span class="chip"><span style="background:#7b95ff"></span>{oss} open source</span>
      <span class="chip"><span style="background:#ff3d2e"></span>{grey} grey</span>
    </div>
  </div>
  <div class="right">
    {f'<div class="sticker">every link<br>checked<br>{day}</div>' if day else ''}
    <div class="blocks">{blocks}</div>
    <div class="strip">{"".join(f'<i style="flex:{counts[c["slug"]]};background:{INKS[c["ink"]][0]}"></i>' for c in cats)}</div>
  </div>
</div>
<div class="url"><span>{len(cats)} CATEGORIES · ONE HONEST LINE EACH</span><span>moh4696.github.io/300-free-resource-websites</span></div>
</body></html>"""




def main():
    tools = json.loads((ROOT / "data/tools.json").read_text(encoding="utf-8"))
    cats = json.loads((ROOT / "data/categories.json").read_text(encoding="utf-8"))
    meta_p = ROOT / "data/meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    out = ROOT / "docs/assets"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.webkit.launch()
        for name, (w, h) in {"banner.png": (1400, 660), "og.png": (1200, 630)}.items():
            pg = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if name == "banner.png" else 1)
            pg.set_content(page(w, h, tools, cats, meta), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(out / name))
            print("wrote", out / name)
        browser.close()


if __name__ == "__main__":
    main()
