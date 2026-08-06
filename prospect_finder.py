#!/usr/bin/env python3
"""
Prospect Finder — Find Business Emails & Pitch Them
====================================================
Scrapes target business websites to find contact emails,
then lets you send personalised outreach directly.

Usage:
    python prospect_finder.py --find-emails    # Extract emails from target list
    python prospect_finder.py --show-all       # Show all contacts found
    python prospect_finder.py --add "company.com"  # Add custom company
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
}

PROSPECTS_FILE = r"C:\Users\moses\scraper-products\prospects.csv"

# Target companies to start with
TARGETS = [
    # E-commerce
    {"name": "Oliver Bonas", "website": "https://www.oliverbonas.com", "industry": "ecommerce", "product": "fashion & homeware"},
    {"name": "Anthropologie UK", "website": "https://www.anthropologie.com/uk", "industry": "ecommerce", "product": "fashion & home"},
    {"name": "The White Company", "website": "https://www.thewhitecompany.com", "industry": "ecommerce", "product": "home & lifestyle"},
    {"name": "Mango UK", "website": "https://shop.mango.com/uk", "industry": "ecommerce", "product": "fashion"},
    {"name": "Not On The High Street", "website": "https://www.notonthehighstreet.com", "industry": "ecommerce", "product": "gifts & home"},
    {"name": "Smyths Toys", "website": "https://www.smythstoys.com/uk", "industry": "ecommerce", "product": "toys"},
    {"name": "Cult Beauty", "website": "https://www.cultbeauty.com", "industry": "ecommerce", "product": "beauty"},
    {"name": "Holland & Barrett", "website": "https://www.hollandandbarrett.com", "industry": "ecommerce", "product": "health & wellness"},
    {"name": "Ryman", "website": "https://www.ryman.co.uk", "industry": "ecommerce", "product": "office supplies"},
    {"name": "Robert Dyas", "website": "https://www.robertdyas.co.uk", "industry": "ecommerce", "product": "home & hardware"},
    # Estate Agents
    {"name": "Foxtons", "website": "https://www.foxtons.co.uk", "industry": "estate_agents", "product": "property"},
    {"name": "Dexters", "website": "https://www.dexters.co.uk", "industry": "estate_agents", "product": "property"},
    {"name": "KFH", "website": "https://www.kfh.co.uk", "industry": "estate_agents", "product": "property"},
    {"name": "Winkworth", "website": "https://www.winkworth.co.uk", "industry": "estate_agents", "product": "property"},
    # Recruitment
    {"name": "Hays UK", "website": "https://www.hays.co.uk", "industry": "recruitment", "product": "recruitment"},
]


def find_emails_on_page(url: str, session: requests.Session) -> list[str]:
    """Scrape a single page for email addresses."""
    emails = set()
    try:
        resp = session.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        html = resp.text
        # Find email patterns
        for m in re.finditer(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html):
            email = m.group(0).lower()
            # Skip generic/no-reply emails
            if any(x in email for x in ['noreply', 'no-reply', 'donotreply', '.sentry', 'example', 'test@']):
                continue
            emails.add(email)
    except Exception as e:
        print(f"    Error: {e}")
    return list(emails)


def find_contact_page(base_url: str, session: requests.Session) -> str | None:
    """Find the contact page URL on a website."""
    common_contact_paths = [
        "/contact", "/contact-us", "/contactus",
        "/about/contact", "/about-us/contact",
        "/pages/contact", "/support",
        "/help", "/help/contact",
        "/company/contact",
    ]
    for path in common_contact_paths:
        url = urljoin(base_url, path)
        try:
            resp = session.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                return url
        except:
            continue

    # Try scraping homepage for contact links
    try:
        resp = session.get(base_url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "lxml")
        for a in soup.find_all("a", href=True):
            href = a["href"].lower()
            if any(x in href for x in ["contact", "about", "support", "help"]):
                return urljoin(base_url, a["href"])
    except:
        pass
    return None


def scrape_company(company: dict) -> dict:
    """Scrape a company's website for contact info."""
    print(f"\n  Scraping: {company['name']} ({company['website']})")
    session = requests.Session()
    session.headers.update(HEADERS)

    all_emails = []

    # 1. Try the homepage
    print("    Checking homepage...")
    emails = find_emails_on_page(company["website"], session)
    all_emails.extend(emails)
    print(f"    Found {len(emails)} emails on homepage")

    # 2. Find and scrape contact page
    print("    Looking for contact page...")
    contact_url = find_contact_page(company["website"], session)
    if contact_url:
        print(f"    Found contact page: {contact_url}")
        emails = find_emails_on_page(contact_url, session)
        all_emails.extend(emails)
        print(f"    Found {len(emails)} on contact page")
    else:
        print("    No contact page found")

    # 3. Try /about page
    about_url = urljoin(company["website"], "/about")
    print(f"    Checking /about...")
    emails = find_emails_on_page(about_url, session)
    all_emails.extend(emails)

    # Deduplicate
    unique_emails = list(set(all_emails))

    result = {
        "name": company["name"],
        "website": company["website"],
        "industry": company["industry"],
        "product": company.get("product", ""),
        "emails": "; ".join(unique_emails),
        "contact_page": contact_url or "",
        "email_count": len(unique_emails),
        "scraped_at": datetime.now().isoformat(timespec="seconds"),
    }

    return result


def save_prospects(prospects: list[dict]):
    """Save found prospects to CSV."""
    filepath = PROSPECTS_FILE
    keys = ["name", "website", "industry", "product", "emails", "contact_page", "email_count", "scraped_at"]
    exists = os.path.exists(filepath)
    with open(filepath, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        if not exists:
            w.writeheader()
        for p in prospects:
            w.writerow(p)
    print(f"\nSaved to: {filepath}")


def show_all_prospects():
    """Display all saved prospects."""
    if not os.path.exists(PROSPECTS_FILE):
        print("No prospects found yet. Run with --find-emails first.")
        return

    with open(PROSPECTS_FILE, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("No prospects found.")
        return

    print(f"\n{'='*80}")
    print(f"  FOUND {len(rows)} PROSPECTS")
    print(f"{'='*80}")
    for i, row in enumerate(rows, 1):
        print(f"\n  {i}. {row['name']} ({row['industry']})")
        print(f"     Website: {row['website']}")
        print(f"     Emails: {row['emails'] or 'NOT FOUND'}")
        print(f"     Contact: {row['contact_page']}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Prospect Finder Tool")
    parser.add_argument("--find-emails", action="store_true", help="Scrape all targets for emails")
    parser.add_argument("--show-all", action="store_true", help="Show all found prospects")
    parser.add_argument("--add", help="Add a company URL to scrape")
    args = parser.parse_args()

    if args.find_emails:
        print(f"\n{'='*60}")
        print("  FINDING PROSPECT EMAILS")
        print(f"{'='*60}")
        found = []
        for company in TARGETS:
            result = scrape_company(company)
            found.append(result)
            if result["emails"]:
                print(f"  >> EMAILS: {result['emails']}")
            else:
                print(f"  >> NO EMAILS FOUND")
            time.sleep(2)  # Be polite

        save_prospects(found)

        print(f"\n{'='*60}")
        print("  PROSPECTS WITH EMAILS:")
        print(f"{'='*60}")
        for p in found:
            if p["emails"]:
                print(f"  {p['name']}: {p['emails']}")
            else:
                print(f"  {p['name']}: NEED MANUAL SEARCH")

        print(f"\n{'='*60}")
        print("  NEXT STEP: Send emails from your Gmail/Hotmail")
        print("  Use templates from outreach_system.py --show-template")
        print(f"{'='*60}")

    elif args.show_all:
        show_all_prospects()

    elif args.add:
        print(f"Adding {args.add}...")
        # Quick scrape
        company = {"name": args.add, "website": f"https://{args.add}" if not args.add.startswith("http") else args.add, "industry": "custom", "product": ""}
        result = scrape_company(company)
        save_prospects([result])
        print(f"\nFound emails: {result['emails'] or 'NONE'}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
