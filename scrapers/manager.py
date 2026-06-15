"""
Scraper manager — coordinates running all enabled scrapers.
"""

import asyncio
from typing import Optional

from scrapers.indeed_scraper import IndeedScraper
from scrapers.linkedin_scraper import LinkedInScraper
from scrapers.remoteok_scraper import RemoteOKScraper
from scrapers.glassdoor_scraper import GlassdoorScraper
from scrapers.jobicy_scraper import JobicyScraper
from scrapers.weworkremotely_scraper import WeWorkRemotelyScraper
from scrapers.himalayas_scraper import HimalayasScraper
from config.settings import settings
from database.models import db
from utils.helpers import setup_logger

logger = setup_logger("scraper_manager")

# Registry of available scrapers
SCRAPER_REGISTRY = {
    "indeed": IndeedScraper,
    "linkedin": LinkedInScraper,
    "remoteok": RemoteOKScraper,
    "glassdoor": GlassdoorScraper,
    "jobicy": JobicyScraper,
    "weworkremotely": WeWorkRemotelyScraper,
    "himalayas": HimalayasScraper,
}


async def run_all_scrapers(
    query: str,
    location: str = "",
    num_pages: int = 3,
    scrapers: list = None,
) -> dict:
    """
    Run all enabled scrapers for a given query.
    Returns summary: {"total": int, "new": int, "by_source": {...}}
    """
    enabled = scrapers or settings.ENABLED_SCRAPERS
    results = {"total": 0, "new": 0, "by_source": {}}

    tasks = []
    for scraper_name in enabled:
        scraper_name = scraper_name.strip().lower()
        if scraper_name in SCRAPER_REGISTRY:
            scraper = SCRAPER_REGISTRY[scraper_name]()
            tasks.append((scraper_name, scraper.search(query, location, num_pages)))
        else:
            logger.warning(f"Unknown scraper: {scraper_name}")

    # Run scrapers concurrently (except LinkedIn which uses browser)
    for name, task in tasks:
        try:
            jobs = await task
            new_count = db.save_jobs_bulk(jobs)
            db.log_search(query, name, len(jobs), new_count)
            results["total"] += len(jobs)
            results["new"] += new_count
            results["by_source"][name] = {"found": len(jobs), "new": new_count}
            logger.info(f"[{name}] Found {len(jobs)} jobs, {new_count} new")
        except Exception as e:
            logger.error(f"[{name}] Scraper failed: {e}")
            results["by_source"][name] = {"found": 0, "new": 0, "error": str(e)}

    logger.info(f"Total: {results['total']} jobs found, {results['new']} new")
    return results


async def search_jobs(query: str, location: str = "", sources: list = None) -> dict:
    """Convenience function to search for jobs."""
    return await run_all_scrapers(query, location, scrapers=sources)
