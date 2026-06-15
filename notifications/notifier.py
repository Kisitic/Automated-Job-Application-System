"""
Notification system — email and desktop alerts.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from config.settings import settings
from utils.helpers import setup_logger

logger = setup_logger("notifications")


class EmailNotifier:
    """Send email notifications about job search updates."""

    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.email = settings.SMTP_EMAIL
        self.password = settings.SMTP_PASSWORD
        self.recipient = settings.NOTIFICATION_EMAIL or self.email

    def is_configured(self) -> bool:
        return bool(self.email and self.password)

    def send(self, subject: str, body: str, html: bool = False):
        """Send an email notification."""
        if not self.is_configured():
            logger.warning("Email not configured — skipping notification")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"[CV Applier Bot] {subject}"
            msg["From"] = self.email
            msg["To"] = self.recipient

            if html:
                msg.attach(MIMEText(body, "html"))
            else:
                msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.email, self.password)
                server.sendmail(self.email, self.recipient, msg.as_string())

            logger.info(f"Email sent: {subject}")
            return True

        except Exception as e:
            logger.error(f"Email failed: {e}")
            return False

    def send_new_jobs_alert(self, jobs: list):
        """Send notification about new matching jobs."""
        if not jobs:
            return

        subject = f"{len(jobs)} New Matching Jobs Found!"
        lines = [f"🔍 Found {len(jobs)} new job matches:\n"]
        for job in jobs[:20]:
            score = job.get("match_score", 0)
            lines.append(
                f"• [{score:.0f}% match] {job.get('title', '')} "
                f"@ {job.get('company', '')} ({job.get('location', '')})\n"
                f"  {job.get('url', '')}\n"
            )
        body = "\n".join(lines)
        self.send(subject, body)

    def send_application_summary(self, results: list):
        """Send summary of application attempts."""
        successful = [r for r in results if r.get("success")]
        failed = [r for r in results if not r.get("success")]

        subject = f"Applied to {len(successful)}/{len(results)} jobs"
        lines = [f"📋 Application Summary:\n"]
        lines.append(f"✅ Successful: {len(successful)}")
        lines.append(f"❌ Failed: {len(failed)}\n")

        for r in failed:
            lines.append(f"  - Job #{r.get('job_id')}: {r.get('details', 'Unknown error')}")

        body = "\n".join(lines)
        self.send(subject, body)


class DesktopNotifier:
    """Desktop toast notifications (Windows/Mac/Linux)."""

    @staticmethod
    def notify(title: str, message: str):
        """Show a desktop notification."""
        try:
            from plyer import notification
            notification.notify(
                title=title,
                message=message,
                app_name="CV Applier Bot",
                timeout=10,
            )
        except ImportError:
            logger.debug("plyer not installed — desktop notifications unavailable")
        except Exception as e:
            logger.debug(f"Desktop notification error: {e}")


# Singleton instances
email_notifier = EmailNotifier()
desktop_notifier = DesktopNotifier()
