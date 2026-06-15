"""
Browser automation engine for auto-applying to jobs.
Uses Playwright to fill forms and submit applications.
Keeps a single browser session open across all jobs.
"""

import asyncio
import mimetypes
import traceback
from pathlib import Path
from datetime import datetime, timezone

# Pre-initialize mimetypes to avoid blocking Windows registry read
# during async screenshot operations (Python 3.13 issue)
mimetypes.init()

from config.settings import settings
from config.user_profile import UserProfile
from automation.google_auth import GoogleAuth
from ai_engine.browser_agent import run_agent
from database.models import db, JobStatus
from utils.helpers import setup_logger

logger = setup_logger("automation.applier")


class JobApplier:
    """Automated job application engine using an LLM-driven browser agent."""

    def __init__(self, profile: UserProfile):
        self.profile = profile
        self.google_auth = GoogleAuth()
        self.screenshots_dir = settings.SCREENSHOTS_DIR

    async def apply_to_job_with_page(self, context, job: dict,
                                      cover_letter: str = "") -> dict:
        """
        Apply to a single job using an existing browser context.
        Opens a new tab, hands it to the agentic loop, then closes the tab.
        """
        url = job.get("url", "")
        job_id = job.get("id", 0)
        source = job.get("source", "").lower()

        if not url:
            return {"success": False, "action": "error", "details": "No URL provided"}

        logger.info(f"Applying to: {job.get('title')} @ {job.get('company')} [{source}]")

        page = None
        try:
            page = await context.new_page()

            # Navigate to job page — retry once on failure
            try:
                await page.goto(url, wait_until="domcontentloaded",
                                timeout=settings.BROWSER_TIMEOUT)
            except Exception as nav_err:
                logger.warning(f"First navigation attempt failed: {nav_err}, retrying...")
                await asyncio.sleep(2)
                await page.goto(url, wait_until="commit",
                                timeout=settings.BROWSER_TIMEOUT)
            await asyncio.sleep(3)

            # Screenshot helper — uses whichever page is active
            async def take_screenshot(stage: str):
                path = self._screenshot_path(job_id, stage)
                for _attempt in range(2):
                    try:
                        active = context.pages[-1] if context.pages else page
                        await asyncio.shield(active.screenshot(path=str(path)))
                        break
                    except asyncio.CancelledError:
                        logger.debug(f"Screenshot cancelled (signal), retry...")
                        await asyncio.sleep(0.5)
                    except Exception:
                        break
                return str(path)

            await take_screenshot("job_page")

            # ── Run the agentic loop ──
            try:
                result = await run_agent(
                    page=page,
                    profile=self.profile,
                    job=job,
                    cover_letter=cover_letter,
                    screenshot_fn=take_screenshot,
                )
            except asyncio.CancelledError:
                logger.warning(f"Agent loop cancelled for job {job_id} (signal issue)")
                result = {
                    "success": False,
                    "action": "error",
                    "details": "Agent loop interrupted by asyncio cancellation",
                }

            final_ss = await take_screenshot("final")
            result["screenshot"] = final_ss

            try:
                await page.close()
            except Exception:
                pass
            return result

        except Exception as e:
            logger.error(f"Application error for job {job_id}: {e}")
            if page:
                try:
                    err_ss = self._screenshot_path(job_id, "error")
                    await page.screenshot(path=str(err_ss))
                except Exception:
                    pass
                try:
                    await page.close()
                except Exception:
                    pass
            return {
                "success": False,
                "action": "error",
                "details": str(e)[:200],
            }

    def _screenshot_path(self, job_id: int, stage: str) -> Path:
        """Generate screenshot file path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"job_{job_id}_{stage}_{timestamp}.png"
        path = self.screenshots_dir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


async def apply_to_jobs(job_ids: list, profile: UserProfile,
                        cover_letters: dict = None) -> list:
    """
    Apply to multiple jobs using a SINGLE browser session.
    Opens the browser once, applies to each job in a new tab, then closes.
    """
    from playwright.async_api import async_playwright

    applier = JobApplier(profile)
    results = []

    async def _create_browser_context(pw_instance):
        """Create a fresh browser context, returns (browser_or_None, context)."""
        b = await pw_instance.chromium.launch(
            headless=settings.HEADLESS_BROWSER,
            slow_mo=settings.SLOW_MO,
            args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
        )
        ctx = await b.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        return b, ctx

    async with async_playwright() as pw:
        browser = None
        context = None

        # Try persistent context first (Google authenticated)
        # Only attempt if a saved Chrome profile with cookies exists.
        # Without cookies the auth flow opens a manual login prompt that
        # hangs the bot — skip straight to the fallback browser instead.
        profile_cookies = Path(
            applier.google_auth.session_dir / "chrome_profile" / "Default" / "Cookies"
        )
        has_session = applier.google_auth.is_configured and profile_cookies.exists()

        if has_session:
            logger.info("Launching Google-authenticated browser session...")
            try:
                context, _ = await applier.google_auth.create_authenticated_context(pw)
            except BaseException as e:
                logger.warning(f"Persistent Chrome context failed: {e}")
                logger.info("Falling back to regular browser session...")
                context = None
        else:
            logger.info("No saved Google session — skipping persistent context")

        # Fallback: regular browser
        if context is None:
            browser, context = await _create_browser_context(pw)

        try:
            for job_id in job_ids:
                job = db.get_job_by_id(job_id)
                if not job:
                    results.append({
                        "job_id": job_id, "success": False,
                        "action": "error", "details": "Job not found"
                    })
                    continue

                job_dict = {
                    "id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "description": job.description,
                    "url": job.url,
                    "source": job.source,
                }

                cl = (cover_letters or {}).get(job_id, job.cover_letter or "")
                try:
                    result = await applier.apply_to_job_with_page(context, job_dict, cl)
                except asyncio.CancelledError:
                    logger.warning(f"Job {job_id}: CancelledError caught, treating as non-fatal")
                    result = {
                        "success": False, "action": "error",
                        "details": "Interrupted by asyncio cancellation (signal issue)",
                    }
                except BaseException as e:
                    logger.error(f"Critical error on job {job_id}:\n{traceback.format_exc()}")
                    result = {
                        "success": False, "action": "crash",
                        "details": f"Browser crash: {str(e)[:200]}"
                    }

                result["job_id"] = job_id

                # Update database
                if result["success"]:
                    db.update_job_status(job_id, JobStatus.APPLIED.value)
                db.log_application(
                    job_id, result["action"],
                    result.get("details", ""),
                    result.get("screenshot", "")
                )

                results.append(result)
                logger.info(
                    f"Job #{job_id}: {result['action']} - "
                    f"{result.get('details', '')[:60]}"
                )

                # Check if browser is still alive — relaunch if dead
                try:
                    _test_page = await context.new_page()
                    await _test_page.close()
                except Exception:
                    logger.info("Browser connection lost, relaunching...")
                    try:
                        if browser:
                            await browser.close()
                    except Exception:
                        pass
                    browser = None
                    context = None

                    # Retry up to 3 times with increasing delay
                    for attempt in range(1, 4):
                        try:
                            await asyncio.sleep(attempt * 2)
                            browser, context = await _create_browser_context(pw)
                            logger.info(f"Browser relaunched successfully (attempt {attempt})")
                            break
                        except Exception as relaunch_err:
                            logger.warning(f"Browser relaunch attempt {attempt} failed: {relaunch_err}")
                            if attempt == 3:
                                logger.error("All browser relaunch attempts failed")
                                for remaining_id in job_ids[job_ids.index(job_id) + 1:]:
                                    results.append({
                                        "job_id": remaining_id, "success": False,
                                        "action": "error",
                                        "details": "Skipped — browser could not be relaunched"
                                    })
                                break
                    else:
                        continue  # relaunch succeeded — continue to next job
                    break  # relaunch failed — exit the job loop

                # Pause between applications
                await asyncio.sleep(5)

        finally:
            # Clean up browser — may already be disconnected
            try:
                if browser:
                    await browser.close()
                elif context:
                    await context.close()
            except Exception as e:
                logger.warning(f"Browser cleanup: {e}")

    return results
