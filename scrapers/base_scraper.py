"""
Base scraper class — all job site scrapers inherit from this.
"""

from abc import ABC, abstractmethod
from typing import Optional
from utils.helpers import setup_logger, generate_job_fingerprint, clean_text


class BaseScraper(ABC):
    """Abstract base class for job site scrapers."""

    def __init__(self, name: str):
        self.name = name
        self.logger = setup_logger(f"scraper.{name}")

    @abstractmethod
    async def search(self, query: str, location: str = "", num_pages: int = 3) -> list:
        """
        Search for jobs. Returns a list of dicts:
        [
            {
                "title": str,
                "company": str,
                "location": str,
                "description": str,
                "url": str,
                "source": str,
                "salary_text": str,
                "job_type": str,
                "remote": bool,
                "posted_date": str,
                "fingerprint": str,
            },
            ...
        ]
        """
        pass

    def _build_job_dict(
        self,
        title: str,
        company: str,
        location: str,
        description: str,
        url: str,
        salary_text: str = "",
        job_type: str = "full-time",
        remote: bool = False,
        posted_date: str = "",
    ) -> dict:
        """Standardize job data into a consistent dict."""
        title = clean_text(title)
        company = clean_text(company)
        location = clean_text(location)
        description = clean_text(description)

        return {
            "title": title,
            "company": company,
            "location": location,
            "description": description,
            "url": url,
            "source": self.name,
            "salary_text": salary_text,
            "job_type": job_type,
            "remote": remote or self._is_remote(location, title),
            "posted_date": posted_date,
            "fingerprint": generate_job_fingerprint(title, company, location),
        }

    @staticmethod
    def _is_remote(location: str, title: str) -> bool:
        """Check if a job is remote based on text clues."""
        text = f"{location} {title}".lower()
        remote_keywords = ["remote", "work from home", "wfh", "anywhere", "distributed"]
        return any(kw in text for kw in remote_keywords)
