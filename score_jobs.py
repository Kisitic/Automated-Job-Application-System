"""Score all jobs in DB against Isaac's profile using basic matching."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.user_profile import UserProfile
from ai_engine.job_matcher import JobMatcher
from database.models import db

profile = UserProfile.load()
matcher = JobMatcher()

print(f"👤 Profile: {profile.full_name} — {profile.headline}")
print(f"🎯 Target roles: {', '.join(profile.desired_titles)}")
print(f"🛠  Skills: {profile.get_skills_string()}")
print()

jobs = db.get_jobs(limit=50)
print(f"📊 Scoring {len(jobs)} jobs...\n")

for job in jobs:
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
    
    score = result["score"]
    bar = "█" * int(score / 10) + "░" * (10 - int(score / 10))
    title = job.title[:42]
    company = job.company[:18]
    print(f"  [{job.id:3d}] {bar} {score:5.1f}%  {title:42s} @ {company}")
    if result["skills_matched"]:
        print(f"         ✅ {result['skills_matched']}")
    if result["reasons"]:
        print(f"         💡 {result['reasons']}")
    print()

print("=" * 70)
print("✅ All jobs scored! Use 'python cli.py list' to see ranked results.")
