#!/usr/bin/env python3
"""
Amazon Product Scraper — Ready to Sell
=========================================
Extracts product data from Amazon search results or product pages.

Output: CSV / Excel
Formats: Title, Price, Rating, Reviews, ASIN, URL, Availability

Usage:
    python amazon_scraper.py --query "wireless headphones" --pages 3
    python amazon_scraper.py --query "gaming chair" --output results.xlsx
    python amazon_scraper.py --urls urls.txt (one product URL per line)

Author: Jajjari Mosesdas — Available on PeoplePerHour / Fiverr
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime
from urllib.parse import quote_plus, urljoin

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing required packages...")
    os.system("pip install requests beautifulsoup4 lxml")
    import requests
    from bs4 import SoupStrainer

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
}

REQUEST_DELAY = 3
MAX_RETRIES = 3
TIMEOUT = 20


class AmazonScraper:
    """Scrape Amazon product data from search results or direct URLs."""

    BASE_URL = "https://www.amazon.co.uk"

    def __init__(self, query: str = None, pages: int = 3, urls: list = None):
        self.query = query
        self.pages = min(pages, 10)
        self.urls = urls or []
        self.products = []
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.errors = []

    def run(self):
        """Run the scraper based on input type."""
        if self.urls:
            print(f"Scraping {len(self.urls)} product URLs...")
            for url in self.urls:
                product = self.scrape_product_page(url)
                if product:
                    self.products.append(product)
                time.sleep(REQUEST_DELAY)
        elif self.query:
            print(f"Searching '{self.query}' ({self.pages} pages)...")
            for page in range(self.pages):
                url = self._build_search_url(page)
                print(f"  Page {page+1}/{self.pages}...", end=" ", flush=True)
                html = self._fetch(url)
                if not html:
                    print("FAILED")
                    continue
                found = self._parse_search_results(html)
                self.products.extend(found)
                print(f"{len(found)} products")
                if page < self.pages - 1:
                    time.sleep(REQUEST_DELAY)
        else:
            print("Error: Provide either --query or --urls")
            return

        print(f"\nTotal: {len(self.products)} products extracted")
        return self.products

    def scrape_product_page(self, url: str) -> dict | None:
        """Scrape a single Amazon product page."""
        html = self._fetch(url)
        if not html:
            return None
        soup = BeautifulSoup(html, "lxml")
        return self._extract_product(soup, url)

    def _build_search_url(self, page: int = 0) -> str:
        params = {
            "k": self.query,
            "page": page + 1,
            "ref": f"sr_pg_{page+1}",
        }
        qs = "&".join(f"{k}={quote_plus(str(v))}" for k, v in params.items())
        return f"{self.BASE_URL}/s?{qs}"

    def _fetch(self, url: str) -> str | None:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = self.session.get(url, timeout=TIMEOUT)
                resp.raise_for_status()
                return resp.text
            except Exception as e:
                self.errors.append(f"[{attempt}/{MAX_RETRIES}] {url}: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(REQUEST_DELAY * attempt)
        return None

    def _parse_search_results(self, html: str) -> list[dict]:
        """Parse product cards from search results page."""
        soup = BeautifulSoup(html, "lxml")
        products = []
        scraped_at = datetime.now().isoformat(timespec="seconds")

        # Find product containers
        cards = (
            soup.select("[data-component-type='s-search-result']")
            or soup.select(".s-result-item")
            or soup.select("[data-asin]")
        )

        for card in cards:
            try:
                product = self._extract_search_card(card, scraped_at)
                if product and product.get("title"):
                    products.append(product)
            except Exception as e:
                self.errors.append(f"Parse error: {e}")

        return products

    def _extract_search_card(self, card, scraped_at: str) -> dict | None:
        """Extract product data from a search result card."""
        # Title
        title_el = (
            card.select_one("h2 a span")
            or card.select_one("h2 a")
            or card.select_one("[data-attribute]")
        )
        if not title_el:
            return None
        title = title_el.get_text(strip=True)

        # ASIN
        asin = card.get("data-asin", "")

        # URL
        link_el = card.select_one("h2 a") or card.select_one("a.a-link-normal")
        rel_url = link_el.get("href", "") if link_el else ""
        url = urljoin(self.BASE_URL, rel_url) if rel_url else ""

        # Price
        price_el = (
            card.select_one(".a-price .a-offscreen")
            or card.select_one(".a-price-whole")
            or card.select_one("[data-a-size] .a-offscreen")
        )
        price = price_el.get_text(strip=True) if price_el else ""

        # Rating
        rating_el = card.select_one("[data-csa-c-type='component'] .a-icon-alt")
        rating = rating_el.get_text(strip=True).split()[0] if rating_el else ""

        # Number of reviews
        review_el = card.select_one("[data-csa-c-type='component'] .a-size-small .a-size-base")
        if not review_el:
            review_el = card.select_one("a.a-size-small .a-size-base")
        reviews = review_el.get_text(strip=True) if review_el else ""

        # Availability
        avail_el = card.select_one(".a-text-success")
        availability = avail_el.get_text(strip=True) if avail_el else "Usually dispatched"

        return {
            "title": title,
            "asin": asin,
            "price": price,
            "rating": rating,
            "reviews_count": reviews,
            "url": url,
            "availability": availability,
            "scraped_at": scraped_at,
        }

    def _extract_product(self, soup, url: str) -> dict | None:
        """Extract detailed product info from product page."""
        scraped_at = datetime.now().isoformat(timespec="seconds")

        title_el = (
            soup.select_one("#productTitle")
            or soup.select_one("h1 span")
        )
        title = title_el.get_text(strip=True) if title_el else ""

        # Price
        price_el = (
            soup.select_one("#corePrice_feature_div .a-price .a-offscreen")
            or soup.select_one(".a-price .a-offscreen")
            or soup.select_one("#price_inside_buybox")
        )
        price = price_el.get_text(strip=True) if price_el else ""

        # Rating
        rating_el = soup.select_one(".a-icon-alt")
        rating = rating_el.get_text(strip=True).split()[0] if rating_el else ""

        # Category
        breadcrumb = soup.select_one("#wayfinding-breadcrumbs_container")
        category = breadcrumb.get_text(" > ", strip=True) if breadcrumb else ""

        # Description
        desc_el = soup.select_one("#productDescription p")
        description = desc_el.get_text(strip=True)[:500] if desc_el else ""

        return {
            "title": title,
            "price": price,
            "rating": rating,
            "category": category,
            "description": description,
            "url": url,
            "scraped_at": scraped_at,
        }

    # ── Output ────────────────────────────────────────────────

    def save_csv(self, filepath: str = None) -> str:
        if not self.products:
            print("[WARN] No products to save")
            return ""
        filepath = filepath or f"amazon_{self.query}_products.csv"
        keys = self.products[0].keys()
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(self.products)
        print(f"Saved: {filepath}")
        return filepath

    def save_excel(self, filepath: str = None) -> str:
        try:
            import pandas as pd
        except ImportError:
            print("[WARN] pandas not installed, falling back to CSV")
            return self.save_csv(filepath.replace(".xlsx", ".csv"))
        if not self.products:
            return ""
        filepath = filepath or f"amazon_{self.query}_products.xlsx"
        df = pd.DataFrame(self.products)
        df.to_excel(filepath, index=False, engine="openpyxl")
        print(f"Saved: {filepath}")
        return filepath


def main():
    parser = argparse.ArgumentParser(description="Amazon Product Scraper — Professional Tool")
    parser.add_argument("--query", "-q", help="Search query (e.g. 'wireless headphones')")
    parser.add_argument("--pages", "-p", type=int, default=3, help="Pages to scrape")
    parser.add_argument("--urls", "-u", help="File with product URLs (one per line)")
    parser.add_argument("--format", choices=["csv", "excel"], default="csv")
    parser.add_argument("--output", "-o", help="Output file path")
    args = parser.parse_args()

    urls = []
    if args.urls:
        with open(args.urls) as f:
            urls = [line.strip() for line in f if line.strip()]

    scraper = AmazonScraper(query=args.query, pages=args.pages, urls=urls)
    scraper.run()

    if not scraper.products:
        print("No products found. Amazon may have blocked you — try fewer pages.")
        sys.exit(0)

    if args.format == "csv":
        scraper.save_csv(args.output)
    else:
        scraper.save_excel(args.output)


if __name__ == "__main__":
    main()
