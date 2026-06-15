"""Apply to jobs that have cover letters generated."""
import asyncio
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.user_profile import UserProfile
from automation.applier import apply_to_jobs
from database.models import db, Job


def _run_async(coro):
    """Run an async coroutine safely on Windows + Python 3.13.

    Python 3.13's asyncio event loop installs signal handlers that
    convert SIGINT into CancelledError, which tears down the Playwright
    browser connection.  On Windows the ProactorEventLoop's IOCP polling
    can also raise KeyboardInterrupt spuriously.

    We disable SIGINT entirely during the async run (the user can still
    kill with Ctrl+Break or Task Manager if truly needed).
    """
    if sys.platform == "win32":
        loop = asyncio.ProactorEventLoop()
    else:
        loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # Save original handler and ignore SIGINT completely during async run
    original_handler = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        return loop.run_until_complete(coro)
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user.")
        return []
    finally:
        signal.signal(signal.SIGINT, original_handler)
        try:
            loop.run_until_complete(loop.shutdown_asyncgens())
        except Exception:
            pass
        loop.close()


def main():
    # Get job IDs from args, or default to all jobs with cover letters
    if len(sys.argv) > 1:
        job_ids = [int(x) for x in sys.argv[1:]]
    else:
        session = db.get_session()
        jobs = session.query(Job).filter(
            Job.cover_letter != "",
            Job.cover_letter.isnot(None),
            Job.status == "new",
        ).order_by(Job.match_score.desc()).all()
        job_ids = [j.id for j in jobs]
        session.close()

    if not job_ids:
        print("No jobs with cover letters to apply to.")
        return

    profile = UserProfile.load()

    print("=" * 60)
    print("  CV APPLIER BOT - Applying to jobs")
    print("=" * 60)
    print()

    for jid in job_ids:
        job = db.get_job_by_id(jid)
        if job:
            cl_status = "CL ready" if job.cover_letter else "No CL"
            print(f"  [{job.id:4d}] {job.title[:45]:45s} @ {job.company[:25]:25s} [{cl_status}]")
    print()
    print("Starting applications...")
    print()

    results = _run_async(apply_to_jobs(job_ids, profile))

    print()
    print("=" * 60)
    print("  RESULTS")
    print("=" * 60)
    for r in results:
        icon = "OK" if r.get("success") else "FAIL"
        job_id = r.get("job_id", "?")
        action = r.get("action", "?")
        details = r.get("details", "")[:80]
        print(f"  [{icon}] Job #{job_id}: {action} - {details}")
        if r.get("screenshot"):
            print(f"       Screenshot: {r['screenshot']}")
    print()


if __name__ == "__main__":
    main()
