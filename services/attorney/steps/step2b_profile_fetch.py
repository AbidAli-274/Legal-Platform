"""
Stage 2: Profile URL extraction and profile page HTML fetch.
For each firm's AttorneyContainers, extract profile URL from container HTML,
fetch the profile page, and save profile_url and profile_page_html on the container.
"""
import logging
import time
from typing import Dict, Any
from bs4 import BeautifulSoup
from attorneys.models import AttorneyPage
from firms.models import Firm
from attorneys.models import AttorneyContainer
from ..extraction import (
    get_base_url,
    extract_profile_url,
    fetch_page_html,
    extract_main_body,
)

logger = logging.getLogger(__name__)

# Delay between profile page fetches (seconds)
FETCH_DELAY_SEC = 1


class ProfileFetchStep:
    """Stage 2: Extract profile URLs from containers and fetch profile page HTML."""

    def __init__(self, firm: Firm):
        self.firm = firm
        self.firm_name = firm.name
        self.firm_id = firm.id

    def execute(self) -> Dict[str, Any]:
        """Execute Stage 2: For each container, extract profile URL and fetch profile HTML."""
        logger.info(f"Stage 2: Profile fetch for firm {self.firm_name}")
        step_start = time.time()

        try:
            containers = AttorneyContainer.objects.filter(
                firm=self.firm
            ).exclude(
                status="completed"
            ).order_by("id")

            total = containers.count()
            if total == 0:
                logger.info(f"No containers to process for firm {self.firm_name}")
                return self._result(step_start, 0, 0, 0, None)

            base_url = self._get_base_url()
            driver = self._setup_driver()
            fetched = 0
            skipped_no_url = 0
            failed = 0

            try:
                for container in containers:
                    if not container.html_snippet:
                        continue
                    soup = BeautifulSoup(container.html_snippet, "html.parser")
                    profile_url = extract_profile_url(soup, base_url)
                    if not profile_url:
                        skipped_no_url += 1
                        continue
                    html = fetch_page_html(driver, profile_url, wait_time=2)
                    if not html:
                        failed += 1
                        time.sleep(FETCH_DELAY_SEC)
                        continue
                    main_body = extract_main_body(html)
                    if not main_body:
                        failed += 1
                        time.sleep(FETCH_DELAY_SEC)
                        continue
                    container.profile_url = profile_url
                    container.profile_page_html = main_body
                    container.save(update_fields=["profile_url", "profile_page_html"])
                    fetched += 1
                    logger.info(f"  Fetched profile for container {container.id}: {profile_url[:60]}...")
                    time.sleep(FETCH_DELAY_SEC)
            finally:
                if driver:
                    try:
                        driver.quit()
                    except Exception as e:
                        logger.warning(f"Driver quit: {e}")

            return self._result(
                step_start, total, fetched, failed, None,
                skipped_no_url=skipped_no_url,
            )
        except Exception as e:
            logger.error(f"Stage 2 failed for {self.firm_name}: {e}", exc_info=True)
            return self._result(time.time() - step_start, 0, 0, 0, str(e))

    def _get_base_url(self):
        """Get base URL for the firm (from attorney page or domain)."""
        ap = AttorneyPage.objects.filter(firm_id=self.firm_id).first()
        if ap and ap.attorney_page:
            return get_base_url(ap.attorney_page)
        if self.firm.domain:
            domain = self.firm.domain.strip()
            if not domain.startswith("http"):
                return f"https://{domain}"
            return get_base_url(domain)
        return None

    def _setup_driver(self):
        """Set up Selenium Chrome driver (headless)."""
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service

        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.set_capability("pageLoadStrategy", "normal")
        driver = webdriver.Chrome(service=Service(), options=options)
        driver.set_page_load_timeout(30)
        return driver

    def _result(
        self,
        step_start,
        total,
        fetched,
        failed,
        error,
        skipped_no_url=0,
    ):
        step_time = time.time() - step_start
        return {
            "status": "error" if error else "success",
            "success": not bool(error),
            "processing_time": step_time,
            "error": error,
            "total_containers": total,
            "profiles_fetched": fetched,
            "fetch_failed": failed,
            "skipped_no_profile_url": skipped_no_url,
        }
