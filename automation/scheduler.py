"""
Job search scheduler — runs searches on a configurable interval.
"""

import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config.settings import settings
from config.user_profile import UserProfile
from scrapers.manager import search_jobs
from ai_engine.job_matcher import JobMatcher
from database.models import db
from notifications.notifier import email_notifier, desktop_notifier
from utils.helpers import setup_logger

logger = setup_logger("scheduler")


class JobSearchScheduler:
    """Manages scheduled job searches."""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.profile = UserProfile.load()
        self.matcher = JobMatcher()
        self.is_running = False

    async def _search_and_score(self):
        """Run a search cycle: scrape → score → notify."""
        logger.info("=== Scheduled job search starting ===")

        # Run scrapers for each desired title
        all_results = {"total": 0, "new": 0}
        queries = self.profile.desired_titles or settings.JOB_TITLES or ["software engineer"]
        locations = self.profile.desired_locations or settings.JOB_LOCATIONS or [""]

        for query in queries:
            for location in locations:
                result = await search_jobs(query, location)
                all_results["total"] += result["total"]
                all_results["new"] += result["new"]

        logger.info(
            f"Search complete: {all_results['total']} total, "
            f"{all_results['new']} new jobs"
        )

        # Score new jobs
        if all_results["new"] > 0:
            new_jobs = db.get_new_jobs(limit=all_results["new"])
            scored_jobs = []
            for job in new_jobs:
                job_dict = {
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "description": job.description,
                    "salary_text": job.salary_text,
                }
                score_result = self.matcher.score_job(job_dict, self.profile)
                db.update_job_match_score(
                    job.id,
                    score_result["score"],
                    score_result["reasons"],
                    score_result["skills_matched"],
                    score_result["skills_missing"],
                )
                if score_result["score"] >= 50:
                    job_dict["match_score"] = score_result["score"]
                    job_dict["url"] = job.url
                    scored_jobs.append(job_dict)

            # Notify about good matches
            if scored_jobs:
                desktop_notifier.notify(
                    "New Job Matches!",
                    f"Found {len(scored_jobs)} jobs with 50%+ match score"
                )
                email_notifier.send_new_jobs_alert(scored_jobs)

        logger.info("=== Scheduled job search complete ===")

    def start(self, interval_hours: int = None):
        """Start the scheduler."""
        interval = interval_hours or settings.SEARCH_INTERVAL_HOURS
        self.scheduler.add_job(
            self._search_and_score,
            "interval",
            hours=interval,
            id="job_search",
            replace_existing=True,
        )
        self.scheduler.start()
        self.is_running = True
        logger.info(f"Scheduler started — searching every {interval} hours")

    def stop(self):
        """Stop the scheduler."""
        if self.is_running:
            self.scheduler.shutdown(wait=False)
            self.is_running = False
            logger.info("Scheduler stopped")

    async def run_once(self):
        """Run a single search cycle immediately."""
        await self._search_and_score()
