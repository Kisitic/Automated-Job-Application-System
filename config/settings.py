"""
Global application settings and configuration loader.
Loads from .env file and provides defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


class Settings:
    """Central settings for the Job Application Bot."""

    # --- Application ---
    APP_NAME = "CV Applier Bot"
    APP_VERSION = "1.0.0"
    BASE_DIR = BASE_DIR
    DATA_DIR = BASE_DIR / "data"
    LOGS_DIR = BASE_DIR / "logs"
    RESUMES_DIR = BASE_DIR / "data" / "resumes"
    SCREENSHOTS_DIR = BASE_DIR / "data" / "screenshots"

    # --- Database ---
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'data' / 'job_bot.db'}")

    # --- AI / LLM ---
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

    # --- Job Search Preferences ---
    JOB_TITLES = os.getenv("JOB_TITLES", "").split(",") if os.getenv("JOB_TITLES") else []
    JOB_LOCATIONS = os.getenv("JOB_LOCATIONS", "").split(",") if os.getenv("JOB_LOCATIONS") else []
    REMOTE_ONLY = os.getenv("REMOTE_ONLY", "false").lower() == "true"
    SALARY_MIN = int(os.getenv("SALARY_MIN", "0"))
    SALARY_MAX = int(os.getenv("SALARY_MAX", "0"))
    JOB_TYPE = os.getenv("JOB_TYPE", "full-time")  # full-time, part-time, contract

    # --- Job Sites to Scrape ---
    ENABLED_SCRAPERS = os.getenv(
        "ENABLED_SCRAPERS", "indeed,linkedin,remoteok,glassdoor,jobicy,weworkremotely,himalayas"
    ).split(",")

    # --- Browser Automation ---
    HEADLESS_BROWSER = os.getenv("HEADLESS_BROWSER", "true").lower() == "true"
    BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30000"))  # milliseconds
    SLOW_MO = int(os.getenv("SLOW_MO", "100"))  # slow down actions (ms)

    # --- LinkedIn Credentials ---
    LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
    LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")

    # --- Indeed Credentials ---
    INDEED_EMAIL = os.getenv("INDEED_EMAIL", "")
    INDEED_PASSWORD = os.getenv("INDEED_PASSWORD", "")

    # --- Google Credentials (for "Sign in with Google" on job sites) ---
    GOOGLE_EMAIL = os.getenv("GOOGLE_EMAIL", "")
    GOOGLE_PASSWORD = os.getenv("GOOGLE_PASSWORD", "")
    GOOGLE_RECOVERY_EMAIL = os.getenv("GOOGLE_RECOVERY_EMAIL", "")
    GOOGLE_SESSION_DIR = BASE_DIR / "data" / ".google_session"

    # --- Email Notifications ---
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL", "")

    # --- Scheduler ---
    SEARCH_INTERVAL_HOURS = int(os.getenv("SEARCH_INTERVAL_HOURS", "6"))
    MAX_APPLICATIONS_PER_DAY = int(os.getenv("MAX_APPLICATIONS_PER_DAY", "20"))

    # --- Application Mode ---
    AUTO_APPLY = os.getenv("AUTO_APPLY", "false").lower() == "true"
    REVIEW_BEFORE_APPLY = os.getenv("REVIEW_BEFORE_APPLY", "true").lower() == "true"

    @classmethod
    def ensure_directories(cls):
        """Create required directories if they don't exist."""
        for directory in [cls.DATA_DIR, cls.LOGS_DIR, cls.RESUMES_DIR, cls.SCREENSHOTS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def validate(cls):
        """Validate critical settings."""
        warnings = []
        if not cls.OPENAI_API_KEY:
            warnings.append("OPENAI_API_KEY not set — AI features disabled")
        if not cls.JOB_TITLES:
            warnings.append("JOB_TITLES not set — you must configure target job titles")
        if not cls.LINKEDIN_EMAIL and "linkedin" in cls.ENABLED_SCRAPERS:
            warnings.append("LINKEDIN credentials not set — LinkedIn scraping disabled")
        if not cls.GOOGLE_EMAIL:
            warnings.append("GOOGLE_EMAIL not set — Google sign-in auto-apply disabled")
        return warnings


settings = Settings()
settings.ensure_directories()
