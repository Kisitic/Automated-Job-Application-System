"""
Main entry point for the CV Applier Bot.
Provides both programmatic and interactive access.
"""

import sys
import asyncio
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.settings import settings
from config.user_profile import UserProfile
from database.models import db
from scrapers.manager import search_jobs
from ai_engine.job_matcher import JobMatcher
from ai_engine.cover_letter import CoverLetterGenerator
from automation.applier import apply_to_jobs
from automation.scheduler import JobSearchScheduler
from utils.helpers import setup_logger

logger = setup_logger(
    "main",
    log_file=str(settings.LOGS_DIR / "bot.log")
)


class JobBot:
    """Main bot orchestrator — the central control point."""

    def __init__(self):
        self.profile = UserProfile.load()
        self.matcher = JobMatcher()
        self.cover_letter_gen = CoverLetterGenerator()
        self.scheduler = JobSearchScheduler()

        # Validate setup
        warnings = settings.validate()
        for w in warnings:
            logger.warning(w)

    async def search(self, query: str, location: str = "",
                     sources: list = None) -> dict:
        """Run a job search and score results."""
        logger.info(f"Starting search: '{query}' in '{location}'")
        results = await search_jobs(query, location, sources)

        # Auto-score new jobs
        if results["new"] > 0:
            new_jobs = db.get_new_jobs(limit=results["new"])
            for job in new_jobs:
                job_dict = {
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "description": job.description,
                    "salary_text": job.salary_text,
                }
                score = self.matcher.score_job(job_dict, self.profile)
                db.update_job_match_score(
                    job.id, score["score"], score["reasons"],
                    score["skills_matched"], score["skills_missing"]
                )

        return results

    def generate_cover_letter(self, job_id: int) -> str:
        """Generate and save a cover letter for a specific job."""
        job = db.get_job_by_id(job_id)
        if not job:
            return "Job not found."

        job_dict = {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description,
        }
        cl = self.cover_letter_gen.generate(job_dict, self.profile)
        db.save_cover_letter(job_id, cl)
        return cl

    async def auto_apply(self, job_ids: list, with_cover_letters: bool = True) -> list:
        """Apply to specified jobs automatically."""
        cover_letters = {}
        if with_cover_letters:
            for jid in job_ids:
                job = db.get_job_by_id(jid)
                if job and not job.cover_letter:
                    self.generate_cover_letter(jid)
                if job and job.cover_letter:
                    cover_letters[jid] = job.cover_letter

        return await apply_to_jobs(job_ids, self.profile, cover_letters)

    def get_top_matches(self, limit: int = 10, min_score: float = 0) -> list:
        """Get top matching jobs."""
        jobs = db.get_new_jobs(limit=limit)
        return [j for j in jobs if j.match_score >= min_score]

    def start_scheduler(self):
        """Start automated job searching."""
        self.scheduler.start()

    def stop_scheduler(self):
        """Stop automated job searching."""
        self.scheduler.stop()


async def main():
    """Interactive mode."""
    bot = JobBot()
    print(f"\n{'='*50}")
    print(f"  🤖 {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"{'='*50}")
    print(f"  Profile: {bot.profile.full_name or 'Not configured'}")
    print(f"  Stats: {db.get_stats()}")
    print(f"\n  Usage:")
    print(f"    CLI:       python cli.py --help")
    print(f"    Dashboard: streamlit run dashboard/app.py")
    print(f"    Chat:      Use GitHub Copilot to command the bot")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    asyncio.run(main())
