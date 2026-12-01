"""Render a cover banner for each guide in _guide-src/.

Each banner is laid out as HTML with the site's own tokens and fonts, shot
with headless Chrome at 1200x630, then saved as WebP into images/blog/.
1200x630 is the Open Graph size, so the same file is the article's cover
and its social preview.

    python _tools/build_banners.py            # only missing banners
    python _tools/build_banners.py --force    # redraw all of them

Needs Chrome and Pillow. Skips cleanly, with a message, if Chrome is absent.
"""
import base64
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_guide-src"
IMG = ROOT / "images"
OUT = IMG / "blog"
W, H = 1200, 630

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

# Per actor: the accent that tints the banner, and the logo beside the title.
ACCENTS = {
    "search":    ("#f3dfa2", "#f7e9bd", "amazon-search-scraper.webp"),
    "ads":       ("#f4c3ad", "#f8d7c8", "amazon-ads-scraper.webp"),
    "rank":      ("#bfdcc8", "#d4e8da", "amazon-keyword-rank-tracker.webp"),
    "product":   ("#f3dfa2", "#f7e9bd", "amazon-product-scraper.webp"),
    "jobs":      ("#bcd9ee", "#d3e7f4", "linkedin-glassdoor-jobs-scraper.webp"),
    "glassdoor": ("#d2c6f1", "#e2daf7", "glassdoor-jobs-scraper.webp"),
    "keyword":   ("#bfdcc8", "#d4e8da", "keyword-demand-scraper.webp"),
}

TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;1,9..144,600&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ width: {w}px; height: {h}px; overflow: hidden; background: #f3ede4;
         font-family: "Plus Jakarta Sans", system-ui, sans-serif; color: #2a2433; }}
  .card {{ position: absolute; inset: 26px; border-radius: 40px; background: #fbf7f1;
           box-shadow: 14px 16px 32px rgba(120,96,72,.18); overflow: hidden;
           padding: 58px 64px; display: flex; flex-direction: column; justify-content: center; }}
  .blob {{ position: absolute; border-radius: 50%; filter: blur(2px); }}
  .b1 {{ width: 420px; height: 420px; right: -130px; top: -150px; background: {accent}; opacity: .55; }}
  .b2 {{ width: 300px; height: 300px; right: 90px; bottom: -170px; background: {accent2}; opacity: .5; }}
  .b3 {{ width: 190px; height: 190px; left: -90px; bottom: -70px; background: #d2c6f1; opacity: .35; }}
  .inner {{ position: relative; z-index: 2; max-width: 820px; }}
  .eyebrow {{ display: inline-block; font-size: 17px; font-weight: 700; letter-spacing: .14em;
              text-transform: uppercase; color: #6e6676; margin-bottom: 26px; }}
  h1 {{ font-family: Fraunces, Georgia, serif; font-weight: 600; font-size: {size}px;
        line-height: 1.1; letter-spacing: -.01em; }}
  h1 em {{ font-style: italic; color: #6250d6; }}
  .foot {{ position: absolute; left: 64px; right: 64px; bottom: 50px; z-index: 2;
           display: flex; align-items: center; gap: 18px; }}
  .logo {{ width: 60px; height: 60px; border-radius: 18px; background: #fff; padding: 5px;
           box-shadow: 6px 7px 14px rgba(120,96,72,.16); }}
  .who {{ font-size: 19px; font-weight: 600; }}
  .who span {{ display: block; font-size: 16px; font-weight: 500; color: #6e6676; margin-top: 3px; }}
  .chip {{ margin-left: auto; font-size: 18px; font-weight: 700; color: #2a2433;
           background: {accent}; padding: 12px 24px; border-radius: 999px;
           box-shadow: 6px 7px 14px rgba(120,96,72,.16); white-space: nowrap; }}
</style></head>
<body>
  <div class="card">
    <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
    <div class="inner">
      <span class="eyebrow">{eyebrow}</span>
      <h1>{title}</h1>
    </div>
    <div class="foot">
      <img class="logo" src="{logo}" alt="">
      <div class="who">Divya Raj<span>scrapers.practicemysql.com</span></div>
      <div class="chip">{chip}</div>
    </div>
  </div>
</body></html>
"""


def find_chrome():
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    return shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")


def data_uri(path):
    mime = mimetypes.guess_type(path.name)[0] or "image/webp"
    return "data:%s;base64,%s" % (mime, base64.b64encode(path.read_bytes()).decode())


def title_size(text):
    n = len(re.sub(r"<[^>]+>", "", text))
    if n <= 44:
        return 68
    if n <= 62:
        return 58
    if n <= 80:
        return 50
    return 44


def main():
    force = "--force" in sys.argv
    chrome = find_chrome()
    if not chrome:
        print("Chrome not found; skipping banner rendering")
        return
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed; skipping banner rendering")
        return

    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="banners-"))
    profile = tmp / "profile"
    made = []

    for spec_path in sorted(SRC.glob("*.json")):
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        target = OUT / ("%s-cover.webp" % spec["slug"])
        if target.exists() and not force:
            continue
        accent, accent2, logo = ACCENTS[spec["actor"]]
        html = TEMPLATE.format(
            w=W, h=H, accent=accent, accent2=accent2,
            eyebrow=spec["eyebrow"].replace("·", "&middot;"),
            title=spec["title"], size=title_size(spec["title"]),
            logo=data_uri(IMG / logo), chip=spec["card_line"].split("·")[0].strip())
        page = tmp / ("%s.html" % spec["slug"])
        page.write_text(html, encoding="utf-8")
        shot = tmp / ("%s.png" % spec["slug"])
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--virtual-time-budget=5000", "--user-data-dir=%s" % profile,
            "--screenshot=%s" % shot, "--window-size=%d,%d" % (W, H),
            page.as_uri(),
        ], check=True, capture_output=True)
        Image.open(shot).convert("RGB").save(target, "WEBP", quality=86, method=6)
        made.append((target.name, target.stat().st_size))

    if not made:
        print("all banners already present (use --force to redraw)")
    else:
        for name, size in made:
            print("  %-52s %6.1f KB" % (name, size / 1024))
        print("rendered %d banners" % len(made))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
