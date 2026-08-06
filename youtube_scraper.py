#!/usr/bin/env python3
"""
YouTube Video Data Scraper — Ready to Sell
============================================
Extracts video data from YouTube search results or channels.

Output: CSV / Excel
Fields: Title, URL, Views, Likes, Comments, Channel, Duration, Posted Date

Usage:
    python youtube_scraper.py --query "python tutorial" --limit 30
    python youtube_scraper.py --query "product review" --output reviews.xlsx
    python youtube_scraper.py --channel "https://youtube.com/@channel" --limit 50

Author: Jajjari Mosesdas — Available on PeoplePerHour / Fiverr
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing required packages...")
    os.system("pip install requests beautifulsoup4 lxml")
    import requests
    from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.9",
}

REQUEST_DELAY = 2
TIMEOUT = 15


class YouTubeScraper:
    """Extract video data from YouTube."""

    def __init__(self, query: str = None, channel_url: str = None, limit: int = 20):
        self.query = query
        self.channel_url = channel_url
        self.limit = min(limit, 200)
        self.videos = []
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.errors = []

    def run(self):
        """Run the scraper based on input type."""
        if self.channel_url:
            print(f"Scraping channel: {self.channel_url}")
            self._scrape_channel()
        elif self.query:
            print(f"Searching YouTube for: '{self.query}'")
            self._search()
        else:
            print("Error: Provide --query or --channel")
            return

        print(f"\nTotal: {len(self.videos)} videos extracted")
        return self.videos

    def _search(self):
        """Search YouTube and extract video data."""
        search_url = f"https://www.youtube.com/results?search_query={self._quote(self.query)}&sp=CAISBAgEEAE%253D"
        html = self._fetch(search_url)
        if not html:
            print("  Failed to load search results")
            return

        # Extract initial data from YouTube's embedded JSON
        video_ids = self._extract_video_ids(html)
        if not video_ids:
            print("  No videos found")
            return

        print(f"  Found {len(video_ids)} video IDs, fetching details...")

        for vid in video_ids[:self.limit]:
            video = self._scrape_video_details(vid)
            if video:
                self.videos.append(video)
                print(f"  {len(self.videos)}. {video['title'][:50]}")
            time.sleep(REQUEST_DELAY)
            if len(self.videos) >= self.limit:
                break

    def _scrape_channel(self):
        """Scrape all videos from a channel."""
        # Get channel's videos page
        channel_id = self._extract_channel_id(self.channel_url)
        if not channel_id:
            print("  Could not extract channel ID")
            return

        videos_url = f"https://www.youtube.com/@{channel_id}/videos"
        html = self._fetch(videos_url)
        if not html:
            return

        video_ids = self._extract_video_ids(html)
        print(f"  Found {len(video_ids)} videos")

        for vid in video_ids[:self.limit]:
            video = self._scrape_video_details(vid)
            if video:
                self.videos.append(video)
                print(f"  {len(self.videos)}. {video['title'][:50]}")
            time.sleep(REQUEST_DELAY)

    def _scrape_video_details(self, video_id: str) -> dict | None:
        """Scrape individual video page for details."""
        url = f"https://www.youtube.com/watch?v={video_id}"
        html = self._fetch(url)
        if not html:
            return None

        scraped_at = datetime.now().isoformat(timespec="seconds")
        soup = BeautifulSoup(html, "lxml")

        # Title
        title = ""
        title_el = soup.select_one("h1 yt-formatted-string")
        if title_el:
            title = title_el.get_text(strip=True)
        if not title:
            m = re.search(r'<title>(.+?) - YouTube</title>', html)
            if m:
                title = m.group(1).strip()

        # Views
        views = ""
        views_match = re.search(r'"viewCount":"(\d+)"', html)
        if views_match:
            views = self._format_number(views_match.group(1))

        # Likes
        likes = ""
        likes_match = re.search(r'"likeCount":"(\d+)"', html)
        if likes_match:
            likes = self._format_number(likes_match.group(1))

        # Comments count
        comments = ""
        comments_match = re.search(r'"commentCount":"(\d+)"', html)
        if comments_match:
            comments = self._format_number(comments_match.group(1))

        # Duration
        duration = ""
        dur_match = re.search(r'"lengthSeconds":"(\d+)"', html)
        if dur_match:
            secs = int(dur_match.group(1))
            duration = str(timedelta(seconds=secs))

        # Channel name
        channel = ""
        channel_el = soup.select_one("#owner yt-formatted-string a")
        if channel_el:
            channel = channel_el.get_text(strip=True)

        # Posted date
        date_text = ""
        date_match = re.search(r'"uploadDate":"([^"]+)"', html)
        if date_match:
            date_text = date_match.group(1)
        if not date_text:
            date_el = soup.select_one("#info-strings yt-formatted-string")
            if date_el:
                date_text = date_el.get_text(strip=True)

        # Description snippet
        desc = ""
        desc_match = re.search(r'"shortDescription":"([^"]+)"', html)
        if desc_match:
            desc = desc_match.group(1)[:200]
            desc = desc.replace("\\n", " ")

        return {
            "title": title,
            "url": url,
            "video_id": video_id,
            "views": views,
            "likes": likes,
            "comments": comments,
            "duration": duration,
            "channel": channel,
            "posted_date": date_text,
            "description_snippet": desc,
            "scraped_at": scraped_at,
        }

    def _extract_video_ids(self, html: str) -> list[str]:
        """Extract video IDs from YouTube page HTML."""
        ids = set()
        # Pattern from initial data
        for m in re.finditer(r'"videoId":"([a-zA-Z0-9_-]{11})"', html):
            ids.add(m.group(1))
        # Fallback pattern
        for m in re.finditer(r'/watch\?v=([a-zA-Z0-9_-]{11})', html):
            ids.add(m.group(1))
        return list(ids)

    def _extract_channel_id(self, url: str) -> str | None:
        """Extract channel handle from URL."""
        m = re.search(r'@([\w-]+)', url)
        return m.group(1) if m else None

    def _fetch(self, url: str) -> str | None:
        try:
            resp = self.session.get(url, timeout=TIMEOUT)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            self.errors.append(f"Fetch error: {url[:60]}: {e}")
            return None

    @staticmethod
    def _quote(text: str) -> str:
        from urllib.parse import quote
        return quote(text)

    @staticmethod
    def _format_number(n: str) -> str:
        try:
            num = int(n)
            if num >= 1_000_000:
                return f"{num/1_000_000:.1f}M"
            elif num >= 1_000:
                return f"{num/1_000:.1f}K"
            return str(num)
        except:
            return n

    # ── Output ────────────────────────────────────────────────

    def save_csv(self, filepath: str = None) -> str:
        if not self.videos:
            return ""
        filepath = filepath or f"youtube_{self.query or 'channel'}_videos.csv"
        keys = self.videos[0].keys()
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(self.videos)
        print(f"Saved: {filepath}")
        return filepath

    def save_excel(self, filepath: str = None) -> str:
        try:
            import pandas as pd
        except ImportError:
            return self.save_csv(filepath)
        if not self.videos:
            return ""
        filepath = filepath or f"youtube_{self.query or 'channel'}_videos.xlsx"
        df = pd.DataFrame(self.videos)
        df.to_excel(filepath, index=False, engine="openpyxl")
        print(f"Saved: {filepath}")
        return filepath


def main():
    parser = argparse.ArgumentParser(description="YouTube Video Data Scraper")
    parser.add_argument("--query", "-q", help="Search query")
    parser.add_argument("--channel", "-c", help="YouTube channel URL (e.g. https://youtube.com/@channel)")
    parser.add_argument("--limit", "-n", type=int, default=20, help="Number of videos")
    parser.add_argument("--format", choices=["csv", "excel"], default="csv")
    parser.add_argument("--output", "-o", help="Output file")
    args = parser.parse_args()

    if not args.query and not args.channel:
        parser.print_help()
        sys.exit(0)

    scraper = YouTubeScraper(query=args.query, channel_url=args.channel, limit=args.limit)
    scraper.run()

    if not scraper.videos:
        print("No videos found.")
        sys.exit(0)

    if args.format == "csv":
        scraper.save_csv(args.output)
    else:
        scraper.save_excel(args.output)


if __name__ == "__main__":
    main()
