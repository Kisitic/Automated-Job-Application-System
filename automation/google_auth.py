"""
Google Authentication helper for job applications.
Handles "Sign in with Google" OAuth flows via Playwright,
with persistent session storage to avoid repeated logins.
"""

import asyncio
import subprocess
import os
import time
from pathlib import Path
from config.settings import settings
from utils.helpers import setup_logger

logger = setup_logger("automation.google_auth")

# Selectors for Google sign-in elements on third-party sites
GOOGLE_SIGNIN_SELECTORS = [
    "button:has-text('Sign in with Google')",
    "button:has-text('Continue with Google')",
    "button:has-text('Log in with Google')",
    "a:has-text('Sign in with Google')",
    "a:has-text('Continue with Google')",
    "a:has-text('Log in with Google')",
    "[data-provider='google']",
    ".google-login",
    ".btn-google",
    ".social-google",
    "button[aria-label*='Google']",
    "a[href*='accounts.google.com/o/oauth2']",
    "a[href*='accounts.google.com/signin']",
]

# Google's own login page selectors
GOOGLE_EMAIL_INPUT = "input[type='email']"
GOOGLE_PASSWORD_INPUT = "input[type='password']"
GOOGLE_NEXT_BUTTON = "#identifierNext, button:has-text('Next')"
GOOGLE_PASSWORD_NEXT = "#passwordNext, button:has-text('Next')"


class GoogleAuth:
    """
    Manages Google sign-in for job application sites.

    Persists browser session to `data/.google_session/` so you
    only need to log in once (until session expires).
    """

    def __init__(self):
        self.email = settings.GOOGLE_EMAIL
        self.password = settings.GOOGLE_PASSWORD
        self.recovery_email = settings.GOOGLE_RECOVERY_EMAIL
        self.session_dir = Path(settings.GOOGLE_SESSION_DIR)
        self.session_dir.mkdir(parents=True, exist_ok=True)

    @property
    def is_configured(self) -> bool:
        """Check if Google credentials are set."""
        return bool(self.email and self.password)

    def has_saved_session(self) -> bool:
        """Check if a persisted browser session exists."""
        return (self.session_dir / "state.json").exists()

    def _kill_chrome_for_profile(self):
        """Kill Chrome processes using our specific profile directory to release the lock."""
        profile_dir = str(self.session_dir / "chrome_profile")

        try:
            if os.name == 'nt':
                # Find and kill only Chrome processes using our user-data-dir
                result = subprocess.run(
                    ['wmic', 'process', 'where',
                     "name='chrome.exe'", 'get', 'ProcessId,CommandLine',
                     '/format:csv'],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.splitlines():
                    if profile_dir.replace('\\', '\\\\') in line or profile_dir in line:
                        # Extract PID (last column in CSV)
                        parts = [p.strip() for p in line.split(',') if p.strip()]
                        if parts:
                            pid = parts[-1]
                            if pid.isdigit():
                                subprocess.run(
                                    ['taskkill', '/F', '/PID', pid],
                                    capture_output=True, timeout=5
                                )
                                logger.debug(f"Killed Chrome PID {pid} using our profile")
            else:
                subprocess.run(
                    ['pkill', '-f', profile_dir],
                    capture_output=True, timeout=10
                )
            time.sleep(2)
        except Exception as e:
            logger.debug(f"Chrome kill attempt: {e}")

        # Remove lock files
        profile_dir_path = self.session_dir / "chrome_profile"
        for lock_file in ["SingletonLock", "SingletonCookie", "SingletonSocket"]:
            lock_path = profile_dir_path / lock_file
            try:
                if lock_path.exists():
                    lock_path.unlink()
            except Exception:
                pass

    async def create_authenticated_context(self, playwright):
        """
        Create a Playwright browser context with Google session.

        Uses a persistent Chrome profile so Google treats it as a real
        browser (not automation). If no session exists, opens Chrome
        for manual login.

        Returns: (browser_context, None) tuple
        Note: With persistent context, browser_context acts as both
        browser and context. Call browser_context.close() to clean up.
        """
        profile_dir = str(self.session_dir / "chrome_profile")

        # Kill any existing Chrome using this profile
        self._kill_chrome_for_profile()

        context = await playwright.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            channel="chrome",
            headless=settings.HEADLESS_BROWSER,
            slow_mo=settings.SLOW_MO,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
            ],
            ignore_default_args=["--enable-automation"],
            timeout=60000,
        )

        # If profile already has cookies, trust them and skip verification.
        # The agentic browser agent will handle any sign-in prompts on the
        # actual job sites.
        cookies_db = Path(profile_dir) / "Default" / "Cookies"
        if cookies_db.exists():
            logger.info("Google session loaded (cookies exist, skipping verification)")
        else:
            # First time — need to log in
            logger.info("No saved session found, opening Google login...")
            await self._manual_google_login(context)

        return context, None

    async def _manual_google_login(self, context):
        """Open Google sign-in page and wait for the user to log in manually."""
        page = await context.new_page()

        print()
        print("=" * 55)
        print("  GOOGLE LOGIN — Please sign in manually")
        print("=" * 55)
        print()
        print("  A browser window will open to Google sign-in.")
        print("  Log in with your Google account normally.")
        print("  The bot will detect when you're done and")
        print("  save your session for future use.")
        print()

        await page.goto(
            "https://accounts.google.com/ServiceLogin",
            wait_until="domcontentloaded",
            timeout=30000,
        )

        # Wait for user to complete login (up to 3 minutes)
        # We detect success when the URL changes away from accounts.google.com
        logger.info("Waiting for manual Google login...")
        for _ in range(180):  # 3 minutes max
            await asyncio.sleep(1)
            url = page.url.lower()
            # User has logged in if redirected to myaccount or other Google page
            if any(x in url for x in [
                "myaccount.google.com",
                "accounts.google.com/b/",
                "mail.google.com",
                "google.com/webhp",
                "google.com/?",
            ]):
                logger.info("Google login detected successfully")
                print("  [OK] Login successful!")
                await page.close()
                return

        # Timeout
        await page.close()
        raise RuntimeError(
            "Google login timed out after 3 minutes. "
            "Run 'python cli.py google-auth test' to try again."
        )

    async def _perform_google_login(self, context):
        """Perform the Google sign-in flow automatically (fallback)."""
        page = await context.new_page()

        logger.info(f"Logging into Google as {self.email}...")
        await page.goto(
            "https://accounts.google.com/ServiceLogin",
            wait_until="domcontentloaded",
            timeout=30000,
        )
        await asyncio.sleep(2)

        # --- Enter email ---
        email_loc = page.locator(GOOGLE_EMAIL_INPUT)
        await email_loc.wait_for(timeout=10000)
        await email_loc.fill(self.email)
        await asyncio.sleep(0.5)

        next_loc = page.locator(GOOGLE_NEXT_BUTTON).first
        await next_loc.wait_for(timeout=5000)
        await next_loc.click()
        await asyncio.sleep(3)

        # --- Enter password ---
        try:
            pw_loc = page.locator(GOOGLE_PASSWORD_INPUT)
            await pw_loc.wait_for(timeout=10000)
            await pw_loc.fill(self.password)
            await asyncio.sleep(0.5)

            pw_next_loc = page.locator(GOOGLE_PASSWORD_NEXT).first
            await pw_next_loc.wait_for(timeout=5000)
            await pw_next_loc.click()
            await asyncio.sleep(5)
        except Exception as e:
            logger.error(f"Password entry failed: {e}")
            screenshot_path = settings.SCREENSHOTS_DIR / "google_login_error.png"
            await page.screenshot(path=str(screenshot_path))
            await page.close()
            raise RuntimeError(
                f"Google login failed at password step. "
                f"Screenshot saved to {screenshot_path}"
            )

        # --- Handle possible verification challenges ---
        await self._handle_verification(page)

        # Check login success
        if "myaccount.google.com" in page.url or "accounts.google.com/b/" in page.url:
            logger.info("Google login successful")
        elif "challenge" in page.url or "signin" in page.url:
            screenshot_path = settings.SCREENSHOTS_DIR / "google_verification.png"
            await page.screenshot(path=str(screenshot_path))
            logger.warning(
                f"Google may require manual verification. "
                f"Screenshot: {screenshot_path}"
            )
        else:
            logger.info(f"Google login completed (page: {page.url})")

        await page.close()

    async def _handle_verification(self, page):
        """Handle Google's extra verification prompts."""
        url = page.url.lower()

        # Recovery email verification
        if "challenge/selection" in url or "challenge" in url:
            logger.info("Google verification challenge detected...")
            if self.recovery_email:
                try:
                    # Try clicking "Confirm recovery email"
                    recovery_loc = page.locator(
                        "[data-challengetype='12'], "
                        "li:has-text('recovery email'), "
                        "div:has-text('Confirm your recovery email')"
                    ).first
                    if await recovery_loc.count() > 0:
                        await recovery_loc.click()
                        await asyncio.sleep(2)

                        recovery_input_loc = page.locator(
                            "input[type='email'], input[name='knowledgePreregisteredEmailResponse']"
                        ).first
                        if await recovery_input_loc.count() > 0:
                            await recovery_input_loc.fill(self.recovery_email)
                            next_loc = page.locator(
                                "button:has-text('Next')"
                            ).first
                            if await next_loc.count() > 0:
                                await next_loc.click()
                                await asyncio.sleep(3)
                                logger.info("Recovery email verification submitted")
                                return
                except Exception as e:
                    logger.warning(f"Recovery email verification failed: {e}")

            # If we get here, manual intervention may be needed
            screenshot_path = settings.SCREENSHOTS_DIR / "google_challenge.png"
            await page.screenshot(path=str(screenshot_path))
            logger.warning(
                f"Could not auto-resolve Google verification. "
                f"Screenshot: {screenshot_path}"
            )

    async def handle_google_signin_on_page(self, page) -> bool:
        """
        Detect and click a "Sign in with Google" button on a job site,
        then handle the Google OAuth popup.

        Args:
            page: Current Playwright page

        Returns:
            True if Google sign-in was completed, False otherwise
        """
        if not self.is_configured:
            logger.debug("Google credentials not configured, skipping Google sign-in")
            return False

        # Quick check: find Google sign-in button (fast, no waiting)
        google_btn = None
        for selector in GOOGLE_SIGNIN_SELECTORS:
            try:
                loc = page.locator(selector).first
                if await loc.count() > 0 and await loc.is_visible():
                    google_btn = loc
                    logger.info(f"Found Google sign-in button: {selector}")
                    break
            except Exception:
                continue

        if not google_btn:
            logger.debug("No Google sign-in button found on page")
            return False

        logger.info("Clicking Google sign-in button...")

        # Handle popup-based OAuth flow
        try:
            async with page.expect_popup(timeout=5000) as popup_info:
                await google_btn.click()

            popup = await popup_info.value
            await popup.wait_for_load_state("domcontentloaded")
            await asyncio.sleep(2)

            # Check if already logged in (session might auto-select account)
            if await self._is_account_chooser(popup):
                await self._select_google_account(popup)
            elif "accounts.google.com" in popup.url:
                await self._login_in_popup(popup)

            # Wait for popup to close (redirect back to site)
            try:
                await popup.wait_for_event("close", timeout=15000)
            except Exception:
                pass

            await asyncio.sleep(3)
            logger.info("Google sign-in completed via popup")
            return True

        except Exception:
            # Might be a redirect-based flow (no popup)
            logger.info("No popup detected, trying redirect-based Google sign-in...")
            try:
                await google_btn.click()
                await asyncio.sleep(3)

                if "accounts.google.com" in page.url:
                    if await self._is_account_chooser(page):
                        await self._select_google_account(page)
                    else:
                        await self._login_in_popup(page)

                    await asyncio.sleep(5)
                    logger.info("Google sign-in completed via redirect")
                    return True
            except Exception as e:
                logger.warning(f"Google sign-in redirect flow failed: {e}")

        return False

    async def _is_account_chooser(self, page) -> bool:
        """Check if the page is showing Google account chooser."""
        try:
            loc = page.locator(
                f"[data-email='{self.email}'], "
                f"div:has-text('{self.email}')"
            ).first
            return await loc.count() > 0
        except Exception:
            return False

    async def _select_google_account(self, page):
        """Select our account from the Google account chooser."""
        try:
            account_loc = page.locator(
                f"[data-email='{self.email}'], "
                f"div[data-identifier='{self.email}'], "
                f"li:has-text('{self.email}')"
            ).first
            if await account_loc.count() > 0:
                await account_loc.click()
                await asyncio.sleep(3)
                logger.info(f"Selected Google account: {self.email}")
            else:
                # Account not in list, click "Use another account"
                another_loc = page.locator(
                    "div:has-text('Use another account'), "
                    "li:has-text('Use another account')"
                ).first
                if await another_loc.count() > 0:
                    await another_loc.click()
                    await asyncio.sleep(2)
                    await self._login_in_popup(page)
        except Exception as e:
            logger.warning(f"Account selection failed: {e}")

    async def _login_in_popup(self, page):
        """Perform email/password login in a Google OAuth page or popup."""
        try:
            # Enter email
            email_loc = page.locator(GOOGLE_EMAIL_INPUT)
            await email_loc.wait_for(timeout=5000)
            await email_loc.fill(self.email)
            await asyncio.sleep(0.5)

            next_loc = page.locator(GOOGLE_NEXT_BUTTON).first
            await next_loc.wait_for(timeout=5000)
            await next_loc.click()
            await asyncio.sleep(3)

            # Enter password
            pw_loc = page.locator(GOOGLE_PASSWORD_INPUT)
            await pw_loc.wait_for(timeout=10000)
            await pw_loc.fill(self.password)
            await asyncio.sleep(0.5)

            pw_next_loc = page.locator(GOOGLE_PASSWORD_NEXT).first
            await pw_next_loc.wait_for(timeout=5000)
            await pw_next_loc.click()
            await asyncio.sleep(3)

            # Handle "Allow" / consent screen
            await self._handle_consent(page)

        except Exception as e:
            logger.error(f"Google popup login failed: {e}")
            screenshot_path = settings.SCREENSHOTS_DIR / "google_popup_error.png"
            try:
                await page.screenshot(path=str(screenshot_path))
            except Exception:
                pass

    async def _handle_consent(self, page):
        """Handle Google's OAuth consent/permission screen."""
        await asyncio.sleep(2)

        # Look for "Allow" or "Continue" button on consent screen
        for selector in [
            "button:has-text('Allow')",
            "button:has-text('Continue')",
            "button:has-text('Grant access')",
            "#submit_approve_access",
        ]:
            try:
                loc = page.locator(selector).first
                if await loc.count() > 0 and await loc.is_visible():
                    await loc.click()
                    await asyncio.sleep(2)
                    logger.info("Google consent/permission granted")
                    return
            except Exception:
                continue


async def test_google_login():
    """Open a browser for manual Google login and save session."""
    auth = GoogleAuth()
    profile_dir = str(auth.session_dir / "chrome_profile")

    print(f"[AUTH] Google Login Setup")
    print(f"   Email: {auth.email or '(will enter manually)'}")
    print(f"   Chrome profile: {profile_dir}")

    try:
        from playwright.async_api import async_playwright

        # Kill any existing Chrome processes holding the profile lock
        auth._kill_chrome_for_profile()

        async with async_playwright() as p:
            # Use REAL Chrome — Google won't block it
            context = await p.chromium.launch_persistent_context(
                user_data_dir=profile_dir,
                channel="chrome",
                headless=False,
                slow_mo=50,
                args=[
                    "--disable-blink-features=AutomationControlled",
                ],
                ignore_default_args=["--enable-automation"],
            )

            await auth._manual_google_login(context)

            print(f"[OK] Google session saved in Chrome profile!")
            print(f"   The bot will reuse this session for future applications.")

            await context.close()
            return True

    except ImportError:
        print("[ERROR] Playwright not installed. Run: pip install playwright && playwright install")
        return False
    except Exception as e:
        print(f"[ERROR] Google login failed: {e}")
        return False


if __name__ == "__main__":
    asyncio.run(test_google_login())
