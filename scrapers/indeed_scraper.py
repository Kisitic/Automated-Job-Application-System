"""
Indeed job scraper using requests + BeautifulSoup.
"""

import asyncio
import urllib.parse
from typing import Optional

import httpx
from bs4 import BeautifulSoup

from scrapers.base_scraper import BaseScraper


class IndeedScraper(BaseScraper):
    """Scrape job listings from Indeed."""

    BASE_URL = "https://www.indeed.com/jobs"

    def __init__(self):
        super().__init__("indeed")

    async def search(self, query: str, location: str = "", num_pages: int = 3) -> list:
        """Search Indeed for jobs."""
        jobs = []
        self.logger.info(f"Searching Indeed: '{query}' in '{location}' ({num_pages} pages)")

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }

        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=30) as client:
            for page in range(num_pages):
                start = page * 10
                params = {
                    "q": query,
                    "l": location,
                    "start": start,
                    "fromage": "7",  # Last 7 days
                }
                try:
                    url = f"{self.BASE_URL}?{urllib.parse.urlencode(params)}"
                    response = await client.get(url)
                    if response.status_code != 200:
                        self.logger.warning(f"Indeed returned status {response.status_code}")
                        continue

                    page_jobs = self._parse_results(response.text)
                    jobs.extend(page_jobs)
                    self.logger.info(f"  Page {page + 1}: found {len(page_jobs)} jobs")

                    # Be polite — don't hammer the server
                    await asyncio.sleep(2)

                except Exception as e:
                    self.logger.error(f"Error scraping Indeed page {page + 1}: {e}")
                    continue

        self.logger.info(f"Indeed total: {len(jobs)} jobs found")
        return jobs

    def _parse_results(self, html: str) -> list:
        """Parse Indeed search results HTML."""
        soup = BeautifulSoup(html, "html.parser")
        jobs = []

        # Indeed uses various card selectors
        job_cards = soup.select("div.job_seen_beacon, div.jobsearch-ResultsList > div")

        for card in job_cards:
            try:
                # Title
                title_elem = card.select_one("h2.jobTitle a, h2.jobTitle span")
                if not title_elem:
                    continue
                title = title_elem.get_text(strip=True)

                # URL
                link_elem = card.select_one("h2.jobTitle a")
                if link_elem and link_elem.get("href"):
                    url = "https://www.indeed.com" + link_elem["href"]
                else:
                    continue

                # Company
                company_elem = card.select_one("span[data-testid='company-name'], span.companyName")
                company = company_elem.get_text(strip=True) if company_elem else "Unknown"

                # Location
                location_elem = card.select_one("div[data-testid='text-location'], div.companyLocation")
                location = location_elem.get_text(strip=True) if location_elem else ""

                # Salary
                salary_elem = card.select_one("div.salary-snippet-container, div.metadata.salary-snippet-container")
                salary_text = salary_elem.get_text(strip=True) if salary_elem else ""

                # Description snippet
                desc_elem = card.select_one("div.job-snippet, td.resultContent div.job-snippet")
                description = desc_elem.get_text(strip=True) if desc_elem else ""

                # Posted date
                date_elem = card.select_one("span.date, span.visually-hidden")
                posted_date = date_elem.get_text(strip=True) if date_elem else ""

                jobs.append(self._build_job_dict(
                    title=title,
                    company=company,
                    location=location,
                    description=description,
                    url=url,
                    salary_text=salary_text,
                    posted_date=posted_date,
                ))

            except Exception as e:
                self.logger.debug(f"Error parsing Indeed job card: {e}")
                continue

        return jobs
