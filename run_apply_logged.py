"""Apply to selected jobs — logs everything to stdout + file."""
import sys
import logging
import asyncio

# Force all loggers to stdout so PowerShell doesn't eat stderr
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s [%(name)s] %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stdout,
)

from config.user_profile import UserProfile
from automation.applier import apply_to_jobs

profile = UserProfile.load()
job_ids = [14, 15, 11, 6]

print("=" * 60, flush=True)
print("  CV APPLIER BOT - Applying to 4 jobs", flush=True)
print("=" * 60, flush=True)
print(flush=True)
print("Jobs:", flush=True)
print("  [14] Senior Full Stack AI Engineer @ AskVinny", flush=True)
print("  [15] ML Engineer II Ad Forecasting @ Spotify", flush=True)
print("  [11] Senior Python Software Engineer @ Bloomreach", flush=True)
print("  [ 6] GenAI Security Engineer @ Point72", flush=True)
print(flush=True)
print("Starting applications...", flush=True)
print(flush=True)

try:
    results = asyncio.run(apply_to_jobs(job_ids, profile))

    print(flush=True)
    print("=" * 60, flush=True)
    print("  RESULTS", flush=True)
    print("=" * 60, flush=True)
    for r in results:
        status = "PASS" if r.get("success") else "FAIL"
        job_id = r.get("job_id", "?")
        action = r.get("action", "?")
        details = r.get("details", "")[:80]
        print(f"  [{status}] Job #{job_id}: {action} - {details}", flush=True)
        if r.get("screenshot"):
            ss = r["screenshot"]
            print(f"     Screenshot: {ss}", flush=True)
    print(flush=True)
    print("Done!", flush=True)
except Exception as e:
    print(f"FATAL ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc()
