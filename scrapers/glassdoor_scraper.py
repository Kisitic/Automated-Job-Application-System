"""
Glassdoor job scraper using requests + BeautifulSoup.
"""

import asyncio
import urllib.parse

import httpx
from bs4 import BeautifulSoup

from scrapers.base_scraper import BaseScraper


class GlassdoorScraper(BaseScraper):
    """Scrape job listings from Glassdoor."""

    BASE_URL = "https://www.glassdoor.com/Job/jobs.htm"

    def __init__(self):
        super().__init__("glassdoor")

    async def search(self, query: str, location: str = "", num_pages: int = 2) -> list:
        """Search Glassdoor for jobs."""
        jobs = []
        self.logger.info(f"Searching Glassdoor: '{query}' in '{location}'")

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }

        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=30) as client:
            for page_num in range(1, num_pages + 1):
                params = {
                    "sc.keyword": query,
                    "locT": "C",
                    "locKeyword": location,
                    "p": page_num,
                    "fromAge": "7",
                }
                try:
                    url = f"{self.BASE_URL}?{urllib.parse.urlencode(params)}"
                    response = await client.get(url)
                    if response.status_code != 200:
                        self.logger.warning(f"Glassdoor returned status {response.status_code}")
                        continue

                    page_jobs = self._parse_results(response.text)
                    jobs.extend(page_jobs)
                    self.logger.info(f"  Page {page_num}: found {len(page_jobs)} jobs")

                    await asyncio.sleep(3)
                except Exception as e:
                    self.logger.error(f"Error scraping Glassdoor page {page_num}: {e}")
                    continue

        self.logger.info(f"Glassdoor total: {len(jobs)} jobs found")
        return jobs

    def _parse_results(self, html: str) -> list:
        """Parse Glassdoor search results HTML."""
        soup = BeautifulSoup(html, "html.parser")
        jobs = []

        job_cards = soup.select("li.react-job-listing, div[data-test='jobListing']")

        for card in job_cards:
            try:
                # Title
                title_el = card.select_one("a.jobLink, a[data-test='job-link']")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)

                # URL
                href = title_el.get("href", "")
                url = f"https://www.glassdoor.com{href}" if href.startswith("/") else href
                if not url:
                    continue

                # Company
                company_el = card.select_one("div.jobHeader a, span.EmployerProfile_compactEmployerName__LE242")
                company = company_el.get_text(strip=True) if company_el else "Unknown"

                # Location
                location_el = card.select_one("span.subtle.loc, span[data-test='emp-location']")
                location = location_el.get_text(strip=True) if location_el else ""

                # Salary
                salary_el = card.select_one("span.salary-estimate, span[data-test='detailSalary']")
                salary_text = salary_el.get_text(strip=True) if salary_el else ""

                jobs.append(self._build_job_dict(
                    title=title,
                    company=company,
                    location=location,
                    description="",
                    url=url,
                    salary_text=salary_text,
                ))
            except Exception as e:
                self.logger.debug(f"Error parsing Glassdoor card: {e}")
                continue

        return jobs
