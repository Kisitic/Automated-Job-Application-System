"""Search for AI Engineer jobs and score them."""
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from scrapers.manager import search_jobs
from database.models import db
from config.user_profile import UserProfile
from ai_engine.job_matcher import JobMatcher


async def main():
    print("=" * 70)
    print("  🔍 Searching for 'AI Engineer' jobs...")
    print("=" * 70)
    print()

    # Search multiple sources
    for query in ["AI engineer", "machine learning engineer", "business analyst"]:
        print(f"➡️  Searching: '{query}'")
        results = await search_jobs(query, "", ["remoteok"])
        total = results.get("total", 0)
        new = results.get("new", 0)
        print(f"   Found {total}, {new} new")
        print()

    # Now score all new (unscored) jobs
    profile = UserProfile.load()
    matcher = JobMatcher()
    jobs = db.get_jobs(limit=100)

    print(f"\n📊 Scoring all {len(jobs)} jobs in database...\n")

    for job in jobs:
        if job.match_score > 0:
            continue  # Already scored
        job_dict = {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description,
            "salary_text": job.salary_text,
        }
        result = matcher.score_job(job_dict, profile)
        db.update_job_match_score(
            job.id, result["score"], result["reasons"],
            result["skills_matched"], result["skills_missing"]
        )

    # Display all jobs ranked
    all_jobs = db.get_jobs(limit=100)
    print(f"\n🏆 ALL JOBS RANKED (Best match first):\n")
    print(f"{'#':>4}  {'Score':>6}  {'Title':<45}  {'Company':<22}  {'Salary'}")
    print("-" * 100)
    for job in all_jobs:
        score = job.match_score
        bar = "█" * int(score / 10) + "░" * (10 - int(score / 10))
        title = job.title[:44]
        company = job.company[:21]
        salary = job.salary_text or "—"
        print(f"{job.id:4d}  {bar} {score:5.1f}%  {title:<44}  {company:<21}  {salary}")

    stats = db.get_stats()
    print()
    print(f"📈 Total: {stats['total_jobs']} jobs | New: {stats['new_unreviewed']} | Applied: {stats['applied']}")


asyncio.run(main())
