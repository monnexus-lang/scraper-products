# 🏪 Scraper Products — Ready to Sell

Three professional Python web scrapers ready for client delivery.
Built by Jajjari Mosesdas — Available on PeoplePerHour / Fiverr

---

## 📦 Products & Pricing

| Product | Fiverr Price | PeoplePerHour Price | Delivery Time |
|---------|:------------:|:-------------------:|:-------------:|
| 🏪 **Amazon Product Scraper** | **$30** | **£25** | **12-24 hrs** |
| 📍 **Google Maps Business Finder** | **$40** | **£35** | **24 hrs** |
| 🎬 **YouTube Video Data Scraper** | **$25** | **£20** | **12-24 hrs** |
| 🎯 **All 3 Bundle** | **$75** | **£65** | **24-48 hrs** |

---

## 🏪 Amazon Product Scraper

**What the client gets:**
- CSV/Excel file with: Product Title, Price, Rating, Reviews Count, ASIN, URL
- Search results from Amazon UK (can be adjusted to any region)
- Up to 5 pages of results (adjustable)

**Sell as:** *"I will scrape Amazon product data for market research"*
**Price:** $30 / £25

```
Usage: python amazon_scraper.py --query "wireless headphones" --pages 3
```

---

## 📍 Google Maps Business Finder

**What the client gets:**
- CSV/Excel with: Business Name, Phone, Website, Address, Rating, Reviews
- Targeted local business data (e.g. "plumbers London", "estate agents Manchester")
- Up to 100 businesses per search

**Sell as:** *"I will extract Google Maps business leads for your marketing"*
**Price:** $40 / £35

```
Usage: python google_maps_scraper.py --query "plumbers London" --limit 50
```

---

## 🎬 YouTube Video Data Scraper

**What the client gets:**
- CSV/Excel with: Video Title, URL, Views, Likes, Comments, Channel, Duration
- Search results or full channel data
- Perfect for content research, competitor analysis, influencer outreach

**Sell as:** *"I will scrape YouTube video data for research"*
**Price:** $25 / £20

```
Usage: python youtube_scraper.py --query "python tutorial" --limit 30
```

---

## How To Fulfil An Order

1. **Client orders on Fiverr/PPH**
2. **Get their target** — ask for search query, URL, or specific requirements
3. **Run the scraper:**
   ```bash
   python amazon_scraper.py --query "client query" --pages 3 --format excel
   ```
4. **Check the output** — open the CSV/Excel, make sure it looks clean
5. **Send to client** — attach the file, done ✅

Typical turnaround: **under 30 minutes** per order.

---

## Add To Fiverr Gigs

Create these gigs on Fiverr right now:

**Gig 1:** *"I will scrape Amazon product data for market research"* — $30 basic
**Gig 2:** *"I will extract Google Maps business leads for you"* — $40 basic
**Gig 3:** *"I will scrape YouTube video data for content research"* — $25 basic
**Bundle:** Create a gig that offers all 3 as a package

---

## Quick Start Demo

Test each scraper to see it work:

```bash
cd C:\Users\moses\scraper-products

# Amazon - search for bluetooth speakers (1 page)
python amazon_scraper.py --query "bluetooth speaker" --pages 1 --format csv

# Google Maps - find gyms in London (10 results, browser will show)
python google_maps_scraper.py --query "gyms London" --limit 10 --visible

# YouTube - search for product reviews
python youtube_scraper.py --query "best wireless headphones 2026" --limit 10 --format csv
```
