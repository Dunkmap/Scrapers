"""Images for the dev.to articles: a cover (1000x420) per article plus charts and
tables drawn from real run output in _samples/. Writes to images/devto/.
    python _syndication/make_images.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "images", "devto"); os.makedirs(OUT, exist_ok=True)
F = "C:/Windows/Fonts/"
def font(name, size): return ImageFont.truetype(F + name, size)
SERIF, SERIFI, SANS, SANSB, SANSSB, MONO = "georgiab.ttf", "georgiaz.ttf", "segoeui.ttf", "segoeuib.ttf", "seguisb.ttf", "consola.ttf"
CJK = "msyh.ttc"
BG=(243,237,228); SURF=(251,247,241); INK=(42,36,51); MUTED=(110,102,118); PLUM=(58,47,72); PURPLE=(122,91,181); LINE=(226,217,205)
SKY=(188,217,238); BUTTER=(243,223,162); PEACH=(244,195,173); LILAC=(210,198,241); SAGE=(191,220,200)

def sample(slug):
    d = json.load(open(f"{ROOT}/_samples/{slug}.json", encoding="utf-8"))
    return d["columns"], d["rows"]

def logo(name, size, radius=20):
    lg = Image.open(f"{ROOT}/images/{name}.webp").convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size-1, size-1), radius=radius, fill=255)
    return lg, ImageChops.multiply(m, lg.split()[3])

def shadow_card(im, box, radius, fill, blur=14, off=(8,10), alpha=60):
    sh = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(sh)
    x0,y0,x1,y1 = box; d.rounded_rectangle((x0+off[0],y0+off[1],x1+off[0],y1+off[1]), radius=radius, fill=(120,96,72,alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); im.paste(sh, (0,0), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, radius=radius, fill=fill)

def fit(draw, text, f, maxw):
    if draw.textlength(text, font=f) <= maxw: return text
    while text and draw.textlength(text + "…", font=f) > maxw: text = text[:-1]
    return text.rstrip() + "…"

def blobs(im, a, b):
    bl = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(bl)
    W, H = im.size
    d.ellipse((W-260, -170, W+150, 230), fill=a + (150,)); d.ellipse((-150, H-170, 170, H+150), fill=b + (160,))
    bl = bl.filter(ImageFilter.GaussianBlur(8)); im.paste(bl, (0,0), bl)

# ---------------------------------------------------------------- covers
def cover(fname, kicker, lines, accent_line, logos, tints, blob_a, blob_b, chips):
    W, H = 1000, 420
    im = Image.new("RGB", (W, H), BG); blobs(im, blob_a, blob_b); dr = ImageDraw.Draw(im)
    dr.text((56, 48), kicker.upper(), font=font(SANSB, 17), fill=PURPLE)
    y = 82
    for t in lines:
        dr.text((56, y), t, font=font(SERIF, 44), fill=INK); y += 56
    dr.text((56, y), accent_line, font=font(SERIFI, 44), fill=PURPLE); y += 74
    x = 56
    for c in chips:
        f = font(SANSB, 17); w = dr.textlength(c, font=f) + 30
        dr.rounded_rectangle((x, y, x+w, y+36), radius=18, fill=SURF, outline=LINE)
        dr.text((x+w/2, y+18), c, font=f, fill=INK, anchor="mm"); x += w + 10
    # logo tiles, staggered
    n = len(logos); size = 112 if n <= 2 else 96
    pos = {1: [(790, 150)], 2: [(720, 95), (840, 215)], 3: [(700, 70), (830, 150), (720, 250)],
           4: [(700, 70), (830, 70), (700, 200), (830, 200)]}[n]
    for (px, py), name, t in zip(pos, logos, tints):
        shadow_card(im, (px, py, px+size+24, py+size+24), 28, t)
        lg, m = logo(name, size); im.paste(lg, (px+12, py+12), m)
    ImageDraw.Draw(im).text((W-40, H-28), "scrapers.practicemysql.com", font=font(SANS, 16), fill=MUTED, anchor="rm")
    im.save(os.path.join(OUT, fname), optimize=True)

cover("cover-best-scrapers-2027.png", "The 2027 list · 10 scrapers + 1 extension",
      ["The best web", "scrapers of 2027"], "jobs, Amazon & China",
      ["linkedin-glassdoor-jobs-scraper", "amazon-search-scraper", "bilibili-scraper", "china-trending-scraper"],
      [SKY, BUTTER, LILAC, PEACH], PEACH, SAGE, ["No login", "Pay per result", "Python API"])
cover("cover-bilibili-python.png", "Bilibili · Python · 2027",
      ["Scrape Bilibili", "comments & danmaku"], "without logging in",
      ["bilibili-scraper", "bilibili-danmaku-scraper"], [LILAC, SKY], LILAC, SKY, ["No API key", "No -352 / -412", "弹幕 included"])
cover("cover-amazon-python.png", "Amazon · Python · 2027",
      ["Scrape Amazon:", "products, BSR, rank"], "and ads, no Amazon API",
      ["amazon-search-scraper", "amazon-product-scraper", "amazon-keyword-rank-tracker", "amazon-ads-scraper"],
      [BUTTER, PEACH, LILAC, SAGE], BUTTER, PEACH, ["20+ marketplaces", "JSON / CSV", "Pay per row"])
cover("cover-jobs-python.png", "LinkedIn + Glassdoor · Python · 2027",
      ["Scrape LinkedIn &", "Glassdoor jobs"], "no API key, no cookies",
      ["linkedin-glassdoor-jobs-scraper", "glassdoor-jobs-scraper"], [SKY, SAGE], SKY, SAGE, ["Salaries", "Applicants", "$0.40 / 1,000"])

# ---------------------------------------------------------------- output tables
def table_image(fname, title, subtitle, cols, rows, widths, cjk=False, swatch_col=None, right=()):
    pad, rowh, headh = 36, 46, 46
    W = pad*2 + sum(widths) + 24
    H = 130 + headh + rowh*len(rows) + 56
    im = Image.new("RGB", (W, H), BG); dr = ImageDraw.Draw(im)
    dr.text((pad, 30), title, font=font(SERIF, 28), fill=INK)
    dr.text((pad, 72), subtitle, font=font(SANS, 17), fill=MUTED)
    box = (pad, 112, W-pad, 112 + headh + rowh*len(rows) + 12)
    shadow_card(im, box, 22, SURF); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((box[0], box[1], box[2], box[1]+headh), radius=22, fill=PLUM)
    dr.rectangle((box[0], box[1]+headh-22, box[2], box[1]+headh), fill=PLUM)
    fh = font(MONO, 16); fc = font(CJK if cjk else SANS, 17)
    x = box[0] + 12
    for c, w in zip(cols, widths):
        dr.text((x+10, box[1]+headh/2), fit(dr, c, fh, w-20), font=fh, fill=(251,247,241), anchor="lm"); x += w
    for i, r in enumerate(rows):
        y = box[1] + headh + i*rowh
        if i % 2: dr.rectangle((box[0]+1, y, box[2]-1, y+rowh), fill=(246,241,234))
        x = box[0] + 12
        for j, (v, w) in enumerate(zip(r, widths)):
            v = "" if v in (None, "None") else str(v)
            tx = x + 10
            if swatch_col is not None and j == swatch_col and v.startswith("#"):
                dr.rounded_rectangle((tx, y+rowh/2-8, tx+16, y+rowh/2+8), radius=4, fill=v, outline=LINE); tx += 24
            t = fit(dr, v, fc, w-20 - (tx-x-10))
            if j in right: dr.text((x+w-10, y+rowh/2), t, font=fc, fill=INK, anchor="rm")
            else: dr.text((tx, y+rowh/2), t, font=fc, fill=INK, anchor="lm")
            x += w
    dr.text((W-pad, H-26), "Real run output · scrapers.practicemysql.com", font=font(SANS, 15), fill=MUTED, anchor="rm")
    im.save(os.path.join(OUT, fname), optimize=True)

# Amazon search results
c, rows = sample("amazon-search-scraper")
pick = ["organicRank", "asin", "title", "stars", "reviewsCount", "estimatedMonthlySales"]
sel = [[r[c.index(k)] for k in pick] for r in rows if r[c.index("type")] == "result" and r[c.index("organicRank")] not in (None, "None")][:8]
table_image("amazon-search-output.png", 'Amazon search: "wireless earbuds"', "Organic rank, reviews and monthly sales estimate, straight from the search page",
            pick, sel, [110, 150, 420, 80, 130, 200], right=(0, 3, 4))

# Rank tracker
c, rows = sample("amazon-keyword-rank-tracker")
pick = ["searchQuery", "asin", "organicRank", "page", "title", "changeType"]
sel = [[r[c.index(k)] for k in pick] for r in rows if r[c.index("asin")] not in (None, "None") and r[c.index("organicRank")] not in (None, "None")][:7]
table_image("amazon-rank-output.png", "Where each ASIN ranks, per keyword", "One row per ASIN found, with its organic rank and the change since the last run",
            pick, sel, [190, 150, 120, 70, 360, 120], right=(2, 3))

# Jobs: LinkedIn + Glassdoor
c, rows = sample("linkedin-jobs-scraper-with-glassdoor")
pick = ["source", "title", "company", "location", "salary", "applicants"]
sel = [[r[c.index(k)] for k in pick] for r in rows][:8]
table_image("jobs-output.png", "LinkedIn + Glassdoor jobs, one dataset", "Both boards in one run, duplicates removed, salary and applicants included",
            pick, sel, [110, 260, 200, 150, 250, 110], right=(5,))

# Bilibili videos + comments (public text only; no usernames or IDs of commenters)
c, rows = sample("scrape-bilibili-comments-python")
pick = ["title", "category", "duration", "views", "likes", "danmaku"]
sel = [[r[c.index(k)] for k in pick] for r in rows][:7]
table_image("bilibili-videos-output.png", "Bilibili video stats, no login", "Views, likes and danmaku count for each video, as JSON, CSV or Excel",
            pick, sel, [400, 120, 100, 130, 110, 100], cjk=True, right=(2, 3, 4, 5))
c, rows = sample("bilibili-comments-scraper-zh")
pick = ["content", "likes", "reply_count", "created_at"]
bad = ("败坏", "死", "骂", "垃圾", "滚")
sel = [[r[c.index(k)] for k in pick] for r in rows if not any(b in str(r[c.index("content")]) for b in bad)][:7]
table_image("bilibili-comments-output.png", "Bilibili comments, with reply counts", "Top-level comments from one video, hottest first. Replies come as their own rows.",
            pick, sel, [560, 90, 120, 220], cjk=True, right=(1, 2))

# ---------------------------------------------------------------- salary range chart (Glassdoor)
c, rows = sample("glassdoor-jobs-scraper")
num = lambda v: float(str(v).replace(",", ""))
pts = []
for r in rows:
    g = lambda k: r[c.index(k)]
    if g("salaryPeriod") != "year" or g("salaryCurrency") != "USD" or g("salaryMin") in (None, "None"): continue
    t = g("title"); comp = g("company")
    if len(t) > 34: continue
    pts.append((f"{t} · {comp.split(' ')[0].rstrip(',')}", num(g("salaryMin")), num(g("salaryMedian")), num(g("salaryMax"))))
pts = sorted(pts, key=lambda p: -p[2])[:9]
W, H = 1100, 150 + 52*len(pts) + 70
im = Image.new("RGB", (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((40, 30), "What employers advertise: Glassdoor salary ranges", font=font(SERIF, 28), fill=INK)
dr.text((40, 72), "Low, median and high pay per job, New York area, from one run of Glassdoor Jobs Scraper", font=font(SANS, 17), fill=MUTED)
shadow_card(im, (40, 112, W-40, H-60), 22, SURF); dr = ImageDraw.Draw(im)
lo, hi = 60000, 240000; x0, x1 = 440, W-90
sx = lambda v: x0 + (v-lo)/(hi-lo)*(x1-x0)
for k in range(lo, hi+1, 30000):
    dr.line((sx(k), 130, sx(k), H-84), fill=(236,229,218)); dr.text((sx(k), H-76), f"${k//1000}k", font=font(SANS, 14), fill=MUTED, anchor="mt")
for i, (lab, a, m, b) in enumerate(pts):
    y = 150 + i*52
    dr.text((64, y), fit(dr, lab, font(SANSSB, 17), 360), font=font(SANSSB, 17), fill=INK, anchor="lm")
    dr.rounded_rectangle((sx(a), y-9, sx(b), y+9), radius=9, fill=LILAC)
    dr.ellipse((sx(m)-9, y-9, sx(m)+9, y+9), fill=PURPLE)
    dr.text((sx(b)+10, y), f"${m/1000:.0f}k", font=font(SANSB, 15), fill=INK, anchor="lm")
dr.text((W-40, H-26), "Bar = low to high · dot = median · scrapers.practicemysql.com", font=font(SANS, 15), fill=MUTED, anchor="rm")
im.save(os.path.join(OUT, "glassdoor-salary-ranges.png"), optimize=True)

# ---------------------------------------------------------------- "which Amazon scraper" decision card
W, H = 1100, 470
im = Image.new("RGB", (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((40, 30), "Which Amazon scraper answers your question?", font=font(SERIF, 28), fill=INK)
cards = [("What's on the search page?", "Amazon Search Scraper", "$1 / 1,000 results", "amazon-search-scraper", BUTTER),
         ("Everything about a product?", "Amazon Product Scraper", "$4.50 / 1,000 products", "amazon-product-scraper", PEACH),
         ("Where does my ASIN rank?", "Keyword Rank Tracker", "$0.01 per ranked ASIN", "amazon-keyword-rank-tracker", LILAC),
         ("Who advertises on my keyword?", "Amazon Ads Scraper", "$3 / 1,000 ads", "amazon-ads-scraper", SAGE)]
cw = (W - 80 - 3*20) // 4
for i, (q, name, price, lg, t) in enumerate(cards):
    x = 40 + i*(cw+20); shadow_card(im, (x, 96, x+cw, H-50), 24, t); dr = ImageDraw.Draw(im)
    l, m = logo(lg, 84); im.paste(l, (x+22, 120), m)
    y = 225
    for line in [q[:len(q)//2+q[len(q)//2:].find(' ')+1].strip() if len(q) > 22 else q, q[len(q)//2+q[len(q)//2:].find(' ')+1:].strip() if len(q) > 22 else ""]:
        if line: dr.text((x+22, y), line, font=font(SERIF, 21), fill=INK); y += 30
    dr.text((x+22, y+18), name, font=font(SANSB, 17), fill=PLUM)
    dr.text((x+22, y+46), price, font=font(SANS, 16), fill=INK)
dr.text((W-40, H-22), "Free-plan prices on Apify, Jan 2027 · scrapers.practicemysql.com", font=font(SANS, 15), fill=MUTED, anchor="rm")
im.save(os.path.join(OUT, "amazon-which-scraper.png"), optimize=True)

print(sorted(os.listdir(OUT)))
