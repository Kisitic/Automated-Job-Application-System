"""
Himalayas job scraper — uses their public JSON API.
Huge database of 120k+ remote jobs with salary data.
API: https://himalayas.app/jobs/api
"""

import asyncio
import re

import httpx

from scrapers.base_scraper import BaseScraper


class HimalayasScraper(BaseScraper):
    """Scrape remote jobs from Himalayas.app via their public API."""

    API_URL = "https://himalayas.app/jobs/api"

    def __init__(self):
        super().__init__("himalayas")

    async def search(self, query: str, location: str = "", num_pages: int = 1) -> list:
        """Search Himalayas for remote jobs using their API."""
        jobs = []
        self.logger.info(f"Searching Himalayas: '{query}'")

        headers = {
            "User-Agent": "JobBot/1.0 (https://github.com/jobbot)",
            "Accept": "application/json",
        }

        # Fetch multiple pages to get more results
        limit = 50
        total_pages = min(num_pages, 3)  # Cap at 3 pages to avoid hammering

        try:
            async with httpx.AsyncClient(headers=headers, timeout=30) as client:
                for page in range(total_pages):
                    offset = page * limit
                    params = {
                        "limit": limit,
                        "offset": offset,
                    }

                    response = await client.get(self.API_URL, params=params)
                    if response.status_code != 200:
                        self.logger.warning(f"Himalayas returned status {response.status_code}")
                        break

                    data = response.json()
                    listings = data.get("jobs", [])
                    if not listings:
                        break

                    query_lower = query.lower()

                    for listing in listings:
                        try:
                            title = listing.get("title", "")
                            company = listing.get("companyName", "")
                            excerpt = listing.get("excerpt", "")
                            employment_type = listing.get("employmentType", "Full Time")
                            categories = listing.get("categories", [])
                            location_restrictions = listing.get("locationRestrictions", [])
                            app_link = listing.get("applicationLink", "")
                            guid = listing.get("guid", "")

                            # Build description from excerpt
                            description = excerpt if excerpt else ""
                            full_desc = listing.get("description", "")
                            if full_desc and not description:
                                description = re.sub(r"<[^>]+>", " ", full_desc)
                                description = re.sub(r"\s+", " ", description).strip()[:500]

                            # Build location string
                            loc_str = ", ".join(location_restrictions) if location_restrictions else "Remote"

                            # Filter by query keyword
                            searchable = f"{title} {company} {description} {' '.join(categories)}".lower()
                            if query_lower not in searchable:
                                continue

                            url = app_link or guid
                            if not url or not title:
                                continue

                            # Build salary text
                            salary_text = ""
                            min_salary = listing.get("minSalary")
                            max_salary = listing.get("maxSalary")
                            currency = listing.get("currency", "USD")
                            if min_salary and max_salary:
                                salary_text = f"{currency} {min_salary:,} - {max_salary:,}"
                            elif min_salary:
                                salary_text = f"{currency} {min_salary:,}+"

                            posted_date = ""
                            pub_ts = listing.get("pubDate")
                            if pub_ts:
                                from datetime import datetime
                                try:
                                    posted_date = datetime.fromtimestamp(pub_ts).isoformat()
                                except Exception:
                                    pass

                            # Seniority
                            seniority = listing.get("seniority", [])
                            seniority_str = ", ".join(seniority) if seniority else ""

                            jobs.append(self._build_job_dict(
                                title=title,
                                company=company,
                                location=loc_str,
                                description=f"{description} [{seniority_str}]" if seniority_str else description,
                                url=url,
                                salary_text=salary_text,
                                job_type=employment_type.lower() if employment_type else "full time",
                                remote=True,
                                posted_date=posted_date,
                            ))
                        except Exception as e:
                            self.logger.debug(f"Error parsing Himalayas listing: {e}")
                            continue

                    # Polite delay between pages
                    if page < total_pages - 1:
                        await asyncio.sleep(2)

        except Exception as e:
            self.logger.error(f"Error fetching Himalayas API: {e}")

        self.logger.info(f"Himalayas total: {len(jobs)} jobs found")
        return jobs
