"""Apply to selected jobs with cover letters."""
import asyncio
from config.user_profile import UserProfile
from automation.applier import apply_to_jobs

profile = UserProfile.load()

# Jobs with cover letters: AskVinny(14), Spotify(15), Bloomreach(11), Point72(6)
job_ids = [14, 15, 11, 6]

print("=" * 60)
print("  CV APPLIER BOT - Applying to 4 jobs")
print("=" * 60)
print()
print("Jobs:")
print("  [14] Senior Full Stack AI Engineer @ AskVinny")
print("  [15] ML Engineer II Ad Forecasting @ Spotify")
print("  [11] Senior Python Software Engineer @ Bloomreach")
print("  [ 6] GenAI Security Engineer @ Point72")
print()
print("Starting applications...")
print()

results = asyncio.run(apply_to_jobs(job_ids, profile))

print()
print("=" * 60)
print("  RESULTS")
print("=" * 60)
for r in results:
    status = "PASS" if r.get("success") else "FAIL"
    job_id = r["job_id"]
    action = r.get("action", "?")
    details = r.get("details", "")[:80]
    print(f"  [{status}] Job #{job_id}: {action} - {details}")
    if r.get("screenshot"):
        print(f"     Screenshot: {r['screenshot']}")
print()
