#!/usr/bin/env python3
"""
Outreach System — Find & Email Businesses That Need Web Scraping
=================================================================
Strategy: Find businesses in data-heavy industries and pitch them
a free sample of their competitors' data. Once they see the value,
they'll pay for the full dataset.

Target Industries:
- E-commerce stores (need competitor pricing)
- Estate agents (need property data)
- Recruitment agencies (need job market data)
- Hotels (need rate comparison)
- Market research firms (need data collection)

Usage:
    python outreach_system.py --find-prospects
    python outreach_system.py --show-template
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime


# ============================================================
# PROSPECT SOURCES - Businesses that NEED scraping right now
# ============================================================

TARGET_BUSINESSES = {
    "ecommerce": [
        {"name": "Oliver Bonas", "website": "oliverbonas.com", "niche": "Fashion & Homeware", "why": "Competitor pricing on ASOS/John Lewis"},
        {"name": "& Other Stories", "website": "otherstories.com", "niche": "Fashion", "why": "Price monitoring across EU/UK competitors"},
        {"name": "Mango UK", "website": "mango.com/uk", "niche": "Fashion", "why": "Competitor product range tracking"},
        {"name": "Anthropologie UK", "website": "anthropologie.com", "niche": "Home & Fashion", "why": "Market price analysis"},
        {"name": "The White Company", "website": "thewhitecompany.com", "niche": "Home & Lifestyle", "why": "Competitor pricing intelligence"},
        {"name": "Not On The High Street", "website": "notonthehighstreet.com", "niche": "Gifts & Home", "why": "Seller pricing data aggregation"},
    ],
    "estate_agents": [
        {"name": "Foxtons", "website": "foxtons.co.uk", "niche": "Estate Agent", "why": "Property listing monitoring"},
        {"name": "Dexters", "website": "dexters.co.uk", "niche": "Estate Agent", "why": "Rental price comparison"},
        {"name": "KFH", "website": "kfh.co.uk", "niche": "Estate Agent", "why": "Market trend data"},
        {"name": "Winkworth", "website": "winkworth.co.uk", "niche": "Estate Agent", "why": "Property valuation data"},
    ],
    "recruitment": [
        {"name": "Hays Recruitment", "website": "hays.co.uk", "niche": "Recruitment", "why": "Salary benchmarking data"},
        {"name": "Robert Half", "website": "roberthalf.co.uk", "niche": "Recruitment", "why": "Market rate analysis"},
        {"name": "Michael Page", "website": "michaelpage.co.uk", "niche": "Recruitment", "why": "Competitor job data"},
    ],
    "hotels": [
        {"name": "Premier Inn", "website": "premierinn.com", "niche": "Hotels", "why": "Competitor rate monitoring"},
        {"name": "Travelodge", "website": "travelodge.co.uk", "niche": "Hotels", "why": "Rate comparison data"},
        {"name": "RBH Management", "website": "rbhmanagement.com", "niche": "Hotel Group", "why": "Portfolio pricing intelligence"},
    ],
}


# ============================================================
# EMAIL TEMPLATES
# ============================================================

def get_email_templates():
    """Return professional cold email templates."""
    return {
        "ecommerce": f"""Subject: Free competitor pricing report - {{company_name}}

Hi {{first_name}},

I noticed {{company_name}} sells {{product_type}} online.

I built a tool that extracts competitor pricing data from sites like John Lewis, ASOS, and Argos. I ran it for your product category and got some interesting data on how your competitors are pricing similar items.

Would you like me to send you a free sample report? No obligation - just a sample showing what's possible.

I'm based in London and available for ongoing data collection if you find it useful.

Best,
Jajjari
jajjarimosesdas@gmail.com""",

        "estate_agents": f"""Subject: Free property market data sample - {{company_name}}

Hi {{first_name}},

I noticed {{company_name}} operates in the {{location}} area.

I built a tool that extracts property listing data from Rightmove and Zoopla - prices, trends, time on market, and more. This could help with valuations and client advice.

Would you like a free sample report for your area? No obligation.

I'm based in London and can set up weekly/monthly data delivery.

Best,
Jajjari
jajjarimosesdas@gmail.com""",

        "recruitment": f"""Subject: Free salary benchmarking data - {{company_name}}

Hi {{first_name}},

I noticed {{company_name}} recruits in the {{sector}} sector.

I built a data extraction tool that pulls salary data, job requirements, and market trends from competitor job listings. This could help with salary benchmarking and understanding what competitors are offering.

Would you like a free sample? I can pull data specific to your sector.

Best,
Jajjari
jajjarimosesdas@gmail.com""",

        "general": f"""Subject: Free data sample for {{company_name}}

Hi {{first_name}},

I'm a Python developer based in London specialising in web data extraction.

I help businesses collect market intelligence - competitor pricing, product data, reviews, listings - anything publicly available on the web.

I'm currently offering free sample reports so you can see the quality before committing.

Would a 10-minute call this week work? I can explain what's possible for {{company_name}}.

Best,
Jajjari
jajjarimosesdas@gmail.com"""
    }


# ============================================================
# PRICING GUIDE FOR OUTREACH
# ============================================================

PRICING = """
DIRECT OUTREACH PRICING (NO PLATFORM FEES)
============================================

One-off Projects:
  - Competitor price analysis (up to 500 products)  ->  £150-£300
  - Business contact list (100-500 leads)           ->  £100-£250
  - Property data extraction (per area)              ->  £100-£200
  - Review/sentiment analysis                        ->  £150-£250
  - Custom web scraper build                         ->  £200-£500

Ongoing Services (Monthly Retainer):
  - Weekly competitor price monitoring               ->  £150-£300/month
  - Daily property listing updates                   ->  £200-£400/month
  - Job market intelligence report                   ->  £150-£250/month
  - Custom data pipeline                             ->  £300-£500/month

Why these prices work:
  - Fiverr takes 20% -> direct you keep 100%
  - Businesses expect to pay MORE than individuals
  - You're selling VALUE (insights/time saved) not a service
"""


# ============================================================
# PROSPECT RESEARCH - Use Google Maps to find local businesses
# ============================================================

MAPS_QUERIES = [
    "furniture stores London",
    "clothing boutiques London",
    "electronics retailers London",
    "garden centres London",
    "pet shops London",
    "sports shops London",
    "toy shops London",
    "bookshops London",
    "gift shops London",
    "department stores London",
]


def show_menu():
    """Display the outreach system menu."""
    print("""
============================================
    DIRECT OUTREACH SYSTEM - SCRAPER PRO
============================================

TARGETS:
""")
    for industry, businesses in TARGET_BUSINESSES.items():
        print(f"  {industry.upper()}:")
        for b in businesses:
            print(f"    - {b['name']} ({b['website']})")
        print()

    print("PRICING:")
    print(PRICING)

    print("TEMPLATES AVAILABLE:")
    for k in get_email_templates().keys():
        print(f"  - {k}")

    print("""
NEXT STEPS:
  1. Pick a target industry
  2. Find contact emails on their website
  3. Send personalised email with free sample offer
  4. Follow up after 3-5 days

To actually send emails, use your Gmail/Hotmail/Outlook.
Recommended: Send max 10-15 per day to avoid spam filters.
""")


def main():
    parser = argparse.ArgumentParser(description="Outreach System")
    parser.add_argument("--show-template", "-t", help="Show template for an industry (ecommerce, estate_agents, recruitment, hotels, general)")
    parser.add_argument("--show-targets", "-s", action="store_true", help="Show all target businesses")
    args = parser.parse_args()

    if args.show_template:
        templates = get_email_templates()
        if args.show_template in templates:
            print(templates[args.show_template])
        else:
            print(f"Template not found. Available: {', '.join(templates.keys())}")
    elif args.show_targets:
        show_menu()
    else:
        show_menu()


if __name__ == "__main__":
    main()
