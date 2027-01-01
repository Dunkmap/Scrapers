---
title: How to Scrape Amazon with Python in 2027: Products, BSR, Keyword Rank and Ads (No Amazon API)
published: false
description: The best way to scrape Amazon in 2027. Python examples for product data, bestseller rank, search results, keyword rank tracking and sponsored ads, on 20+ marketplaces, without the Amazon API.
tags: python, webscraping, ecommerce, api
cover_image: https://scrapers.practicemysql.com/images/blog/amazon-rank-tracker-cover.webp
---

"Does Amazon have an API?" Yes, but probably not the one you want. The Product Advertising API is only for Amazon Associates, and you keep access only by sending referral sales. The Selling Partner API only covers your own seller account. Neither one gives you competitors' prices, bestseller ranks, search positions or ads at scale.

So most people scrape. This guide shows the approach that works in 2027: four small, single-purpose scrapers you call from Python, each returning clean JSON. You pick the one that matches the question instead of paying for 50 fields you don't need.

## Which Amazon scraper do you need?

| Your question | Scraper | Price (Apify free plan) |
|---|---|---|
| What's on the search page, and in what order? | [Amazon Search Scraper](https://scrapers.practicemysql.com/blog/amazon-search-scraper) | $1 / 1,000 results |
| Everything about these products: price, BSR, sellers | [Amazon Product Scraper](https://scrapers.practicemysql.com/blog/amazon-product-scraper) | $4.50 / 1,000 products |
| Where does **my** ASIN rank for each keyword? | [Amazon Keyword Rank Tracker](https://scrapers.practicemysql.com/blog/amazon-keyword-rank-tracker) | $0.01 per ranked ASIN |
| Who is advertising on my keywords? | [Amazon Ads Scraper](https://scrapers.practicemysql.com/blog/amazon-ads-scraper) | $3 / 1,000 ads |

They all work without an Amazon account, use residential proxies to avoid blocks, and cover 20 Amazon marketplaces (the product scraper covers 24).

```bash
pip install apify-client pandas
```

## 1. Scrape Amazon search results (with organic rank and sales estimates)

```python
from apify_client import ApifyClient
import pandas as pd

client = ApifyClient("YOUR_APIFY_TOKEN")

run = client.actor("molded_mountainpass/amazon-search-scraper").call(run_input={
    "searchQueries": ["wireless earbuds", "bluetooth headphones"],
    "country": "US",          # UK, DE, IN, JP, CA ... 20 marketplaces
    "maxResults": 200,
    "minStars": 4,            # Amazon's own "4 stars & up" filter
})

df = pd.DataFrame(client.dataset(run["defaultDatasetId"]).iterate_items())
print(df[["searchQuery", "organicRank", "asin", "title", "price",
          "stars", "reviewsCount", "estimatedMonthlySales", "isSponsored"]].head(10))
```

`organicRank` skips the ads, so it's the rank that reflects Amazon's algorithm. `positionOverall` is what shoppers actually see. Each row also carries badges (Best Seller, Amazon's Choice), "bought in past month" and a monthly sales estimate.

**Price tracking:** set `"monitoringMode": "changes"` and schedule it daily. Each run then returns (and charges for) only products whose price, coupon, rating or rank changed, with `priceDelta` and `rankDelta` columns. It's a cheap Amazon price tracker with no Python scheduler to maintain.

## 2. Scrape Amazon product pages (BSR, sellers, variants)

When you need the full product page, send the URLs or ASINs you care about to the product scraper:

```python
run = client.actor("molded_mountainpass/amazon-product-scraper").call(run_input={
    "categoryOrProductUrls": [
        {"url": "https://www.amazon.com/dp/B0D14N2QZF"},
        {"url": "https://www.amazon.com/s?k=mechanical+keyboard"},
    ],
    "maxItemsPerStartUrl": 50,
})

for p in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(p["asin"], p["price"], p["stars"], p.get("bestsellerRanks"))
```

You get 55 fields per product: bestseller ranks in every category (your **BSR tracker**), list price, stock, seller, "bought in past month", variants and Amazon's own AI review summary. Turn on `scrapeSellers` and `maxOffers` for every seller and their price, which is useful for Buy Box monitoring.

**Save money:** set `"scrapeProductDetails": False` to get only the listing data from a search page, at $0.50 per 1,000 instead of $4.50. A good pattern is to run search first, filter, then fetch full details only for the ASINs that matter.

## 3. Track Amazon keyword rank for your ASINs

Rank tracking tools usually charge a monthly subscription. This one charges $0.01 only when it finds your ASIN, so an ASIN on ten keywords costs about ten cents a day:

```python
run = client.actor("molded_mountainpass/amazon-keyword-rank-tracker").call(run_input={
    "searchQueries": ["wireless earbuds", "earbuds for running", "noise cancelling earbuds"],
    "asins": ["B0D8BZDPXB", "B0D3J85SX4"],   # yours and your competitors'
    "country": "US",
    "maxPages": 3,                           # ~top 48 organic results
    "monitoringMode": "all",                 # adds change since the last run
})

ranks = pd.DataFrame(client.dataset(run["defaultDatasetId"]).iterate_items())
print(ranks[["searchQuery", "asin", "organicRank", "page", "changeType", "rankDelta"]])
```

`rankDelta` is negative when you moved up. Schedule it daily in Apify and you have a free-to-run keyword rank history, organic and sponsored, with no subscription. Full guide: [Amazon rank tracker](https://scrapers.practicemysql.com/blog/amazon-rank-tracker).

## 4. See who advertises on your keywords

The [Amazon Ads Scraper](https://apify.com/molded_mountainpass/amazon-ads-scraper?fpr=2untzw) returns only the sponsored placements on a search page: sponsored products, sponsored video ads and headline brand banners with their featured ASINs, each with keyword, page and placement. You pay per ad, never for organic rows. It's the fastest way to do [Amazon PPC competitor research](https://scrapers.practicemysql.com/blog/amazon-ppc-competitor-research): group by brand and you see each competitor's paid footprint per keyword.

## Why not just use requests + BeautifulSoup?

You can, for a few pages. At any volume you'll run into the problems these scrapers already solve:

- **Blocks and CAPTCHAs:** Amazon blocks datacenter IPs quickly. You need residential proxies and retries.
- **20 layouts:** every marketplace differs a little, and Amazon runs A/B tests on the page.
- **Localised prices:** prices and delivery depend on the ZIP code. Set `deliveryZipCodes` (e.g. `{"US": "10001"}`) to get what a shopper in that city sees.
- **Maintenance:** selectors break every few weeks. Someone has to fix them, and here it's me, not you.

## No code? Use the Chrome extension

[Ultimate Data Scraper](https://scrapers.practicemysql.com/ultimate-scraper) is the easiest Amazon scraper Chrome extension: open any Amazon search or product page, click Scrape and download Excel, CSV or JSON. It picks the right scraper above and fills it in from the page. ([Chrome Web Store](https://chromewebstore.google.com/detail/bannkninegedmjdhaodmcdhkidpdahod))

## FAQ

**Is there a free Amazon product data API?**
Not an official one for competitor data. Apify's free plan includes $5 a month in credit, which covers about 5,000 search results or 1,000 full product pages with these scrapers.

**How do I find an Amazon product's BSR with Python?**
Use the product scraper above. `bestsellerRanks` lists the rank in every category, and scheduling it daily gives you BSR history.

**Can I scrape Amazon outside the US?**
Yes. Set `country` (UK, DE, FR, IT, ES, IN, JP, CA, AU and more) or paste a URL from that marketplace.

**How accurate are the sales estimates?**
They're derived from Amazon's own "bought in past month" badge where shown, so they're ranges, not exact units. They're good for comparing products and much better than guessing.

---

*I build scrapers for Amazon, job sites and Chinese platforms. All of them, with 50 rows of real output each, are at [scrapers.practicemysql.com](https://scrapers.practicemysql.com/). Apify links are referral links.*
