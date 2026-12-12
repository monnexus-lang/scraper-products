# Scraper Products

Three small Python command-line tools for collecting publicly visible listing
data into CSV/Excel for research:

| Tool | What it collects |
|---|---|
| `amazon_scraper.py` | Amazon search/product data: title, price, rating, review count, ASIN, URL |
| `google_maps_scraper.py` | Google Maps business listings: name, phone, website, address, rating, reviews |
| `youtube_scraper.py` | YouTube video data: title, URL, views, likes, comments, channel, duration |

## Usage

```bash
python amazon_scraper.py --query "wireless headphones" --pages 3
python google_maps_scraper.py --query "plumbers London" --limit 50
python youtube_scraper.py --query "python tutorial" --limit 30
```

Run any tool with `--help` for its full options. Output files are written
locally; generated CSV/Excel outputs are git-ignored by default.

## Responsible use

These tools are for lawful research on data you are entitled to access.
Websites' terms of service, robots directives, rate limits and privacy law
may restrict automated collection — including for Amazon, Google Maps and
YouTube. Check the current terms for each site before use, keep request
volumes low, do not collect or publish personal data (such as people's email
addresses) without a lawful basis, and prefer official APIs where available.
You are responsible for how you use the output.

## Licence

MIT — see `LICENSE`.
