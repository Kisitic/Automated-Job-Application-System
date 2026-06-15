"""
Logging and general utilities.
"""

import logging
import hashlib
import re
from pathlib import Path
from datetime import datetime


def setup_logger(name: str, log_file: str = None, level=logging.INFO) -> logging.Logger:
    """Create a logger with console and optional file output."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # File handler
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setFormatter(formatter)
        logger.addHandler(fh)

    return logger


def generate_job_fingerprint(title: str, company: str, location: str) -> str:
    """Generate a deduplication fingerprint for a job."""
    normalized = f"{title.lower().strip()}|{company.lower().strip()}|{location.lower().strip()}"
    return hashlib.md5(normalized.encode()).hexdigest()


def clean_text(text: str) -> str:
    """Clean scraped text — remove extra whitespace, HTML artifacts."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)  # Remove HTML tags
    text = re.sub(r"\s+", " ", text)  # Collapse whitespace
    text = re.sub(r"&[a-zA-Z]+;", " ", text)  # Remove HTML entities
    return text.strip()


def extract_salary(text: str) -> tuple:
    """Try to extract salary range from text. Returns (min, max) or (0, 0)."""
    if not text:
        return 0, 0
    # Match patterns like "$80,000 - $120,000" or "$80k - $120k"
    pattern = r"\$?([\d,]+)\s*[kK]?\s*[-–to]+\s*\$?([\d,]+)\s*[kK]?"
    match = re.search(pattern, text)
    if match:
        low = int(match.group(1).replace(",", ""))
        high = int(match.group(2).replace(",", ""))
        # Handle "k" notation
        if low < 1000:
            low *= 1000
        if high < 1000:
            high *= 1000
        return low, high
    return 0, 0


def truncate(text: str, max_length: int = 500) -> str:
    """Truncate text to a max length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def format_timestamp(dt: datetime = None) -> str:
    """Format a datetime for display."""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M")
