"""
Jobicy job scraper — uses their public JSON API.
Great for remote jobs with salary data.
API docs: https://jobicy.com/api/v2/remote-jobs
"""

import asyncio
import re

import httpx

from scrapers.base_scraper import BaseScraper


class JobicyScraper(BaseScraper):
    """Scrape remote jobs from Jobicy.com via their public API."""

    API_URL = "https://jobicy.com/api/v2/remote-jobs"

    def __init__(self):
        super().__init__("jobicy")

    async def search(self, query: str, location: str = "", num_pages: int = 1) -> list:
        """Search Jobicy for remote jobs using their API."""
        jobs = []
        self.logger.info(f"Searching Jobicy: '{query}'")

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://jobicy.com/",
        }

        # Map common job titles to Jobicy tag slugs
        tag = self._query_to_tag(query)

        try:
            async with httpx.AsyncClient(headers=headers, timeout=30) as client:
                params = {"count": 50}
                if tag:
                    params["tag"] = tag

                response = await client.get(self.API_URL, params=params)
                if response.status_code != 200:
                    self.logger.warning(f"Jobicy returned status {response.status_code}")
                    return jobs

                content_type = response.headers.get("content-type", "")
                if "application/json" not in content_type:
                    self.logger.warning(
                        f"Jobicy returned non-JSON response (bot protection?). "
                        f"Content-Type: {content_type}"
                    )
                    return jobs

                data = response.json()
                if not data.get("success", False):
                    self.logger.warning("Jobicy API returned success=false")
                    return jobs

                listings = data.get("jobs", [])
                query_lower = query.lower()

                for listing in listings:
                    try:
                        title = listing.get("jobTitle", "")
                        company = listing.get("companyName", "")
                        url = listing.get("url", "")
                        geo = listing.get("jobGeo", "Remote")
                        level = listing.get("jobLevel", "")
                        job_type_raw = listing.get("jobType", [])
                        job_type = job_type_raw[0] if job_type_raw else "Full-Time"
                        industry = listing.get("jobIndustry", [])

                        # Get description / excerpt
                        description = listing.get("jobExcerpt", "")
                        full_desc = listing.get("jobDescription", "")
                        if full_desc:
                            # Strip HTML
                            description = re.sub(r"<[^>]+>", " ", full_desc)
                            description = re.sub(r"\s+", " ", description).strip()[:500]

                        # Filter by query
                        searchable = f"{title} {company} {description} {' '.join(industry)} {level}".lower()
                        if query_lower not in searchable:
                            continue

                        if not url or not title:
                            continue

                        # Build salary text
                        salary_text = ""
                        salary_min = listing.get("salaryMin")
                        salary_currency = listing.get("salaryCurrency", "USD")
                        salary_period = listing.get("salaryPeriod", "")
                        if salary_min:
                            salary_text = f"{salary_currency} {salary_min:,}"
                            if salary_period:
                                salary_text += f" / {salary_period}"

                        posted_date = listing.get("pubDate", "")

                        jobs.append(self._build_job_dict(
                            title=title,
                            company=company,
                            location=geo if geo else "Remote",
                            description=description,
                            url=url,
                            salary_text=salary_text,
                            job_type=job_type.lower() if job_type else "full-time",
                            remote=True,
                            posted_date=posted_date,
                        ))
                    except Exception as e:
                        self.logger.debug(f"Error parsing Jobicy listing: {e}")
                        continue

        except Exception as e:
            self.logger.error(f"Error fetching Jobicy API: {e}")

        self.logger.info(f"Jobicy total: {len(jobs)} jobs found")
        return jobs

    @staticmethod
    def _query_to_tag(query: str) -> str:
        """Map a search query to a Jobicy API tag slug."""
        q = query.lower().strip()
        tag_map = {
            "python": "python",
            "software engineer": "software-engineering",
            "software developer": "software-engineering",
            "ai engineer": "ai",
            "machine learning": "machine-learning",
            "data analyst": "data-analyst",
            "data engineer": "data-engineering",
            "data scientist": "data-science",
            "business analyst": "business-analyst",
            "frontend": "frontend",
            "front-end": "frontend",
            "backend": "backend",
            "back-end": "backend",
            "full stack": "full-stack",
            "fullstack": "full-stack",
            "devops": "devops",
            "javascript": "javascript",
            "react": "react",
            "node": "nodejs",
            "java": "java",
            "golang": "golang",
            "go": "golang",
            "rust": "rust",
            "ruby": "ruby",
        }
        for key, tag in tag_map.items():
            if key in q:
                return tag
        return ""
