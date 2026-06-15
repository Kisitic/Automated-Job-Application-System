"""
User profile management — stores personal info, resume data, 
and job preferences for applications and AI-powered cover letters.
"""

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class UserProfile:
    """Your personal profile used for job applications."""

    # --- Personal Info ---
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin_url: str = ""
    portfolio_url: str = ""
    github_url: str = ""

    # --- Professional Summary ---
    headline: str = ""  # e.g. "Senior Software Engineer"
    summary: str = ""  # Professional summary paragraph

    # --- Experience ---
    years_of_experience: int = 0
    work_experience: list = field(default_factory=list)
    # Each entry: {"title": "", "company": "", "start_date": "", "end_date": "", "description": ""}

    # --- Education ---
    education: list = field(default_factory=list)
    # Each entry: {"degree": "", "school": "", "field": "", "graduation_year": ""}

    # --- Skills ---
    skills: list = field(default_factory=list)  # ["Python", "SQL", ...]
    certifications: list = field(default_factory=list)
    languages: list = field(default_factory=list)  # ["English", "Spanish"]

    # --- Resume ---
    resume_text: str = ""  # Plain text version of resume
    resume_pdf_path: str = ""  # Path to PDF resume

    # --- Job Preferences ---
    desired_titles: list = field(default_factory=list)
    desired_locations: list = field(default_factory=list)
    remote_preference: str = "flexible"  # remote, onsite, hybrid, flexible
    desired_salary_min: int = 0
    desired_salary_max: int = 0
    willing_to_relocate: bool = False
    work_authorization: str = ""  # e.g., "US Citizen", "H1B", etc.

    # --- Application Answers (common questions) ---
    # Pre-filled answers for common application form fields
    common_answers: dict = field(default_factory=lambda: {
        "authorized_to_work": True,
        "require_sponsorship": False,
        "willing_to_relocate": False,
        "earliest_start_date": "Immediately",
        "salary_expectation": "",
        "years_of_experience": "",
        "highest_education": "",
        "gender": "Prefer not to say",
        "ethnicity": "Prefer not to say",
        "veteran_status": "Prefer not to say",
        "disability_status": "Prefer not to say",
    })

    def save(self, filepath: Optional[str] = None):
        """Save profile to JSON file."""
        if filepath is None:
            filepath = Path(__file__).resolve().parent.parent / "data" / "user_profile.json"
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, filepath: Optional[str] = None) -> "UserProfile":
        """Load profile from JSON file."""
        if filepath is None:
            filepath = Path(__file__).resolve().parent.parent / "data" / "user_profile.json"
        filepath = Path(filepath)
        if not filepath.exists():
            profile = cls()
            profile.save(filepath)
            return profile
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def get_skills_string(self) -> str:
        return ", ".join(self.skills)

    def get_resume_summary(self) -> str:
        """Generate a text summary for AI prompts."""
        parts = [
            f"Name: {self.full_name}",
            f"Headline: {self.headline}",
            f"Summary: {self.summary}",
            f"Experience: {self.years_of_experience} years",
            f"Skills: {self.get_skills_string()}",
            f"Location: {self.location}",
        ]
        if self.work_experience:
            parts.append("Work History:")
            for exp in self.work_experience:
                parts.append(
                    f"  - {exp.get('title', '')} at {exp.get('company', '')} "
                    f"({exp.get('start_date', '')} - {exp.get('end_date', '')})"
                )
        if self.education:
            parts.append("Education:")
            for edu in self.education:
                parts.append(
                    f"  - {edu.get('degree', '')} in {edu.get('field', '')} "
                    f"from {edu.get('school', '')} ({edu.get('graduation_year', '')})"
                )
        return "\n".join(parts)
