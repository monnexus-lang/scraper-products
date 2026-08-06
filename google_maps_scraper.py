#!/usr/bin/env python3
"""
Google Maps Business Scraper — Ready to Sell
==============================================
Extracts business listings from Google Maps search results.

Output: CSV / Excel
Fields: Business Name, Phone, Website, Address, Rating, Reviews, Category

Usage:
    python google_maps_scraper.py --query "plumbers London"
    python google_maps_scraper.py --query "dentists Manchester" --limit 50
    python google_maps_scraper.py --query "cafes Birmingham" --output cafes.xlsx

Pro tip: Use specific area queries for best results.
    "estate agents Islington London"
    "gyms near E14 London"

Author: Jajjari Mosesdas — Available on PeoplePerHour / Fiverr
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime
from urllib.parse import quote_plus

# Uses Playwright for browser automation (handles Google's JS rendering)
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Installing playwright...")
    os.system("pip install playwright && python -m playwright install chromium")
    from playwright.sync_api import sync_playwright


class GoogleMapsScraper:
    """Scrape business listings from Google Maps search results."""

    def __init__(self, query: str, limit: int = 20, headless: bool = True):
        self.query = query
        self.limit = min(limit, 200)
        self.headless = headless
        self.businesses = []
        self.search_url = f"https://www.google.com/maps/search/{quote_plus(query)}/"

    def run(self):
        """Run the scraper."""
        print(f"Searching Google Maps for: '{self.query}'")
        print(f"Target: {self.limit} businesses\n")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless, args=["--disable-blink-features=AutomationControlled"])
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
                locale="en-GB",
            )
            page = context.new_page()

            try:
                page.goto(self.search_url, timeout=30000)
                print("  Page loaded...")
                time.sleep(3)

                # Scroll the sidebar to load more results
                self._scroll_results(page)

                # Extract business cards
                self._extract_listings(page)

            except Exception as e:
                print(f"  Error: {e}")
            finally:
                browser.close()

        print(f"\nTotal: {len(self.businesses)} businesses extracted")
        return self.businesses

    def _scroll_results(self, page):
        """Scroll the results sidebar to load enough listings."""
        print(f"  Scrolling to load {self.limit} results...")
        scrollable = page.locator('[role="feed"]')

        for i in range(30):
            if len(self.businesses) >= self.limit:
                break
            scrollable.evaluate("el => el.scrollTop = el.scrollHeight")
            time.sleep(1.5)
            # Count items loaded
            items = page.locator('[role="feed"] > a, [role="feed"] > div > a').all()
            if len(items) >= self.limit:
                print(f"    Loaded {len(items)} results")
                break
            if i % 5 == 0 and i > 0:
                print(f"    Scrolled {i}x... ({len(items)} loaded)")

    def _extract_listings(self, page):
        """Extract business data from listing cards."""
        cards = page.locator('[role="feed"] a').all()
        seen_names = set()

        for idx, card in enumerate(cards):
            if len(self.businesses) >= self.limit:
                break

            try:
                card.click()
                time.sleep(2)

                business = self._extract_business_detail(page)
                if business and business["name"] not in seen_names:
                    seen_names.add(business["name"])
                    self.businesses.append(business)
                    print(f"  {len(self.businesses)}. {business['name'][:40]}")

            except Exception as e:
                continue

    def _extract_business_detail(self, page) -> dict | None:
        """Extract details from a business's info panel."""
        try:
            name = page.locator("h1").first.text_content() or ""
            name = name.strip()
            if not name:
                return None
        except:
            return None

        scraped_at = datetime.now().isoformat(timespec="seconds")

        # Rating
        rating = ""
        try:
            rating_el = page.locator('div.fontBodyMedium span[aria-hidden="true"]').first
            rating = rating_el.text_content() or ""
        except:
            pass

        # Address
        address = ""
        try:
            addr_el = page.locator('button[data-tooltip*="Address"]').first
            address = addr_el.text_content() or ""
        except:
            pass

        # Phone
        phone = ""
        try:
            phone_el = page.locator('button[data-tooltip*="Phone"]').first
            phone = phone_el.text_content() or ""
        except:
            pass

        # Website
        website = ""
        try:
            web_el = page.locator('a[data-tooltip*="Website"]').first
            website = web_el.get_attribute("href") or ""
        except:
            pass

        # Category/Type
        category = ""
        try:
            cat_el = page.locator('button[jsaction*="category"]').first
            category = cat_el.text_content() or ""
        except:
            pass

        # Reviews count
        reviews = ""
        try:
            txt = page.locator("div.fontBodyMedium").first.text_content() or ""
            m = re.search(r'(\d[\d,]*) reviews', txt)
            if m:
                reviews = m.group(1)
        except:
            pass

        return {
            "name": name,
            "phone": phone,
            "website": website,
            "address": address,
            "rating": rating,
            "reviews_count": reviews,
            "category": category,
            "scraped_at": scraped_at,
        }

    # ── Output ────────────────────────────────────────────────

    def save_csv(self, filepath: str = None) -> str:
        if not self.businesses:
            return ""
        filepath = filepath or f"maps_{self.query.replace(' ','_')}.csv"
        keys = self.businesses[0].keys()
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(self.businesses)
        print(f"Saved: {filepath}")
        return filepath

    def save_excel(self, filepath: str = None) -> str:
        try:
            import pandas as pd
        except ImportError:
            return self.save_csv(filepath)
        if not self.businesses:
            return ""
        filepath = filepath or f"maps_{self.query.replace(' ','_')}.xlsx"
        df = pd.DataFrame(self.businesses)
        df.to_excel(filepath, index=False, engine="openpyxl")
        print(f"Saved: {filepath}")
        return filepath


def main():
    parser = argparse.ArgumentParser(description="Google Maps Business Scraper")
    parser.add_argument("--query", "-q", required=True, help='Search query (e.g. "plumbers London")')
    parser.add_argument("--limit", "-n", type=int, default=20, help="Number of businesses to scrape")
    parser.add_argument("--format", choices=["csv", "excel"], default="csv")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--visible", action="store_true", help="Run browser visibly (debug)")
    args = parser.parse_args()

    scraper = GoogleMapsScraper(query=args.query, limit=args.limit, headless=not args.visible)
    scraper.run()

    if not scraper.businesses:
        print("No businesses found. Try a different query.")
        sys.exit(0)

    if args.format == "csv":
        scraper.save_csv(args.output)
    else:
        scraper.save_excel(args.output)


if __name__ == "__main__":
    main()
