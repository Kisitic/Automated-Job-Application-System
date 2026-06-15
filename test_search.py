"""Quick test — search for jobs and display results."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from scrapers.manager import search_jobs
from database.models import db


async def main():
    print("=" * 70)
    print("  🔍 TEST: Searching for 'software engineer' on RemoteOK")
    print("=" * 70)
    print()

    results = await search_jobs("software engineer", "", ["remoteok"])

    print()
    print(f"📊 Search Results Summary:")
    print(f"   Total found: {results['total']}")
    print(f"   New saved:   {results['new']}")
    for source, data in results.get("by_source", {}).items():
        if data.get("error"):
            print(f"   {source}: ❌ {data['error']}")
        else:
            print(f"   {source}: ✅ {data['found']} found, {data['new']} new")

    print()

    # Show saved jobs
    jobs = db.get_jobs(limit=15)
    if jobs:
        print(f"💼 Jobs in Database ({len(jobs)}):")
        print("-" * 70)
        for job in jobs:
            salary = job.salary_text if job.salary_text else "N/A"
            title = job.title[:45]
            company = job.company[:20]
            print(f"  [{job.id:3d}] {title:45s} @ {company:20s} | {salary}")
        print("-" * 70)
    else:
        print("No jobs saved yet.")

    print()
    stats = db.get_stats()
    print(f"📈 DB Stats: {stats}")
    print()
    print("✅ Test complete!")


if __name__ == "__main__":
    asyncio.run(main())
