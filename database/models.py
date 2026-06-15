"""
Database models and manager using SQLAlchemy + SQLite.
Stores jobs, applications, and tracking data.
"""

from datetime import datetime, timezone
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Float,
    DateTime,
    Enum as SAEnum,
)
from sqlalchemy.orm import declarative_base, sessionmaker
import enum

from config.settings import settings

Base = declarative_base()


# --- Enums ---

class JobStatus(enum.Enum):
    NEW = "new"
    REVIEWED = "reviewed"
    APPLIED = "applied"
    INTERVIEW = "interview"
    OFFERED = "offered"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"
    IGNORED = "ignored"


class JobType(enum.Enum):
    FULL_TIME = "full-time"
    PART_TIME = "part-time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    TEMPORARY = "temporary"


# --- Models ---

class Job(Base):
    """A scraped job listing."""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    company = Column(String(300), nullable=False)
    location = Column(String(300), default="")
    description = Column(Text, default="")
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_text = Column(String(200), default="")
    job_type = Column(String(50), default="full-time")
    remote = Column(Boolean, default=False)
    url = Column(String(1000), nullable=False, unique=True)
    source = Column(String(100), nullable=False)  # indeed, linkedin, etc.
    posted_date = Column(String(100), default="")
    scraped_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # --- AI Analysis ---
    match_score = Column(Float, default=0.0)  # 0-100 match score
    match_reasons = Column(Text, default="")
    skills_matched = Column(Text, default="")
    skills_missing = Column(Text, default="")

    # --- Application Status ---
    status = Column(String(50), default=JobStatus.NEW.value)
    applied_at = Column(DateTime, nullable=True)
    cover_letter = Column(Text, default="")
    notes = Column(Text, default="")

    # --- Deduplication ---
    fingerprint = Column(String(64), default="", index=True)

    def __repr__(self):
        return f"<Job {self.title} @ {self.company} ({self.source})>"


class ApplicationLog(Base):
    """Log of each application attempt."""
    __tablename__ = "application_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, nullable=False)
    action = Column(String(100), nullable=False)  # "applied", "error", "skipped"
    details = Column(Text, default="")
    screenshot_path = Column(String(500), default="")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<AppLog job_id={self.job_id} action={self.action}>"


class SearchHistory(Base):
    """Track search runs."""
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    query = Column(String(500), nullable=False)
    source = Column(String(100), nullable=False)
    results_count = Column(Integer, default=0)
    new_jobs_count = Column(Integer, default=0)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# --- Database Manager ---

class DatabaseManager:
    """Handles all database operations."""

    def __init__(self, db_url: str = None):
        self.db_url = db_url or settings.DATABASE_URL
        self.engine = create_engine(self.db_url, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def get_session(self):
        return self.Session()

    # --- Job Operations ---

    def save_job(self, job_data: dict) -> Job:
        """Save a job, skip if duplicate URL."""
        session = self.get_session()
        try:
            existing = session.query(Job).filter_by(url=job_data["url"]).first()
            if existing:
                return existing
            job = Job(**job_data)
            session.add(job)
            session.commit()
            session.refresh(job)
            return job
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def save_jobs_bulk(self, jobs_data: list) -> int:
        """Save multiple jobs, skip duplicates. Returns count of new jobs."""
        new_count = 0
        session = self.get_session()
        try:
            for job_data in jobs_data:
                existing = session.query(Job).filter_by(url=job_data["url"]).first()
                if not existing:
                    session.add(Job(**job_data))
                    new_count += 1
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
        return new_count

    def get_jobs(self, status: str = None, source: str = None, limit: int = 50) -> list:
        """Get jobs with optional filters."""
        session = self.get_session()
        try:
            query = session.query(Job)
            if status:
                query = query.filter(Job.status == status)
            if source:
                query = query.filter(Job.source == source)
            return query.order_by(Job.match_score.desc(), Job.scraped_at.desc()).limit(limit).all()
        finally:
            session.close()

    def get_new_jobs(self, limit: int = 50) -> list:
        """Get unreviewed jobs sorted by match score."""
        return self.get_jobs(status=JobStatus.NEW.value, limit=limit)

    def get_job_by_id(self, job_id: int) -> Job:
        session = self.get_session()
        try:
            return session.query(Job).filter_by(id=job_id).first()
        finally:
            session.close()

    def update_job_status(self, job_id: int, status: str, notes: str = ""):
        session = self.get_session()
        try:
            job = session.query(Job).filter_by(id=job_id).first()
            if job:
                job.status = status
                if notes:
                    job.notes = notes
                if status == JobStatus.APPLIED.value:
                    job.applied_at = datetime.now(timezone.utc)
                session.commit()
        finally:
            session.close()

    def update_job_match_score(self, job_id: int, score: float, reasons: str = "",
                                skills_matched: str = "", skills_missing: str = ""):
        session = self.get_session()
        try:
            job = session.query(Job).filter_by(id=job_id).first()
            if job:
                job.match_score = score
                job.match_reasons = reasons
                job.skills_matched = skills_matched
                job.skills_missing = skills_missing
                session.commit()
        finally:
            session.close()

    def save_cover_letter(self, job_id: int, cover_letter: str):
        session = self.get_session()
        try:
            job = session.query(Job).filter_by(id=job_id).first()
            if job:
                job.cover_letter = cover_letter
                session.commit()
        finally:
            session.close()

    # --- Application Log ---

    def log_application(self, job_id: int, action: str, details: str = "",
                        screenshot_path: str = ""):
        session = self.get_session()
        try:
            log = ApplicationLog(
                job_id=job_id, action=action, details=details,
                screenshot_path=screenshot_path
            )
            session.add(log)
            session.commit()
        finally:
            session.close()

    # --- Search History ---

    def log_search(self, query: str, source: str, results_count: int, new_jobs_count: int):
        session = self.get_session()
        try:
            entry = SearchHistory(
                query=query, source=source,
                results_count=results_count, new_jobs_count=new_jobs_count
            )
            session.add(entry)
            session.commit()
        finally:
            session.close()

    # --- Stats ---

    def get_stats(self) -> dict:
        session = self.get_session()
        try:
            total = session.query(Job).count()
            new = session.query(Job).filter_by(status=JobStatus.NEW.value).count()
            applied = session.query(Job).filter_by(status=JobStatus.APPLIED.value).count()
            interviews = session.query(Job).filter_by(status=JobStatus.INTERVIEW.value).count()
            rejected = session.query(Job).filter_by(status=JobStatus.REJECTED.value).count()
            return {
                "total_jobs": total,
                "new_unreviewed": new,
                "applied": applied,
                "interviews": interviews,
                "rejected": rejected,
            }
        finally:
            session.close()


# Singleton instance
db = DatabaseManager()
