"""
WeWorkRemotely job scraper — scrapes job listings from WWR category RSS feeds.
Great for remote-only programming, devops, and design jobs.
"""

import asyncio
import re

import httpx
from bs4 import BeautifulSoup

from scrapers.base_scraper import BaseScraper


class WeWorkRemotelyScraper(BaseScraper):
    """Scrape remote jobs from WeWorkRemotely.com via RSS feeds."""

    # RSS feeds for programming categories most relevant to tech roles
    RSS_FEEDS = [
        "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss",
        "https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss",
        "https://weworkremotely.com/categories/remote-front-end-programming-jobs.rss",
        "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
        "https://weworkremotely.com/categories/all-other-remote-jobs.rss",
    ]

    def __init__(self):
        super().__init__("weworkremotely")

    async def search(self, query: str, location: str = "", num_pages: int = 1) -> list:
        """Search WeWorkRemotely by fetching RSS feeds and filtering by query."""
        jobs = []
        self.logger.info(f"Searching WeWorkRemotely: '{query}'")

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/rss+xml, application/xml, text/xml",
        }

        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=30) as client:
            for feed_url in self.RSS_FEEDS:
                try:
                    response = await client.get(feed_url)
                    if response.status_code != 200:
                        self.logger.warning(f"WWR feed returned {response.status_code}: {feed_url}")
                        continue

                    feed_jobs = self._parse_rss(response.text, query)
                    jobs.extend(feed_jobs)
                    await asyncio.sleep(1)  # Be polite between feeds

                except Exception as e:
                    self.logger.error(f"Error fetching WWR feed {feed_url}: {e}")
                    continue

        self.logger.info(f"WeWorkRemotely total: {len(jobs)} jobs found")
        return jobs

    def _parse_rss(self, xml_text: str, query: str) -> list:
        """Parse RSS feed XML and filter by query keyword."""
        soup = BeautifulSoup(xml_text, "xml")
        jobs = []
        query_lower = query.lower()

        items = soup.find_all("item")
        for item in items:
            try:
                title = item.find("title")
                title_text = title.get_text(strip=True) if title else ""

                link = item.find("link")
                url = link.get_text(strip=True) if link else ""

                description = item.find("description")
                desc_text = description.get_text(strip=True) if description else ""
                # Clean HTML tags from description
                desc_clean = re.sub(r"<[^>]+>", " ", desc_text)
                desc_clean = re.sub(r"\s+", " ", desc_clean).strip()

                pub_date = item.find("pubDate")
                posted = pub_date.get_text(strip=True) if pub_date else ""

                # Extract company from title pattern: "Company: Job Title"
                company = ""
                if ":" in title_text:
                    parts = title_text.split(":", 1)
                    company = parts[0].strip()
                    title_text = parts[1].strip()

                # Filter by query keyword
                searchable = f"{title_text} {company} {desc_clean}".lower()
                if query_lower not in searchable:
                    continue

                if not url or not title_text:
                    continue

                jobs.append(self._build_job_dict(
                    title=title_text,
                    company=company,
                    location="Remote",
                    description=desc_clean[:500],  # Truncate long descriptions
                    url=url,
                    remote=True,
                    posted_date=posted,
                ))
            except Exception as e:
                self.logger.debug(f"Error parsing WWR RSS item: {e}")
                continue

        return jobs
