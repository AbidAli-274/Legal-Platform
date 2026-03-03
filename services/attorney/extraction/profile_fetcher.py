"""
Profile page HTML fetcher for Stage 2.
Uses Selenium to fetch profile page and returns body HTML (no file I/O).
"""
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def fetch_page_html(driver, url, wait_time=2):
    """Fetch page HTML using Selenium driver."""
    try:
        driver.get(url)
        time.sleep(wait_time)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        return driver.page_source
    except Exception:
        return None


def extract_main_body(html):
    """
    Extract the full body content from profile page HTML.
    Removes script/style elements, keeps everything else.
    """
    if not html:
        return None
    soup = BeautifulSoup(html, "html.parser")
    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    body = soup.find("body")
    if body is None:
        return str(soup)
    return str(body)
