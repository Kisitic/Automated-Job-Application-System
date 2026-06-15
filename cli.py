"""
CLI interface for quick job bot actions from the terminal.
Usage: python cli.py [command] [options]
"""

import sys
import asyncio
import argparse
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.settings import settings
from config.user_profile import UserProfile
from database.models import db, JobStatus
from scrapers.manager import search_jobs
from ai_engine.job_matcher import JobMatcher
from ai_engine.cover_letter import CoverLetterGenerator
from utils.helpers import setup_logger, truncate

logger = setup_logger("cli")


def cmd_search(args):
    """Search for jobs."""
    query = args.query
    location = args.location or ""
    sources = args.sources.split(",") if args.sources else None

    print(f"\n🔍 Searching for '{query}' in '{location or 'anywhere'}'...")
    results = asyncio.run(search_jobs(query, location, sources))

    print(f"\n✅ Results:")
    print(f"   Total found: {results['total']}")
    print(f"   New saved:   {results['new']}")
    for source, data in results.get("by_source", {}).items():
        status = f"✅ {data['found']} found, {data['new']} new"
        if data.get("error"):
            status = f"❌ Error: {data['error']}"
        print(f"   {source}: {status}")


def cmd_list(args):
    """List jobs by status."""
    status = args.status or "new"
    jobs = db.get_jobs(status=status, limit=args.limit)

    if not jobs:
        print(f"\nNo '{status}' jobs found.")
        return

    print(f"\n📋 {status.upper()} Jobs ({len(jobs)}):\n")
    for job in jobs:
        score_bar = "█" * int(job.match_score / 10) + "░" * (10 - int(job.match_score / 10))
        print(
            f"  [{job.id:4d}] {score_bar} {job.match_score:5.1f}%  "
            f"{truncate(job.title, 40):40s}  @ {truncate(job.company, 25):25s}  "
            f"[{job.source}]"
        )


def cmd_view(args):
    """View a specific job."""
    job = db.get_job_by_id(args.job_id)
    if not job:
        print(f"Job #{args.job_id} not found.")
        return

    print(f"\n{'='*60}")
    print(f"  {job.title}")
    print(f"  {job.company} — {job.location}")
    print(f"{'='*60}")
    print(f"  Source:  {job.source}")
    print(f"  Status:  {job.status}")
    print(f"  Score:   {job.match_score:.0f}%")
    print(f"  Salary:  {job.salary_text or 'Not specified'}")
    print(f"  URL:     {job.url}")
    if job.match_reasons:
        print(f"  Reasons: {job.match_reasons}")
    if job.skills_matched:
        print(f"  ✅ Skills: {job.skills_matched}")
    if job.skills_missing:
        print(f"  ⚠️  Missing: {job.skills_missing}")
    print(f"\n  Description:\n  {truncate(job.description, 1000)}")
    if job.cover_letter:
        print(f"\n  Cover Letter:\n  {job.cover_letter}")


def cmd_score(args):
    """Score unscored jobs."""
    profile = UserProfile.load()
    matcher = JobMatcher()
    jobs = db.get_new_jobs(limit=args.limit)

    if not jobs:
        print("No new jobs to score.")
        return

    print(f"\n🎯 Scoring {len(jobs)} jobs...\n")
    for job in jobs:
        job_dict = {
            "title": job.title, "company": job.company,
            "location": job.location, "description": job.description,
            "salary_text": job.salary_text,
        }
        result = matcher.score_job(job_dict, profile)
        db.update_job_match_score(
            job.id, result["score"], result["reasons"],
            result["skills_matched"], result["skills_missing"]
        )
        print(f"  [{result['score']:5.1f}%] {job.title} @ {job.company}")

    print("\n✅ Scoring complete!")


def cmd_cover_letter(args):
    """Generate a cover letter for a job."""
    job = db.get_job_by_id(args.job_id)
    if not job:
        print(f"Job #{args.job_id} not found.")
        return

    profile = UserProfile.load()
    generator = CoverLetterGenerator()
    job_dict = {
        "title": job.title, "company": job.company,
        "location": job.location, "description": job.description,
    }
    cl = generator.generate(job_dict, profile)
    db.save_cover_letter(job.id, cl)
    print(f"\n📝 Cover Letter for {job.title} @ {job.company}:\n")
    print(cl)
    print("\n✅ Saved to database.")


def cmd_stats(args):
    """Show statistics."""
    stats = db.get_stats()
    print("\n📊 Job Bot Statistics:")
    print(f"   Total jobs:    {stats['total_jobs']}")
    print(f"   New:           {stats['new_unreviewed']}")
    print(f"   Applied:       {stats['applied']}")
    print(f"   Interviews:    {stats['interviews']}")
    print(f"   Rejected:      {stats['rejected']}")


def cmd_status(args):
    """Update a job's status."""
    valid = [s.value for s in JobStatus]
    if args.new_status not in valid:
        print(f"Invalid status. Choose from: {', '.join(valid)}")
        return
    db.update_job_status(args.job_id, args.new_status)
    print(f"✅ Job #{args.job_id} status updated to '{args.new_status}'")


def cmd_pdf(args):
    """Generate a styled cover letter PDF."""
    from generate_pdf import generate_cover_letter_pdf

    accent = None
    if args.accent_color:
        try:
            accent = tuple(int(x.strip()) for x in args.accent_color.split(","))
        except ValueError:
            print("ERROR: --accent-color must be 'R,G,B' e.g. '0,102,204'")
            return

    try:
        generate_cover_letter_pdf(
            job_id=args.job_id,
            style=args.style,
            accent_color=accent,
            font_family=args.font,
        )
    except ValueError as e:
        print(f"ERROR: {e}")


def cmd_google_auth(args):
    """Set up and test Google credentials."""
    from automation.google_auth import GoogleAuth, test_google_login

    auth = GoogleAuth()

    if args.action == "test":
        print("\n🔐 Testing Google login...")
        success = asyncio.run(test_google_login())
        if not success:
            sys.exit(1)

    elif args.action == "status":
        print("\n🔐 Google Authentication Status:")
        print(f"   Email:     {auth.email or '(not set)'}")
        print(f"   Password:  {'***' if auth.password else '(not set)'}")
        print(f"   Recovery:  {auth.recovery_email or '(not set)'}")
        print(f"   Session:   {'Saved ✅' if auth.has_saved_session() else 'None'}")
        if not auth.is_configured:
            print("\n   ⚠️  Set GOOGLE_EMAIL and GOOGLE_PASSWORD in your .env file")

    elif args.action == "clear":
        session_file = auth.session_dir / "state.json"
        if session_file.exists():
            session_file.unlink()
            print("✅ Google session cleared. You'll need to log in again.")
        else:
            print("No saved session to clear.")


def main():
    parser = argparse.ArgumentParser(
        description="🤖 CV Applier Bot — CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # search
    p_search = subparsers.add_parser("search", help="Search for jobs")
    p_search.add_argument("query", help="Job title or keywords")
    p_search.add_argument("-l", "--location", default="", help="Location")
    p_search.add_argument("-s", "--sources", default=None, help="Comma-separated sources")

    # list
    p_list = subparsers.add_parser("list", help="List jobs")
    p_list.add_argument("--status", default="new", help="Filter by status")
    p_list.add_argument("--limit", type=int, default=20, help="Max results")

    # view
    p_view = subparsers.add_parser("view", help="View a specific job")
    p_view.add_argument("job_id", type=int, help="Job ID")

    # score
    p_score = subparsers.add_parser("score", help="Score new jobs")
    p_score.add_argument("--limit", type=int, default=50, help="Max jobs to score")

    # cover-letter
    p_cl = subparsers.add_parser("cover-letter", help="Generate cover letter")
    p_cl.add_argument("job_id", type=int, help="Job ID")

    # stats
    subparsers.add_parser("stats", help="Show statistics")

    # status
    p_status = subparsers.add_parser("status", help="Update job status")
    p_status.add_argument("job_id", type=int, help="Job ID")
    p_status.add_argument("new_status", help="New status value")

    # pdf
    p_pdf = subparsers.add_parser("pdf", help="Generate styled cover letter PDF")
    p_pdf.add_argument("job_id", type=int, help="Job ID")
    p_pdf.add_argument(
        "--style", choices=["classic", "modern", "executive", "minimal"],
        default="modern", help="Visual style (default: modern)",
    )
    p_pdf.add_argument(
        "--font", choices=["Helvetica", "Times", "Courier"],
        default="Helvetica", help="Font family (default: Helvetica)",
    )
    p_pdf.add_argument(
        "--accent-color", default=None,
        help="Accent color as 'R,G,B' e.g. '0,128,128'",
    )

    # google-auth
    p_google = subparsers.add_parser("google-auth", help="Manage Google sign-in credentials")
    p_google.add_argument(
        "action", choices=["test", "status", "clear"],
        help="test: login and save session | status: show config | clear: delete saved session",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    commands = {
        "search": cmd_search,
        "list": cmd_list,
        "view": cmd_view,
        "score": cmd_score,
        "cover-letter": cmd_cover_letter,
        "stats": cmd_stats,
        "status": cmd_status,
        "pdf": cmd_pdf,
        "google-auth": cmd_google_auth,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
