"""
LinkedIn job scraper using Playwright browser automation.
LinkedIn requires login for full access.
"""

import asyncio
from typing import Optional

from scrapers.base_scraper import BaseScraper
from config.settings import settings


class LinkedInScraper(BaseScraper):
    """Scrape job listings from LinkedIn using browser automation."""

    BASE_URL = "https://www.linkedin.com/jobs/search/"

    def __init__(self):
        super().__init__("linkedin")

    async def search(self, query: str, location: str = "", num_pages: int = 3) -> list:
        """Search LinkedIn for jobs using Playwright."""
        jobs = []
        self.logger.info(f"Searching LinkedIn: '{query}' in '{location}'")

        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=settings.HEADLESS_BROWSER,
                    slow_mo=settings.SLOW_MO,
                )
                context = await browser.new_context(
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    )
                )
                page = await context.new_page()

                # Login if credentials available
                if settings.LINKEDIN_EMAIL and settings.LINKEDIN_PASSWORD:
                    await self._login(page)

                # Search for jobs
                for page_num in range(num_pages):
                    start = page_num * 25
                    url = (
                        f"{self.BASE_URL}?"
                        f"keywords={query}&location={location}"
                        f"&start={start}&f_TPR=r604800"  # Last 7 days
                    )
                    try:
                        await page.goto(url, wait_until="domcontentloaded",
                                        timeout=settings.BROWSER_TIMEOUT)
                        await asyncio.sleep(3)

                        page_jobs = await self._parse_results(page)
                        jobs.extend(page_jobs)
                        self.logger.info(f"  Page {page_num + 1}: found {len(page_jobs)} jobs")

                        await asyncio.sleep(3)
                    except Exception as e:
                        self.logger.error(f"Error on LinkedIn page {page_num + 1}: {e}")
                        continue

                await browser.close()

        except ImportError:
            self.logger.error("Playwright not installed. Run: pip install playwright && playwright install")
        except Exception as e:
            self.logger.error(f"LinkedIn scraper error: {e}")

        self.logger.info(f"LinkedIn total: {len(jobs)} jobs found")
        return jobs

    async def _login(self, page):
        """Login to LinkedIn."""
        try:
            self.logger.info("Logging in to LinkedIn...")
            await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            await page.locator("#username").fill(settings.LINKEDIN_EMAIL)
            await page.locator("#password").fill(settings.LINKEDIN_PASSWORD)
            await page.locator("button[type='submit']").click()
            await asyncio.sleep(5)

            # Check for security checkpoint
            if "checkpoint" in page.url:
                self.logger.warning("LinkedIn security checkpoint detected — manual intervention needed")
                await asyncio.sleep(30)  # Wait for manual action

            self.logger.info("LinkedIn login successful")
        except Exception as e:
            self.logger.error(f"LinkedIn login failed: {e}")

    async def _parse_results(self, page) -> list:
        """Parse LinkedIn search results from the page."""
        jobs = []
        try:
            # Wait for job cards
            card_locator = page.locator(
                "div.base-card, li.jobs-search-results__list-item"
            )
            await card_locator.first.wait_for(timeout=10000)

            cards = await card_locator.all()

            for card in cards:
                try:
                    # Title
                    title_loc = card.locator(
                        "h3.base-search-card__title, a.job-card-list__title"
                    )
                    title = await title_loc.first.inner_text() if await title_loc.count() > 0 else ""
                    if not title:
                        continue

                    # URL
                    link_loc = card.locator(
                        "a.base-card__full-link, a.job-card-list__title"
                    )
                    url = await link_loc.first.get_attribute("href") if await link_loc.count() > 0 else ""
                    if not url:
                        continue

                    # Company
                    company_loc = card.locator(
                        "h4.base-search-card__subtitle, span.job-card-container__primary-description"
                    )
                    company = await company_loc.first.inner_text() if await company_loc.count() > 0 else "Unknown"

                    # Location
                    location_loc = card.locator(
                        "span.job-search-card__location, li.job-card-container__metadata-item"
                    )
                    location = await location_loc.first.inner_text() if await location_loc.count() > 0 else ""

                    # Posted date
                    date_loc = card.locator("time")
                    posted_date = ""
                    if await date_loc.count() > 0:
                        posted_date = await date_loc.first.get_attribute("datetime") or ""

                    jobs.append(self._build_job_dict(
                        title=title,
                        company=company,
                        location=location,
                        description="",  # Full description requires clicking into job
                        url=url.split("?")[0],  # Clean URL
                        posted_date=posted_date,
                    ))
                except Exception as e:
                    self.logger.debug(f"Error parsing LinkedIn card: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"Error parsing LinkedIn results: {e}")

        return jobs
