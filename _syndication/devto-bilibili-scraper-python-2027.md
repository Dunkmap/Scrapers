---
title: How to Scrape Bilibili Comments and Danmaku with Python in 2027 (No Login, No API Key)
published: false
description: Bilibili has no official API. Here's how to download Bilibili comments, danmaku and video data with Python in 2027, without a login, and why -352 and -412 errors happen.
tags: python, webscraping, datascience, api
cover_image: https://scrapers.practicemysql.com/images/blog/bilibili-comments-scraper.webp
---

If you've tried to pull comments or danmaku (弹幕, bullet comments) from Bilibili with an old tutorial, you've probably hit `{"code": -352}` or `-412` and an empty response. Bilibili changed how its web endpoints work, and most code written before 2023 no longer runs.

This guide shows what works in 2027: how to download Bilibili comments and danmaku with Python, without logging in, and how to turn them into a dataset you can analyse.

## Is there an official Bilibili API?

No. Bilibili (哔哩哔哩, B站) has **no public API and no API key** for comments, danmaku, video stats or creator profiles. What people call "the Bilibili API" is the set of undocumented endpoints under `api.bilibili.com` that the website calls in your browser. Three things make them hard to use:

| Problem | What you see | What's going on |
|---|---|---|
| WBI signing | `-352` | Requests need a `w_rid` + `wts` signature built from rotating keys |
| Rate limiting | `-412` / "request was banned" | Your IP sent too much, too fast |
| Silent risk control | `code: 0` but no data | Bilibili returns a `v_voucher` instead of results |

You can implement all of that yourself ([here's how the `w_rid` signature works](https://scrapers.practicemysql.com/blog/bilibili-api)), or use a scraper that already handles it. This guide uses the second route, because it's the one that keeps working when Bilibili changes things.

## The best Bilibili scraper in 2027: what it returns

I maintain [Bilibili Scraper](https://apify.com/molded_mountainpass/bilibili-scraper?fpr=2untzw), which is open source ([GitHub](https://github.com/Dunkmap/Bilibili-Scraper)) and also runs as a hosted API on Apify. No login is needed for any of this:

- **Comments**, with full nested reply threads
- **Danmaku**, each with its playback second, colour and send date
- **Video stats**: views, likes, coins, favourites, shares
- **UP主 (creator) profiles**: followers, likes, level
- **Search results**, a creator's uploads, and the popular and ranking feeds

On the Apify free plan it costs $1 per 1,000 comments, $2 per 1,000 videos and $0.05 per 1,000 danmaku. Apify's $5 monthly free credit covers thousands of comments.

## Step 1: Install the client

```bash
pip install apify-client pandas
```

Get your API token from Apify Console → Settings → API & Integrations.

## Step 2: Download Bilibili comments without a login

```python
from apify_client import ApifyClient
import pandas as pd

client = ApifyClient("YOUR_APIFY_TOKEN")

run = client.actor("molded_mountainpass/bilibili-scraper").call(run_input={
    "mode": "comments",
    "startUrls": [{"url": "https://www.bilibili.com/video/BV1xx411c7mD"}],
    "maxCommentsPerVideo": 500,   # 0 = every comment
    "commentSort": "hot",         # or "time" for newest first
    "includeReplies": True,       # nested replies too
})

rows = list(client.dataset(run["defaultDatasetId"]).iterate_items())
df = pd.DataFrame(rows)
print(df[["content", "likes", "reply_count", "created_at"]].head())
df.to_csv("bilibili_comments.csv", index=False, encoding="utf-8-sig")
```

`utf-8-sig` matters: without it, Excel shows the Chinese text as garbage.

**Tip:** you can pass BV ids in `videoIds` instead of URLs, or a keyword in `searchQueries` to collect comments from every video a search returns. English keywords miss most Chinese videos, so set `"autoLocalize": True` to also search the Chinese name ("Genshin Impact" → "原神").

## Step 3: Download danmaku (bullet comments)

Danmaku are the comments that fly across the video, each pinned to a second in the video. Logged out, Bilibili serves them from two different endpoints that barely overlap: a lifetime sample and the most recent pool. Simple downloaders read one and miss a lot. The scraper merges both:

```python
run = client.actor("molded_mountainpass/bilibili-scraper").call(run_input={
    "mode": "danmaku",
    "startUrls": [{"url": "https://www.bilibili.com/video/BV1xx411c7mD"}],
    "danmakuSource": "both",   # merge lifetime sample + recent pool
    "maxDanmakuPerVideo": 0,   # everything Bilibili serves
})
danmaku = pd.DataFrame(client.dataset(run["defaultDatasetId"]).iterate_items())
```

On a 34-minute video that returned 5,416 danmaku rows without logging in. If danmaku is all you need, the dedicated [Bilibili Danmaku Scraper](https://apify.com/molded_mountainpass/bilibili-danmaku-scraper?fpr=2untzw) does only this. New to danmaku? [Here's what danmaku means and why it's such good data](https://scrapers.practicemysql.com/blog/what-is-danmaku).

## Step 4: Find a video's highlight from danmaku

Because every danmaku has a timestamp, a histogram of danmaku per 10 seconds shows exactly where viewers reacted:

```python
danmaku["bucket"] = (danmaku["time"] // 10) * 10  # "time" = playback position in seconds
peaks = danmaku.groupby("bucket").size().sort_values(ascending=False).head(5)
print(peaks)  # the 5 busiest 10-second windows
```

Each row also has `content` (the text), `color` and `ctime` (when it was sent), so you can read what people wrote at each peak.

## Step 5: Build a Bilibili dataset on a schedule

For monitoring a brand or topic:

1. Use `searchQueries` with your brand name (and `autoLocalize`).
2. Turn on `"onlyNewItems": True`, so each run returns only comments and videos you haven't seen, and you pay only for those.
3. Add an Apify Schedule (daily), and a webhook or the Google Sheets integration to land the rows where you need them.

You can also turn on `sentimentAnalysis` with your own free Groq key to label every comment and danmaku positive, neutral or negative, using a model that understands Bilibili slang.

## Bilibili scraper options compared

| Option | Cost | Handles WBI + risk control | Best for |
|---|---|---|---|
| Your own `requests` script | Free | You build and maintain it | Learning |
| Community Python libraries | Free | Partly; they can break | Tinkering |
| Open-source Bilibili Scraper | Free | Yes | Self-hosting |
| Hosted Bilibili Scraper (Apify) | Pay per result | Yes, plus proxy fallback | Datasets, scheduled monitoring |

There's a longer comparison of [8 Bilibili scrapers on Apify](https://scrapers.practicemysql.com/blog/best-bilibili-scraper-apify), and a full walkthrough in [how to scrape Bilibili comments with Python](https://scrapers.practicemysql.com/blog/scrape-bilibili-comments-python).

## No code? Use the extension

[Ultimate Data Scraper](https://scrapers.practicemysql.com/ultimate-scraper) is a free Chrome extension: open a Bilibili video, click Scrape, and download the comments or danmaku as Excel, CSV or JSON. It runs the same scraper on your Apify credit. ([Chrome Web Store](https://chromewebstore.google.com/detail/bannkninegedmjdhaodmcdhkidpdahod))

## FAQ

**Can I download Bilibili comments without an account?**
Yes. Comments, replies, danmaku, video stats, creators and search all work logged out. Only subtitles need a `SESSDATA` cookie.

**What does Bilibili error -352 mean?**
The request is missing a valid WBI signature, or looks automated. Re-sign it with fresh keys and slow down.

**What does -412 "request was banned" mean?**
Your IP is rate-limited. Back off, add delays, or switch IP. The hosted scraper escalates to proxies automatically.

**Is there a Bilibili API for Python?**
Not an official one. The open-source Bilibili Scraper works as a Python library, and the hosted version is callable from Python through `apify-client`, as shown above.

---

*I build scrapers for jobs, Amazon and Chinese platforms. All of them are at [scrapers.practicemysql.com](https://scrapers.practicemysql.com/). Apify links are referral links.*
