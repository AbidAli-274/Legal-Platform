"""Helpers that dismiss cookie banners in a Selenium driver.

``try_saved_cookie_selector`` replays a selector that worked before.
``handle_cookie_banner`` searches the page for an accept button.
Both return ``(clicked, selector_type, selector_value, button_text, banner_removed)``.
"""
import logging
import time

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By

logger = logging.getLogger(__name__)

ACCEPT_WORDS = ("accept all", "accept cookies", "accept", "agree", "allow all", "got it", "i understand")

BY_TYPES = {
    "css": By.CSS_SELECTOR,
    "css_selector": By.CSS_SELECTOR,
    "xpath": By.XPATH,
    "id": By.ID,
}

NOT_CLICKED = (False, None, None, None, False)


def _click(driver, element):
    try:
        element.click()
    except WebDriverException:
        driver.execute_script("arguments[0].click();", element)


def _banner_gone(driver, locator):
    try:
        return not any(e.is_displayed() for e in driver.find_elements(*locator))
    except WebDriverException:
        return True


def try_saved_cookie_selector(driver, domain, selector_type, selector_value):
    """Click the element a previous run recorded for ``domain``."""
    by = BY_TYPES.get((selector_type or "").lower())
    if by is None or not selector_value:
        return NOT_CLICKED
    try:
        elements = [e for e in driver.find_elements(by, selector_value) if e.is_displayed()]
        if not elements:
            return NOT_CLICKED
        text = (elements[0].text or "").strip()
        _click(driver, elements[0])
        time.sleep(1)
        return True, selector_type, selector_value, text, _banner_gone(driver, (by, selector_value))
    except WebDriverException as exc:
        logger.warning("Saved cookie selector failed for %s: %s", domain, exc)
        return NOT_CLICKED


def handle_cookie_banner(driver, domain, firm_name=None):
    """Find a visible accept button by its text and click it."""
    for word in ACCEPT_WORDS:
        xpath = (
            "//*[self::button or self::a or @role='button']"
            "[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
            f"'abcdefghijklmnopqrstuvwxyz'), '{word}')]"
        )
        try:
            candidates = [e for e in driver.find_elements(By.XPATH, xpath) if e.is_displayed()]
        except WebDriverException:
            continue
        if not candidates:
            continue
        text = (candidates[0].text or "").strip()
        try:
            _click(driver, candidates[0])
        except WebDriverException as exc:
            logger.warning("Could not click cookie button for %s: %s", firm_name or domain, exc)
            continue
        time.sleep(1)
        logger.info("Accepted cookies for %s using %r", firm_name or domain, text)
        return True, "xpath", xpath, text, _banner_gone(driver, (By.XPATH, xpath))
    logger.info("No cookie banner found for %s", firm_name or domain)
    return NOT_CLICKED
