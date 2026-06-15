"""
RemoteOK job scraper — uses their public JSON API.
Great for remote-only jobs.
"""

import asyncio
import httpx

from scrapers.base_scraper import BaseScraper


class RemoteOKScraper(BaseScraper):
    """Scrape remote jobs from RemoteOK.com via their API."""

    API_URL = "https://remoteok.com/api"

    def __init__(self):
        super().__init__("remoteok")

    async def search(self, query: str, location: str = "", num_pages: int = 1) -> list:
        """Search RemoteOK — they have a simple JSON API."""
        jobs = []
        self.logger.info(f"Searching RemoteOK: '{query}'")

        headers = {
            "User-Agent": "JobBot/1.0 (https://github.com/jobbot)",
            "Accept": "application/json",
        }

        try:
            async with httpx.AsyncClient(headers=headers, timeout=30) as client:
                response = await client.get(self.API_URL)
                if response.status_code != 200:
                    self.logger.warning(f"RemoteOK returned status {response.status_code}")
                    return jobs

                data = response.json()

                # First item is metadata, skip it
                listings = data[1:] if len(data) > 1 else []

                query_lower = query.lower()
                for listing in listings:
                    try:
                        position = listing.get("position", "")
                        company = listing.get("company", "")
                        description = listing.get("description", "")
                        tags = listing.get("tags", [])

                        # Filter by query
                        searchable = f"{position} {company} {description} {' '.join(tags)}".lower()
                        if query_lower not in searchable:
                            continue

                        url = listing.get("url", "")
                        if not url:
                            slug = listing.get("slug", "")
                            url = f"https://remoteok.com/remote-jobs/{slug}" if slug else ""

                        if not url or not position:
                            continue

                        salary_min = listing.get("salary_min", 0)
                        salary_max = listing.get("salary_max", 0)
                        salary_text = ""
                        if salary_min and salary_max:
                            salary_text = f"${salary_min:,} - ${salary_max:,}"

                        jobs.append(self._build_job_dict(
                            title=position,
                            company=company,
                            location="Remote",
                            description=description,
                            url=url,
                            salary_text=salary_text,
                            remote=True,
                            posted_date=listing.get("date", ""),
                        ))
                    except Exception as e:
                        self.logger.debug(f"Error parsing RemoteOK listing: {e}")
                        continue

        except Exception as e:
            self.logger.error(f"RemoteOK scraper error: {e}")

        self.logger.info(f"RemoteOK total: {len(jobs)} jobs matching '{query}'")
        return jobs
