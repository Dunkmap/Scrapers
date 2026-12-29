"""Tell Bing, Yandex and other IndexNow engines about every URL in sitemap.xml.

Run after pushing changes (wait until GitHub Pages has deployed):
    python _tools/indexnow.py            # all sitemap URLs
    python _tools/indexnow.py /blog/x    # only these paths
The key file <key>.txt sits at the site root; IndexNow checks it to prove
the site is ours. The key is public by design, not a secret.
"""
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "scrapers.practicemysql.com"
SITE = "https://" + HOST
key_file = next(p for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", p.name))
KEY = key_file.stem

if len(sys.argv) > 1:
    urls = [SITE + (a if a.startswith("/") else "/" + a) for a in sys.argv[1:]]
else:
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))

body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=30) as r:
    print(r.status, "-", len(urls), "URLs sent to IndexNow")
