"""Build user profile from parsed CV data."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.user_profile import UserProfile

profile = UserProfile(
    # --- Personal Info ---
    first_name="Isaac",
    last_name="Izunna",
    email="izunnaisaac4047@gmail.com",
    phone="+2348149053415",
    location="Lagos, Nigeria",
    linkedin_url="https://linkedin.com/in/izunna-isaac",
    portfolio_url="",
    github_url="",

    # --- Professional Summary ---
    headline="AI Engineer & Business Analyst",
    summary=(
        "AI Engineer and Business Analyst with hands-on experience designing agentic AI systems, "
        "developing secure API integrations, and building automation solutions for enterprise financial "
        "environments. Proven ability to reduce manual operations by 40%, cut support tickets by 50%, "
        "and accelerate insight delivery for executives. Skilled in Node.js, JavaScript, Python, SQL, "
        "and modern AI frameworks. Adept at translating business needs into scalable, compliant, "
        "and high-adoption AI solutions."
    ),

    # --- Experience ---
    years_of_experience=4,
    work_experience=[
        {
            "title": "AI Engineer / Business Analyst",
            "company": "Union Bank of Nigeria",
            "start_date": "2023-11",
            "end_date": "Present",
            "description": (
                "Engineered enterprise AI agents for natural language insights and workflows. "
                "Designed secure API integration layers (Node.js + Python) for Copilot-to-Oracle DB. "
                "Built Customer Insights AI Engine reducing executive reporting by 70%. "
                "Developed Bank Knowledge Copilot decreasing support tickets by 50%. "
                "Automated 15 high-impact processes, freeing 40% staff time. "
                "Led end-to-end BA activities achieving 90% adoption."
            ),
        },
        {
            "title": "Business Data Analyst",
            "company": "Pitisa",
            "start_date": "2022-01",
            "end_date": "2023-10",
            "description": (
                "Designed executive-level Power BI dashboards reducing decision-making cycle by 60%. "
                "Automated reporting workflows using Power Automate and Python, eliminating 90% manual work. "
                "Integrated BI insights into operations, 20% faster customer order fulfillment."
            ),
        },
        {
            "title": "Research Analyst",
            "company": "State Bureau of Statistics",
            "start_date": "2021-01",
            "end_date": "2022-01",
            "description": (
                "Improved national data collection workflows by 30%. "
                "Mapped business processes and documented requirements, reducing data-entry errors by 25%. "
                "Conducted survey data analysis supporting government decisions."
            ),
        },
    ],

    # --- Education ---
    education=[
        {
            "degree": "B.Sc.",
            "school": "Nnamdi Azikiwe University",
            "field": "Statistics",
            "graduation_year": "",
        },
    ],

    # --- Skills ---
    skills=[
        "Python", "Node.js", "JavaScript", "SQL", "REST APIs",
        "AI Engineering", "Agentic AI", "LLM", "OpenAI", "Copilot",
        "Business Analysis", "Data Analysis", "Power BI",
        "Microservices", "JSON", "Agile", "Waterfall",
        "Compliance Management", "Digital Transformation",
        "Process Automation", "Requirements Gathering", "UAT",
    ],
    certifications=[
        "Google Project Management",
        "Google Data Analytics",
        "Google Analytics for Beginners",
    ],
    languages=["English"],

    # --- Resume ---
    resume_text=Path("ai_engine/cv/cv_text.txt").read_text(encoding="utf-8"),
    resume_pdf_path=str(Path("ai_engine/cv/Isaac_Izunna CV.pdf").resolve()),

    # --- Job Preferences (defaults — Isaac can adjust) ---
    desired_titles=[
        "AI Engineer",
        "Business Analyst",
        "Data Analyst",
        "Python Developer",
        "Software Engineer",
        "Machine Learning Engineer",
    ],
    desired_locations=["Remote", "Lagos", "London", "United States"],
    remote_preference="flexible",
    desired_salary_min=50000,
    desired_salary_max=150000,
    willing_to_relocate=True,
    work_authorization="",

    # --- Common Application Answers ---
    common_answers={
        "authorized_to_work": True,
        "require_sponsorship": True,
        "willing_to_relocate": True,
        "earliest_start_date": "Immediately",
        "salary_expectation": "Negotiable",
        "years_of_experience": "4",
        "highest_education": "Bachelor's Degree",
        "gender": "Male",
        "ethnicity": "Prefer not to say",
        "veteran_status": "No",
        "disability_status": "No",
    },
)

profile.save()
print("✅ Profile saved successfully!")
print()
print(f"Name:       {profile.full_name}")
print(f"Email:      {profile.email}")
print(f"Phone:      {profile.phone}")
print(f"Headline:   {profile.headline}")
print(f"Experience: {profile.years_of_experience} years")
print(f"Skills:     {profile.get_skills_string()}")
print(f"Targets:    {', '.join(profile.desired_titles)}")
print(f"Locations:  {', '.join(profile.desired_locations)}")
print(f"Resume PDF: {profile.resume_pdf_path}")
