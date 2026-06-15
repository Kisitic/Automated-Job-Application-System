"""
Streamlit dashboard — web UI for managing the Job Application Bot.
Run with: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import asyncio
import streamlit as st
from config.user_profile import UserProfile
from database.models import db, JobStatus
from scrapers.manager import search_jobs
from ai_engine.job_matcher import JobMatcher
from ai_engine.cover_letter import CoverLetterGenerator

# --- Page Config ---
st.set_page_config(
    page_title="CV Applier Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Sidebar ---
st.sidebar.title("🤖 CV Applier Bot")
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "🔍 Search Jobs", "📋 Job Board", "👤 My Profile", "⚙️ Settings"]
)


def run_async(coro):
    """Run an async function from sync Streamlit code."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


# === DASHBOARD PAGE ===
if page == "🏠 Dashboard":
    st.title("🏠 Dashboard")

    stats = db.get_stats()
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Jobs", stats["total_jobs"])
    col2.metric("New / Unreviewed", stats["new_unreviewed"])
    col3.metric("Applied", stats["applied"])
    col4.metric("Interviews", stats["interviews"])
    col5.metric("Rejected", stats["rejected"])

    st.divider()

    # Top matches
    st.subheader("🎯 Top Matching Jobs")
    top_jobs = db.get_new_jobs(limit=10)
    if top_jobs:
        for job in top_jobs:
            with st.expander(
                f"{'⭐' * min(int(job.match_score / 20), 5)} "
                f"[{job.match_score:.0f}%] {job.title} @ {job.company}"
            ):
                st.write(f"**Location:** {job.location}")
                st.write(f"**Salary:** {job.salary_text or 'Not specified'}")
                st.write(f"**Source:** {job.source}")
                st.write(f"**Match Reasons:** {job.match_reasons}")
                if job.skills_matched:
                    st.success(f"✅ Skills matched: {job.skills_matched}")
                if job.skills_missing:
                    st.warning(f"⚠️ Skills to develop: {job.skills_missing}")
                st.link_button("🔗 View Job", job.url)

                col_a, col_b, col_c = st.columns(3)
                if col_a.button("✅ Apply", key=f"apply_{job.id}"):
                    db.update_job_status(job.id, JobStatus.APPLIED.value)
                    st.success("Marked as Applied!")
                    st.rerun()
                if col_b.button("👀 Review Later", key=f"review_{job.id}"):
                    db.update_job_status(job.id, JobStatus.REVIEWED.value)
                    st.rerun()
                if col_c.button("❌ Ignore", key=f"ignore_{job.id}"):
                    db.update_job_status(job.id, JobStatus.IGNORED.value)
                    st.rerun()
    else:
        st.info("No jobs found yet. Go to 🔍 Search Jobs to start searching!")


# === SEARCH JOBS PAGE ===
elif page == "🔍 Search Jobs":
    st.title("🔍 Search for Jobs")

    col1, col2 = st.columns(2)
    query = col1.text_input("Job Title / Keywords", placeholder="Software Engineer")
    location = col2.text_input("Location", placeholder="New York, NY (or Remote)")

    col3, col4 = st.columns(2)
    sources = col3.multiselect(
        "Job Sites",
        ["indeed", "linkedin", "remoteok", "glassdoor"],
        default=["indeed", "remoteok"],
    )
    num_pages = col4.slider("Pages per site", 1, 5, 2)

    if st.button("🚀 Start Search", type="primary"):
        if not query:
            st.error("Please enter a job title or keywords")
        else:
            with st.spinner(f"Searching for '{query}' across {', '.join(sources)}..."):
                results = run_async(search_jobs(query, location, sources))

            st.success(
                f"✅ Found {results['total']} total jobs, "
                f"{results['new']} new ones saved!"
            )

            for source, data in results.get("by_source", {}).items():
                if data.get("error"):
                    st.error(f"❌ {source}: {data['error']}")
                else:
                    st.write(f"**{source}**: {data['found']} found, {data['new']} new")

            # Score new jobs
            if results["new"] > 0:
                profile = UserProfile.load()
                matcher = JobMatcher()
                new_jobs = db.get_new_jobs(limit=results["new"])
                progress = st.progress(0, text="Scoring matches...")
                for i, job in enumerate(new_jobs):
                    job_dict = {
                        "title": job.title, "company": job.company,
                        "location": job.location, "description": job.description,
                        "salary_text": job.salary_text,
                    }
                    score_result = matcher.score_job(job_dict, profile)
                    db.update_job_match_score(
                        job.id, score_result["score"], score_result["reasons"],
                        score_result["skills_matched"], score_result["skills_missing"]
                    )
                    progress.progress((i + 1) / len(new_jobs), text=f"Scoring {i+1}/{len(new_jobs)}...")
                st.success("✅ All new jobs scored!")


# === JOB BOARD PAGE ===
elif page == "📋 Job Board":
    st.title("📋 Job Board")

    tab1, tab2, tab3, tab4 = st.tabs(["🆕 New", "✅ Applied", "🎤 Interviews", "❌ Rejected"])

    for tab, status in [(tab1, "new"), (tab2, "applied"), (tab3, "interview"), (tab4, "rejected")]:
        with tab:
            jobs = db.get_jobs(status=status, limit=50)
            if not jobs:
                st.info(f"No {status} jobs.")
                continue
            for job in jobs:
                with st.expander(f"[{job.match_score:.0f}%] {job.title} @ {job.company}"):
                    st.write(f"**Location:** {job.location}")
                    st.write(f"**Source:** {job.source}")
                    st.write(f"**Salary:** {job.salary_text or 'N/A'}")
                    if job.description:
                        st.write(job.description[:500] + "..." if len(job.description) > 500 else job.description)
                    st.link_button("🔗 Open Job", job.url)

                    # Cover letter generation
                    if status == "new":
                        if st.button(f"📝 Generate Cover Letter", key=f"cl_{job.id}"):
                            profile = UserProfile.load()
                            generator = CoverLetterGenerator()
                            job_dict = {
                                "title": job.title, "company": job.company,
                                "location": job.location, "description": job.description,
                            }
                            cl = generator.generate(job_dict, profile)
                            db.save_cover_letter(job.id, cl)
                            st.text_area("Cover Letter", cl, height=300, key=f"cl_text_{job.id}")

                    if job.cover_letter:
                        st.text_area("Saved Cover Letter", job.cover_letter, height=200,
                                    key=f"saved_cl_{job.id}")


# === PROFILE PAGE ===
elif page == "👤 My Profile":
    st.title("👤 My Profile")

    profile = UserProfile.load()

    with st.form("profile_form"):
        st.subheader("Personal Info")
        col1, col2 = st.columns(2)
        first_name = col1.text_input("First Name", profile.first_name)
        last_name = col2.text_input("Last Name", profile.last_name)
        col3, col4 = st.columns(2)
        email = col3.text_input("Email", profile.email)
        phone = col4.text_input("Phone", profile.phone)
        location = st.text_input("Location", profile.location)

        st.subheader("Professional")
        headline = st.text_input("Headline", profile.headline,
                                placeholder="e.g., Senior Software Engineer")
        summary = st.text_area("Professional Summary", profile.summary, height=150)
        years_exp = st.number_input("Years of Experience", 0, 50, profile.years_of_experience)
        skills = st.text_area(
            "Skills (comma-separated)",
            ", ".join(profile.skills),
            placeholder="Python, JavaScript, SQL, React, ..."
        )

        st.subheader("Links")
        col5, col6 = st.columns(2)
        linkedin = col5.text_input("LinkedIn URL", profile.linkedin_url)
        github = col6.text_input("GitHub URL", profile.github_url)
        portfolio = st.text_input("Portfolio URL", profile.portfolio_url)

        st.subheader("Job Preferences")
        desired_titles = st.text_area(
            "Desired Job Titles (one per line)",
            "\n".join(profile.desired_titles),
        )
        desired_locations = st.text_area(
            "Desired Locations (one per line)",
            "\n".join(profile.desired_locations),
        )
        remote_pref = st.selectbox(
            "Remote Preference",
            ["flexible", "remote", "hybrid", "onsite"],
            index=["flexible", "remote", "hybrid", "onsite"].index(profile.remote_preference)
        )
        col7, col8 = st.columns(2)
        salary_min = col7.number_input("Salary Min ($)", 0, 1000000, profile.desired_salary_min)
        salary_max = col8.number_input("Salary Max ($)", 0, 1000000, profile.desired_salary_max)

        submitted = st.form_submit_button("💾 Save Profile", type="primary")
        if submitted:
            profile.first_name = first_name
            profile.last_name = last_name
            profile.email = email
            profile.phone = phone
            profile.location = location
            profile.headline = headline
            profile.summary = summary
            profile.years_of_experience = years_exp
            profile.skills = [s.strip() for s in skills.split(",") if s.strip()]
            profile.linkedin_url = linkedin
            profile.github_url = github
            profile.portfolio_url = portfolio
            profile.desired_titles = [t.strip() for t in desired_titles.split("\n") if t.strip()]
            profile.desired_locations = [l.strip() for l in desired_locations.split("\n") if l.strip()]
            profile.remote_preference = remote_pref
            profile.desired_salary_min = salary_min
            profile.desired_salary_max = salary_max
            profile.save()
            st.success("✅ Profile saved!")


# === SETTINGS PAGE ===
elif page == "⚙️ Settings":
    st.title("⚙️ Settings")
    st.info(
        "Settings are managed via the `.env` file in the project root. "
        "Edit that file to configure API keys, credentials, and preferences."
    )
    st.code("""
# Key settings in .env:
OPENAI_API_KEY=your-key-here
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your-password
SEARCH_INTERVAL_HOURS=6
MAX_APPLICATIONS_PER_DAY=20
AUTO_APPLY=false
    """, language="bash")

    st.subheader("Current Configuration")
    from config.settings import settings
    warnings = settings.validate()
    if warnings:
        for w in warnings:
            st.warning(f"⚠️ {w}")
    else:
        st.success("✅ All settings configured!")
