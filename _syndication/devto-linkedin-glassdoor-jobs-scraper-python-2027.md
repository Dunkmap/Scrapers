---
title: How to Scrape LinkedIn and Glassdoor Jobs with Python in 2027 (No API Key, No Cookies)
published: false
description: LinkedIn has no public jobs API and Glassdoor closed theirs. Here's how to scrape LinkedIn and Glassdoor job postings, salaries and company data with Python in 2027, without cookies or an account.
tags: python, webscraping, career, datascience
cover_image: https://scrapers.practicemysql.com/images/blog/job-postings-data-cover.webp
---

Whether you're building a job board, tracking who's hiring for sales leads, benchmarking salaries or just automating your own job hunt, you hit the same wall: **LinkedIn has no public jobs API, and Glassdoor shut its public API years ago.**

This guide shows how to get LinkedIn and Glassdoor job postings into Python in 2027, with salary, skills, applicants and company data, without logging in, without cookies and without putting your LinkedIn account at risk.

## Is there a LinkedIn jobs API?

Not one you can use. LinkedIn's Job Posting API is for ATS partners who *post* jobs, not for reading them, and it needs partner approval. The other "free LinkedIn jobs APIs" on GitHub and npm either scrape the public job pages (which is what this guide does, more reliably) or ask for your `li_at` cookie, which can get your account restricted.

**Glassdoor:** the old public API is closed to new users. Job listings, salary ranges and company ratings are only on the website.

## The best LinkedIn jobs scraper in 2027: what you get

I maintain [LinkedIn Jobs Scraper + Glassdoor](https://apify.com/molded_mountainpass/linkedin-glassdoor-jobs-scraper?fpr=2untzw). It searches both sites in one run and removes duplicates, so the same job posted on LinkedIn and Glassdoor appears once. It reads only public pages, so **no cookies, no login, and no account risk**.

Per job you get: title, company, location, salary, job type, seniority, posted date, **applicant count**, skills, company size, industry and **Glassdoor company rating**. Turn on full details for the whole description and company profile.

Price on Apify's free plan: **$0.40 per 1,000 jobs** ($0.60 with full details). In my tests it pulled about 850 LinkedIn jobs in 87 seconds.

```bash
pip install apify-client pandas
```

## 1. Scrape LinkedIn and Glassdoor jobs with Python

```python
from apify_client import ApifyClient
import pandas as pd

client = ApifyClient("YOUR_APIFY_TOKEN")

run = client.actor("molded_mountainpass/linkedin-glassdoor-jobs-scraper").call(run_input={
    "keywords": ["data analyst", "business analyst"],
    "locations": ["New York", "India"],
    "sources": ["linkedin", "glassdoor"],
    "postedWithin": "week",          # 1h, 24h, week, month, any
    "maxItemsPerSource": 200,
    "strictTitleMatch": True,        # drop "Sales Engineer" when you asked for "Engineer"
    "excludeRecruitingAgencies": True,
})

jobs = pd.DataFrame(client.dataset(run["defaultDatasetId"]).iterate_items())
print(jobs[["source", "title", "company", "location", "salary",
            "applicants", "companyRating", "url"]].head(10))
jobs.to_csv("jobs.csv", index=False)
```

Filtered-out jobs (agencies, non-matching titles, internships) are never charged.

**Only LinkedIn?** Set `"sources": ["linkedin"]`. You can also paste a LinkedIn search URL you built on the site into `startUrls`.

## 2. Get only new jobs every morning

This is the setup most people actually want, for a daily job alert or a job board feed:

```python
run_input = {
    "keywords": ["react developer"],
    "locations": ["Bangalore"],
    "postedWithin": "24h",
    "onlyNewJobs": True,       # skip anything returned by earlier runs
    "onePerCompany": False,
}
```

Save that as an Apify Task, add a daily Schedule, and connect Google Sheets, Slack, email or a webhook. You pay only for jobs you haven't seen. There's also a ready-made [n8n workflow that puts new LinkedIn + Glassdoor jobs in Google Sheets every morning](https://community.n8n.io/t/get-new-linkedin-glassdoor-jobs-in-google-sheets-every-morning-no-login-no-duplicates/320897).

## 3. Let an AI match jobs to your resume

With your own free Groq key, the scraper scores every job against your resume and skips the weak matches before charging:

```python
run_input = {
    "aiQuery": "remote entry-level React jobs in India posted this week",
    "aiMatchProfile": open("resume.txt").read(),
    "aiMinMatchScore": 70,         # keep only good matches
    "groqApiKey": "YOUR_GROQ_KEY",
}
```

Each job then has `aiMatchScore` (0–100) and a one-line `aiMatchReason`.

## 4. Scrape Glassdoor salary data

For salaries, use the dedicated [Glassdoor Jobs Scraper](https://apify.com/molded_mountainpass/glassdoor-jobs-scraper?fpr=2untzw). It covers all 20 Glassdoor country sites and returns low, median and high pay for every job, with the source (employer-stated or Glassdoor estimate):

```python
run = client.actor("molded_mountainpass/glassdoor-jobs-scraper").call(run_input={
    "keywords": ["data analyst"],
    "locations": ["New York", "San Francisco", "Austin"],
    "employerSalaryOnly": True,    # only pay ranges the employer published
    "maxItems": 500,
})

gd = pd.DataFrame(client.dataset(run["defaultDatasetId"]).iterate_items())
print(gd.groupby("location")[["salaryMin", "salaryMedian", "salaryMax"]].median())
```

That gives you a live salary benchmark by city from this week's postings, rather than a year-old salary survey. More on that in [Glassdoor salary benchmarking](https://scrapers.practicemysql.com/blog/glassdoor-salary-data). Turn on `fetchDetails` for company size, revenue, industry, CEO and the culture and work-life-balance sub-ratings.

## What people build with this

- **Job postings datasets:** reproducible datasets for hiring-trend analysis. See [how to build one you can defend](https://scrapers.practicemysql.com/blog/job-postings-data).
- **Sales leads from hiring signals:** a company hiring five SDRs is about to buy sales tools. See [LinkedIn lead generation from job posts](https://scrapers.practicemysql.com/blog/linkedin-lead-generation-hiring-signals).
- **Companies hiring in a niche:** use `onlyNewCompanies` to get each company once. See [how to find companies hiring](https://scrapers.practicemysql.com/blog/find-companies-hiring).

## No code? Use the Chrome extension

[Jobs Exporter for LinkedIn & Glassdoor](https://scrapers.practicemysql.com/linkedin-jobs-exporter) is the best LinkedIn jobs scraper extension for job seekers. Open a LinkedIn or Glassdoor search, click Export, and get up to 10 pages of jobs in Excel, CSV or JSON, with salary, applicants, the full description and which skills match yours. ([Chrome Web Store](https://chromewebstore.google.com/detail/jobs-exporter-for-linkedi/igoagclnnnijnhgfjeecaaapdhcflkhk))

[Ultimate Data Scraper](https://scrapers.practicemysql.com/ultimate-scraper) does the same for LinkedIn, Glassdoor, Amazon and Bilibili pages, using the scrapers above. ([Chrome Web Store](https://chromewebstore.google.com/detail/bannkninegedmjdhaodmcdhkidpdahod))

## FAQ

**How do I scrape LinkedIn jobs for free?**
Apify's free plan includes $5 of credit a month, which is about 12,000 jobs at $0.40 per 1,000. No credit card is needed.

**Will scraping LinkedIn jobs get my account banned?**
Not with this approach. It reads the public job pages without logging in, so no account is involved at all.

**Can I scrape Glassdoor without an account?**
Yes. Job listings, salary ranges and company ratings are read from public search pages.

**Does it work outside the US?**
Yes. LinkedIn works worldwide, and Glassdoor covers all 20 of its country sites, including India, the UK, Germany, Canada and Australia.

---

*Full details, prices and 50 rows of real output: [LinkedIn Jobs Scraper + Glassdoor](https://scrapers.practicemysql.com/blog/linkedin-jobs-scraper-with-glassdoor) · [Glassdoor Jobs Scraper](https://scrapers.practicemysql.com/blog/glassdoor-jobs-scraper). More tools at [scrapers.practicemysql.com](https://scrapers.practicemysql.com/). Apify links are referral links.*
