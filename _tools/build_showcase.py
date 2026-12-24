"""Builds the scroll showcase (#shop) on the homepage from _samples/*.json.
Run: python _tools/build_showcase.py  (prices: edit ACTORS below)"""
import json, os, shutil, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sample(file, cols, n=3, need=None):
    d = json.load(open(f"{ROOT}/_samples/{file}.json", encoding="utf-8"))
    idx = [d["columns"].index(c) for c in cols]
    rows = [r for r in d["rows"] if all(r[i] not in (None, "None", "") for i in (need or []))]
    out = []
    for r in rows[:n]:
        out.append([("" if r[i] in (None, "None") else str(r[i])) for i in idx])
    return {"cols": cols, "rows": out}

A = "https://apify.com/molded_mountainpass/"
MK = ["amazon.com", "amazon.co.uk", "amazon.de", "amazon.in", "amazon.co.jp", "amazon.ca"]
ACTORS = [
  dict(id="linkedin-glassdoor-jobs-scraper", logo="linkedin-glassdoor-jobs-scraper", tint="sky",
       eyebrow="Jobs · LinkedIn + Glassdoor", title="LinkedIn + Glassdoor Jobs",
       desc="One search, two job boards. Salary, skills, company rating and applicants in one clean table.",
       chipLabel="Output", unit="jobs", start=0.00005,
       chips=[{"t": "Job cards", "p": 0.0004}, {"t": "With details", "p": 0.0006}],
       samples={"*": sample("linkedin-jobs-scraper-with-glassdoor", ["source", "title", "salary"])}),
  dict(id="glassdoor-jobs-scraper", logo="glassdoor-jobs-scraper", tint="sage",
       eyebrow="Jobs · Glassdoor", title="Glassdoor Jobs",
       desc="Salary low / median / high, ratings and skills from all 20 Glassdoor countries.",
       chipLabel="Output", unit="jobs", start=0,
       chips=[{"t": "Job cards", "p": 0.0004}, {"t": "With company details", "p": 0.0012}],
       samples={"*": sample("glassdoor-jobs-scraper", ["title", "company", "salaryMedian"])}),
  dict(id="amazon-search-scraper", logo="amazon-search-scraper", tint="butter",
       eyebrow="Amazon · Search", title="Amazon Search Scraper",
       desc="Every result on the search page, with organic rank, sponsored flags, stars and monthly sales.",
       chipLabel="Marketplace", unit="results", start=0.001, price=0.001,
       chips=[{"t": m} for m in MK],
       samples={"*": sample("amazon-search-scraper", ["organicRank", "title", "reviewsCount"])}),
  dict(id="amazon-ads-scraper", logo="amazon-ads-scraper", tint="peach",
       eyebrow="Amazon · Ads", title="Amazon Ads Scraper",
       desc="See who pays for your keyword: brand banners, video ads and sponsored products.",
       chipLabel="Marketplace", unit="ads", start=0.005, price=0.003,
       chips=[{"t": m} for m in MK],
       samples={"*": sample("amazon-ads-scraper", ["keyword", "adPlacement", "asin"])}),
  dict(id="amazon-keyword-rank-tracker", logo="amazon-keyword-rank-tracker", tint="lilac",
       eyebrow="Amazon · Rank tracking", title="Keyword Rank Tracker",
       desc="Where does your ASIN rank for each keyword? Organic rank and ad position, run after run.",
       chipLabel="Marketplace", unit="ranks found", start=0.005, price=0.01,
       qty=[10, 50, 100, 500, 1000], q0=2,
       chips=[{"t": m} for m in MK],
       samples={"*": sample("amazon-keyword-rank-tracker", ["organicRank", "asin", "title"], need=[1])}),
  dict(id="amazon-product-scraper", logo="amazon-product-scraper", tint="butter",
       eyebrow="Amazon · Products", title="Amazon Product Scraper",
       desc="Price, BSR, sellers, stock and the AI review summary for any ASIN in 24 marketplaces.",
       chipLabel="Output", unit="products", start=0.00005,
       chips=[{"t": "Full product", "p": 0.0045}, {"t": "From listings", "p": 0.0005}],
       samples={"*": sample("amazon-product-scraper", ["brand", "price", "stars"])}),
  dict(id="zhihu-hot-list-scraper", logo="zhihu-scraper", tint="sky",
       eyebrow="China · Zhihu 知乎", title="Zhihu Scraper",
       desc="Hot list, search, answers and comments from China's biggest Q&A site, in plain JSON.",
       chipLabel="Board", unit="rows", start=0, price=0.002,
       chips=[{"t": "Hot list"}, {"t": "Search"}, {"t": "Answers"}, {"t": "Comments"}],
       samples={"*": sample("zhihu-scraper", ["rank", "title", "heat_text"])}),
  dict(id="china-trending-scraper", logo="china-trending-scraper", tint="peach",
       eyebrow="China · Trending 热搜", title="China Trending Topics",
       desc="What China is searching right now: hot lists from 7 platforms in one run.",
       chipLabel="Platform", unit="topics", start=0, price=0.002,
       chips=[{"t": "Baidu"}, {"t": "Douyin"}, {"t": "Zhihu"}, {"t": "Bilibili"}, {"t": "Toutiao"}],
       samples={"*": sample("china-trending-topics-api", ["platform", "title", "heat"], n=5)}),
  dict(id="bilibili-scraper", logo="bilibili-scraper", tint="lilac",
       eyebrow="China · Bilibili B站", title="Bilibili Scraper",
       desc="Videos, comments, danmaku and creator stats from Bilibili. No login, no cookies.",
       chipLabel="Mode", unit="rows", start=0.001,
       chips=[{"t": "Comments", "p": 0.001, "s": "c"}, {"t": "Videos", "p": 0.002, "s": "v"},
              {"t": "Danmaku", "p": 0.00005, "s": "d"}, {"t": "Creators", "p": 0.002, "s": "v"}],
       samples={"c": sample("bilibili-comments-scraper-zh", ["content", "likes", "reply_count"]),
                "v": sample("scrape-bilibili-comments-python", ["title", "views", "likes"]),
                "d": sample("what-is-danmaku", ["time", "content", "color"])}),
  dict(id="bilibili-danmaku-scraper", logo="bilibili-danmaku-scraper", tint="sage",
       eyebrow="China · Danmaku 弹幕", title="Bilibili Danmaku Scraper",
       desc="Every bullet comment on a video, with its playback time, colour and send date.",
       chipLabel="Export", unit="danmaku", start=0.001, price=0.001,
       chips=[{"t": "JSON"}, {"t": "CSV"}, {"t": "Excel"}],
       samples={"*": sample("what-is-danmaku", ["time", "content", "ctime"])}),
]
ARTICLES = {'linkedin-glassdoor-jobs-scraper': 'linkedin-jobs-scraper-with-glassdoor', 'glassdoor-jobs-scraper': 'glassdoor-jobs-scraper', 'amazon-search-scraper': 'amazon-search-scraper', 'amazon-ads-scraper': 'amazon-ads-scraper', 'amazon-keyword-rank-tracker': 'amazon-keyword-rank-tracker', 'amazon-product-scraper': 'amazon-product-scraper', 'zhihu-hot-list-scraper': 'zhihu-scraper', 'china-trending-scraper': 'china-trending-topics-api', 'bilibili-scraper': 'scrape-bilibili-comments-python', 'bilibili-danmaku-scraper': 'what-is-danmaku'}

def money(v):
    return "$0" if v == 0 else ("$%.3f" % v if v < 0.1 else "$%.2f" % v)

def table(sm):
    e = html.escape
    def cell(c, v):
        sw = '<span class="sc-sw" style="background:%s"></span>' % e(v) if c == "color" else ""
        return '<td title="%s">%s%s</td>' % (e(v), sw, e(v))
    head = "<tr>" + "".join("<th>%s</th>" % e(c) for c in sm["cols"]) + "</tr>"
    body = "".join("<tr>" + "".join(cell(sm["cols"][i], v) for i, v in enumerate(r)) + "</tr>" for r in sm["rows"])
    return head, body

def card(a, i):
    e = html.escape
    qs = a.get("qty", [100, 1000, 5000, 10000, 50000, 100000]); q = qs[a.get("q0", 1)]
    p = a["chips"][0].get("p", a.get("price"))
    sm = a["samples"].get(a["chips"][0].get("s", "*")) or a["samples"]["*"]
    th, tb = table(sm)
    chips = "".join('<button type="button" class="sc-chip" role="radio" data-j="%d" aria-checked="%s" tabindex="%d">%s</button>'
                    % (j, "true" if j == 0 else "false", 0 if j == 0 else -1, e(c["t"])) for j, c in enumerate(a["chips"]))
    return f"""
          <article class="sc-card" id="shop-{a['id']}">
            <div class="sc-visual">
              <div class="sc-tile" style="--t:var(--{a['tint']})"><img class="sc-logo" src="images/{a['logo']}.webp" alt="{e(a['title'])} logo" width="116" height="116" loading="lazy"></div>
              <div class="sc-mini"><p>Real output <span>{i+1:02d}</span></p><table><thead>{th}</thead><tbody>{tb}</tbody></table></div>
            </div>
            <div class="sc-body">
              <p class="sc-eyebrow"><b>Live</b>{e(a['eyebrow'])}</p>
              <h3><a class="sc-title" href="/blog/{ARTICLES[a['id']]}">{e(a['title'])}</a></h3>
              <p class="sc-rate"><strong data-k="rate">{money(p*1000)}</strong> / 1,000 {e(a['unit'])}</p>
              <p class="sc-desc">{e(a['desc'])}</p>
              <div class="sc-ctrl">
                <span class="sc-lab" id="sc-l{i}">{e(a['chipLabel'])}</span>
                <div class="sc-chips" role="radiogroup" aria-labelledby="sc-l{i}">{chips}</div>
                <span class="sc-lab">How many</span>
                <div class="sc-buy">
                  <div class="sc-stepper">
                    <button type="button" data-d="-1" aria-label="Fewer {e(a['unit'])}">&minus;</button>
                    <output data-k="qty" aria-live="polite">{q:,} {e(a['unit'])}</output>
                    <button type="button" data-d="1" aria-label="More {e(a['unit'])}">+</button>
                  </div>
                  <span class="sc-est">&asymp; <b data-k="cost">{money(q*p + a['start'])}</b> per run</span>
                </div>
              </div>
              <a class="sc-cta" href="{e(a['url'])}">Try it on Apify <span aria-hidden="true">&rarr;</span></a>
              <p class="sc-fine">No login &middot; pay per result &middot; <a href="/blog/{ARTICLES[a['id']]}">Read the article</a></p>
            </div>
          </article>"""

for a in ACTORS:
    a["url"] = A + a["id"] + "?fpr=2untzw"
    a["article"] = "/blog/" + ARTICLES[a["id"]]

data = json.dumps([{k: v for k, v in a.items() if k not in ("desc", "eyebrow", "url")} for a in ACTORS],
                  ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
block = f"""<!-- showcase:start (made by _tools/build_showcase.py; edit there) -->
    <section id="shop">
      <div class="wrap">
        <div class="sc-head">
          <p class="kicker">Pick your data</p>
          <h2>See the data and the price before you run</h2>
          <p class="lead">Choose an option, set how many rows you need and see what a run costs. Each table is real output from a December 2026 run.</p>
        </div>
        <div class="sc-show">
          <div class="sc-stage-wrap" aria-hidden="true">
            <div class="sc-stage">
              <div class="sc-tile" id="sc-tile">
                <div class="sc-pill" id="sc-pill"></div>
                <div class="sc-count" id="sc-count"></div>
                <img class="sc-logo" id="sc-logo" alt="" width="180" height="180">
                <div class="sc-dots" id="sc-dots"></div>
              </div>
              <div class="sc-mini" id="sc-mini"><p>Real output <span id="sc-tag"></span></p><table><thead></thead><tbody></tbody></table></div>
            </div>
          </div>
          <div id="sc-cards">{"".join(card(a, i) for i, a in enumerate(ACTORS))}
          </div>
        </div>
        <p class="sc-note">Prices are Apify free-plan rates, checked 24 Dec 2026. Paid Apify plans pay less. The estimate includes the start fee for one run.</p>
      </div>
      <script type="application/json" id="sc-data">{data}</script>
    </section>
    <!-- showcase:end -->"""

p = f"{ROOT}/index.html"
s = open(p, encoding="utf-8").read()
if "<!-- showcase:start" in s:
    a0 = s.index("<!-- showcase:start"); a1 = s.index("<!-- showcase:end -->") + len("<!-- showcase:end -->")
    s = s[:a0] + block + s[a1:]
else:
    s = s.replace('<section id="scrapers">', block + '\n\n    <section id="scrapers">', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("showcase written:", len(ACTORS), "actors")
