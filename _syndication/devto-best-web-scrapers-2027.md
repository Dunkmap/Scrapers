---
title: The Best Web Scrapers on Apify in 2027 (Jobs, Amazon, China) + the Chrome Extension That Runs Them
published: false
tags: webscraping, python, api, productivity
canonical_url: https://scrapers.practicemysql.com/
cover_image: https://scrapers.practicemysql.com/images/og-home.png
---

I build and maintain 10 scrapers on the Apify Store. They need no login and no cookies, charge per result, and export to JSON, CSV or Excel, or go straight into your code through the API. This is the 2027 list: what each one is best at, what it costs, and how to call it from Python.

All prices are Apify free-plan rates as of January 2027. Paid Apify plans pay less.

## The best scrapers in 2027, at a glance

| Scraper | Best for | Price (free plan) |
|---|---|---|
| [LinkedIn Jobs Scraper + Glassdoor](https://scrapers.practicemysql.com/blog/linkedin-jobs-scraper-with-glassdoor) | LinkedIn and Glassdoor jobs in one deduplicated dataset | $0.40 / 1,000 jobs |
| [Glassdoor Jobs Scraper](https://scrapers.practicemysql.com/blog/glassdoor-jobs-scraper) | Salary low/median/high and company ratings, 20 countries | $0.40 / 1,000 jobs |
| [Amazon Search Scraper](https://scrapers.practicemysql.com/blog/amazon-search-scraper) | Search results, organic rank, sales estimates, 20 marketplaces | $1 / 1,000 results |
| [Amazon Product Scraper](https://scrapers.practicemysql.com/blog/amazon-product-scraper) | 55 fields per product, sellers, offers, variants, 24 marketplaces | $4.50 / 1,000 products |
| [Amazon Ads Scraper](https://scrapers.practicemysql.com/blog/amazon-ads-scraper) | Only the ads: sponsored products, video ads, brand banners | $3 / 1,000 ads |
| [Amazon Keyword Rank Tracker](https://scrapers.practicemysql.com/blog/amazon-keyword-rank-tracker) | Your ASIN's organic and ad rank for every keyword | $0.01 per ranked ASIN |
| [Bilibili Scraper](https://scrapers.practicemysql.com/blog/scrape-bilibili-comments-python) | Bilibili comments, videos, danmaku and creators | from $1 / 1,000 comments |
| [Bilibili Danmaku Scraper](https://scrapers.practicemysql.com/blog/what-is-danmaku) | Every bullet comment on a video, with its playback time | $1 / 1,000 danmaku |
| [Zhihu Scraper](https://scrapers.practicemysql.com/blog/zhihu-scraper) | Zhihu hot list, search, answers and comments | $2 / 1,000 rows |
| [China Trending Topics API](https://scrapers.practicemysql.com/blog/china-trending-topics-api) | Baidu, Douyin, Zhihu, Bilibili and more hot lists in one run | $2 / 1,000 topics |

## Calling any of them from Python

Every scraper has the same shape: send an input, get dataset rows back. With the official client:

```python
# pip install apify-client
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")

run = client.actor("molded_mountainpass/amazon-search-scraper").call(run_input={
    "searchQueries": ["wireless earbuds"],
    "country": "US",
    "maxResults": 100,
})

for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(row["organicRank"], row["asin"], row["title"][:60])
```

Swap the actor name and input for any other scraper on the list. Each one's input is documented on its Apify page.

## Jobs: the best LinkedIn and Glassdoor scrapers in 2027

**[LinkedIn Jobs Scraper + Glassdoor](https://apify.com/molded_mountainpass/linkedin-glassdoor-jobs-scraper?fpr=2untzw)** searches both sites in one run and merges the results, so a job posted on both shows up once. You get salary ranges, skills, applicant counts and company ratings, plus an "only new jobs" mode built for daily schedules. It pulled about 850 LinkedIn jobs in 87 seconds in my tests. Full write-up: [LinkedIn jobs scraper with Glassdoor](https://scrapers.practicemysql.com/blog/linkedin-jobs-scraper-with-glassdoor).

**[Glassdoor Jobs Scraper](https://apify.com/molded_mountainpass/glassdoor-jobs-scraper?fpr=2untzw)** covers all 20 Glassdoor country sites and returns the low, median and high salary for each job, with company size, revenue, CEO and sub-ratings when you turn details on ($1.20 / 1,000). It's the one I use for [salary benchmarking from live postings](https://scrapers.practicemysql.com/blog/glassdoor-salary-data).

## Amazon: the best Amazon scrapers in 2027

Four scrapers, one job each, so you never pay for fields you don't need:

- **[Amazon Search Scraper](https://apify.com/molded_mountainpass/amazon-search-scraper?fpr=2untzw)**: every result on a search page with organic rank, sponsored flags, badges, "bought in past month" and a monthly sales estimate. It has a monitoring mode that returns only products whose price or rank changed. [Details](https://scrapers.practicemysql.com/blog/amazon-search-scraper).
- **[Amazon Product Scraper](https://apify.com/molded_mountainpass/amazon-product-scraper?fpr=2untzw)**: the full product page, with 55 fields, bestseller ranks, sellers, per-variant prices and Amazon's own AI review summary. [Details](https://scrapers.practicemysql.com/blog/amazon-product-scraper).
- **[Amazon Ads Scraper](https://apify.com/molded_mountainpass/amazon-ads-scraper?fpr=2untzw)**: an Amazon product ads scraper that returns only the sponsored placements, so you can see who bids on your keywords. [Details](https://scrapers.practicemysql.com/blog/amazon-ads-scraper).
- **[Amazon Keyword Rank Tracker](https://apify.com/molded_mountainpass/amazon-keyword-rank-tracker?fpr=2untzw)**: checks your ASINs against your keyword list and returns rank, page, ad position and the change since the last run. You pay only for ranks it finds. [Details](https://scrapers.practicemysql.com/blog/amazon-rank-tracker).

## China: the best Bilibili, Zhihu and trending-topic scrapers in 2027

Bilibili and Zhihu have no official public API, and their web endpoints need request signing (Bilibili's `w_rid`) and trip risk control fast. These scrapers handle that for you.

- **[Bilibili Scraper](https://apify.com/molded_mountainpass/bilibili-scraper?fpr=2untzw)**: comments with full reply threads, video stats, danmaku and creator profiles, with no login needed. It's open source too ([GitHub](https://github.com/Dunkmap/Bilibili-Scraper)). Read [why the Bilibili API returns -352 and -412](https://scrapers.practicemysql.com/blog/bilibili-api) and [how it stacks up in a comparison of 8 Bilibili scrapers](https://scrapers.practicemysql.com/blog/best-bilibili-scraper-apify).
- **[Bilibili Danmaku Scraper](https://apify.com/molded_mountainpass/bilibili-danmaku-scraper?fpr=2untzw)**: every bullet comment with its second in the video, which is how you find a video's highlight. [What danmaku is](https://scrapers.practicemysql.com/blog/what-is-danmaku).
- **[Zhihu Scraper](https://apify.com/molded_mountainpass/zhihu-hot-list-scraper?fpr=2untzw)**: the hot list, search, answers, articles and comments. It also runs as an MCP server for AI agents. [Details](https://scrapers.practicemysql.com/blog/zhihu-scraper).
- **[China Trending Topics API](https://apify.com/molded_mountainpass/china-trending-scraper?fpr=2untzw)**: hot lists from 7 Chinese platforms, including Baidu, Douyin, Zhihu, Bilibili and Toutiao, in one run. [Details](https://scrapers.practicemysql.com/blog/china-trending-topics-api).

## The best scraper Chrome extension in 2027

If you'd rather click than code, **[Ultimate Data Scraper](https://scrapers.practicemysql.com/ultimate-scraper)** turns the Amazon, LinkedIn, Glassdoor or Bilibili page you have open into a spreadsheet. It picks the right scraper from the list above, fills in the input from the page, runs it in the cloud and gives you Excel, CSV or JSON. It's free and uses your own Apify credit. [Install it from the Chrome Web Store](https://chromewebstore.google.com/detail/bannkninegedmjdhaodmcdhkidpdahod).

For job hunting, **[Jobs Exporter for LinkedIn & Glassdoor](https://scrapers.practicemysql.com/linkedin-jobs-exporter)** exports the search you have open, up to 10 pages, with salary, applicants, the full description and which skills match yours. [Chrome Web Store](https://chromewebstore.google.com/detail/jobs-exporter-for-linkedi/igoagclnnnijnhgfjeecaaapdhcflkhk).

## Try them

Apify's free plan includes $5 of monthly credit, which is enough to test every scraper here. All of them, with sample output from real runs, are listed at **[scrapers.practicemysql.com](https://scrapers.practicemysql.com/)**.

*Apify links above are referral links.*
