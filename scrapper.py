import time
import re
import hashlib
import pandas as pd
from collections import Counter
from urllib.parse import urlparse

import spacy
from bs4 import BeautifulSoup
from nameparser import HumanName
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException

from reg_ex import is_potential_name

nlp = spacy.load("en_core_web_trf")


def setup_driver():
    options = Options()
    options.add_argument("--headless")  # Optional headless mode
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(service=Service(), options=options)


def extract_domain(url):
    return urlparse(url).netloc.lower()


def hash_firm_id(domain):
    return int(hashlib.md5(domain.encode()).hexdigest(), 16) % (10**8)


def detect_cookie_banner_html(driver):
    try:
        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup.find_all(["div", "section", "footer", "aside", "form"]):
            text = tag.get_text(strip=True).lower()
            if "cookie" in text and ("accept" in text or "consent" in text):
                return str(tag)[:1000]
    except Exception:
        pass
    return None


def click_consent_button(driver):
    print("[INFO] Scanning for visible accept buttons...")
    keywords = [
        "i accept",
        "accept and close",
        "accept all cookies",
        "confirm my choices",
        "accept all",
        "accept cookies",
        "allow tracking",
        "got it",
        "i agree to all cookies",
        "accept",
        "agree",
        "confirm",
        "save preferences",
        "allow all",
        "ok",
        "CONSENT",
    ]
    buttons = driver.find_elements(By.XPATH, "//button | //input")
    for btn in buttons:
        try:
            text = (btn.get_attribute("value") or btn.text or "").strip().lower()
            btn_id = btn.get_attribute("id") or ""
            if (
                any(k in text for k in keywords)
                and "close" not in text
                and btn.is_displayed()
            ):
                if btn_id == "onetrust-pc-btn-handler":
                    continue
                driver.execute_script("arguments[0].scrollIntoView(true);", btn)
                time.sleep(0.3)
                driver.execute_script("arguments[0].click();", btn)
                return True
        except Exception:
            continue
    return False


def click_consent_button_in_iframes(driver):
    print("[INFO] Scanning iframes for consent buttons...")
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    for iframe in iframes:
        try:
            driver.switch_to.frame(iframe)
            if click_consent_button(driver):
                driver.switch_to.default_content()
                return True
            driver.switch_to.default_content()
        except Exception:
            driver.switch_to.default_content()
    return False


def scroll_through_page(driver, step=500, delay=0.2):
    print("[INFO] Scrolling through the page...")
    last_height = driver.execute_script("return document.body.scrollHeight")
    current_position = 0
    while current_position < last_height:
        driver.execute_script(f"window.scrollTo(0, {current_position});")
        time.sleep(delay)
        current_position += step
        last_height = driver.execute_script("return document.body.scrollHeight")
    driver.execute_script("window.scrollTo(0, 0);")
    print("[INFO] Finished scrolling.")


def check_cookie_banner_visibility(driver):
    print("[INFO] Checking banner visibility by bounding box and style...")
    possible_ids = [
        "onetrust-banner-sdk",
        "cookie-banner",
        "cookie-consent-banner",
        "cc-window",
        "cookie-law-info-bar",
    ]
    for banner_id in possible_ids:
        try:
            banner = driver.find_element(By.ID, banner_id)
            is_visible = driver.execute_script(
                """
                var el = arguments[0];
                var style = window.getComputedStyle(el);
                var rect = el.getBoundingClientRect();
                return (
                    style.display !== 'none' &&
                    style.visibility !== 'hidden' &&
                    parseFloat(style.opacity) > 0 &&
                    rect.width > 0 &&
                    rect.height > 0
                );
            """,
                banner,
            )
            if is_visible:
                print(f"  ↳ Banner still visible: #{banner_id}")
                return True
        except NoSuchElementException:
            continue
        except Exception:
            continue
    print("[INFO] No visible cookie banner found.")
    return False


def is_valid_name_with_nameparser(name: str) -> bool:
    hn = HumanName(name)
    return bool(hn.first and hn.last)


def verify_with_spacy(text: str) -> bool:
    return any(ent.label_ == "PERSON" for ent in nlp(text).ents)


def get_all_tag_texts(soup):
    texts = []
    for tag in soup.find_all(True):
        if tag.name in ["script", "style"]:
            continue
        text = tag.get_text(strip=True)
        if text:
            parent = tag.parent
            parent_info = (
                (parent.name, tuple(sorted(parent.get("class", []))))
                if parent and parent.name
                else (None, ())
            )
            texts.append(
                {
                    "text": text,
                    "tag_name": tag.name,
                    "classes": tuple(sorted(tag.get("class", []))),
                    "parent": parent_info,
                }
            )
    return texts


def find_potential_names_from_texts(texts):
    return [item for item in texts if is_potential_name(item["text"])]


def validate_human_names(potential_names):
    return [
        item
        for item in potential_names
        if is_valid_name_with_nameparser(item["text"])
        and verify_with_spacy(item["text"])
    ]


def find_most_common_container(valid_names):
    container_stats = {}
    for item in valid_names:
        parent_name, parent_classes = item["parent"]
        if parent_name:
            key = (parent_name, parent_classes)
            container_stats[key] = container_stats.get(key, 0) + 1
        key = (item["tag_name"], item["classes"])
        container_stats[key] = container_stats.get(key, 0) + 1
    if not container_stats:
        return None, None
    (tag_name, classes), _ = max(container_stats.items(), key=lambda x: x[1])
    return tag_name, list(classes)


def extract_names_from_container(soup, tag_name, classes):
    names, seen = [], set()
    for tag in soup.find_all(tag_name):
        tag_classes = set(tag.get("class", []))
        if not all(c in tag_classes for c in classes):
            continue
        text = tag.get_text(strip=True)
        if (
            text
            and text not in seen
            and is_potential_name(text)
            and is_valid_name_with_nameparser(text)
            and verify_with_spacy(text)
        ):
            seen.add(text)
            names.append(text)
            continue
        for child in tag.find_all(recursive=False):
            text = child.get_text(strip=True)
            if (
                text
                and text not in seen
                and is_potential_name(text)
                and is_valid_name_with_nameparser(text)
                and verify_with_spacy(text)
            ):
                seen.add(text)
                names.append(text)
    return names


# Additional patterns from integrated scraper
def find_attorneys_by_listitem(soup):
    """Pattern 1: Look for role='listitem' containers (like Chartwell LLP)"""
    names = []
    listitem_containers = soup.find_all("div", attrs={"role": "listitem"})
    if listitem_containers:
        print(f"[INFO] Found {len(listitem_containers)} listitem containers")
        for container in listitem_containers:
            name_tag = container.find(["h1", "h2", "h3", "h4", "h5", "h6"])
            if name_tag:
                name = name_tag.get_text(strip=True)
                if (
                    is_potential_name(name)
                    and is_valid_name_with_nameparser(name)
                    and verify_with_spacy(name)
                ):
                    names.append({"name": name, "container": container})
    return names


def find_attorneys_by_profile_pattern(soup):
    """Pattern 1.5: Look for attorney profile containers with title/location"""
    names = []
    # Exclude news/blog content
    exclude_words = [
        "news", "article", "blog", "welcomes", "featured",
        "obtains", "recognized", "executive", "supreme", "court", "rulings"
    ]
    
    for tag in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        text = tag.get_text(strip=True)
        if (
            len(text.split()) <= 4
            and not any(word.lower() in text.lower() for word in exclude_words)
            and is_potential_name(text)
            and is_valid_name_with_nameparser(text)
            and verify_with_spacy(text)
        ):
            container = tag.find_parent(["div", "li", "section", "article"])
            if container:
                # Check for title/location patterns
                has_title = container.find(
                    "p", string=re.compile(
                        r"(Partner|Associate|Of Counsel|Attorney|Lawyer)",
                        re.IGNORECASE
                    )
                )
                has_location = container.find(
                    "p", string=re.compile(r"[A-Z]{2}$")
                )
                if has_title or has_location:
                    names.append({"name": text, "container": container})
    return names


def find_attorneys_by_class(soup):
    """Pattern 2: Look for common attorney listing classes"""
    names = []
    attorney_classes = [
        "attorney", "lawyer", "partner", "associate",
        "team-member", "attorney-item", "lawyer-item",
        "partner-item", "associate-item",
    ]
    
    for class_name in attorney_classes:
        containers = soup.find_all(class_=re.compile(class_name, re.IGNORECASE))
        if containers:
            print(f"[INFO] Found {len(containers)} containers with class '{class_name}'")
            for container in containers:
                name_tag = container.find(["h1", "h2", "h3", "h4", "h5", "h6", "strong", "b"])
                if name_tag:
                    name = name_tag.get_text(strip=True)
                    if (
                        is_potential_name(name)
                        and is_valid_name_with_nameparser(name)
                        and verify_with_spacy(name)
                    ):
                        names.append({"name": name, "container": container})
            if names:
                break
    return names


# Save functions
def save_html_snippets(domain, names, soup, html_fn="results/html_snippets.txt"):
    with open(html_fn, "a", encoding="utf-8") as f:
        f.write(f"\n\n===== {domain} HTML Snippets =====\n")
        for name in names:
            tag = soup.find(string=re.compile(re.escape(name)))
            if tag:
                container = tag.find_parent(["li", "div", "tr", "section", "article"])
                if container:
                    f.write(f"\n--- Name: {name} ---\n")
                    f.write(str(container) + "\n")
                    f.write("--- End of snippet ---\n")


def save_domain_results(domain, names, soup, fn="results/results_temp.txt"):
    with open(fn, "a", encoding="utf-8") as f:
        f.write(f"\n\n===== {domain} ({len(names)}) =====\n")
        for n in names:
            f.write(n + "\n")
    save_html_snippets(domain, names, soup)


# Core wrapped scraper
def run_combined_scraper(domain, firm_name):
    driver = setup_driver()
    try:
        print(f"\n===== Processing {domain} ({firm_name}) =====")
        driver.get(domain)
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        scroll_through_page(driver)
        if click_consent_button(driver) or click_consent_button_in_iframes(driver):
            print("[INFO] Consent button clicked.")
        else:
            print("[WARN] No consent button clicked.")
        time.sleep(3)
        if check_cookie_banner_visibility(driver):
            print("[WARN] Cookie banner still visible after clicking.")
        
        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # Try multiple patterns to find attorneys
        names = []
        
        # Pattern 1: Look for role="listitem" containers
        attorneys = find_attorneys_by_listitem(soup)
        if attorneys:
            print(f"[INFO] Pattern 1 (listitem) found {len(attorneys)} attorneys")
            names = [a["name"] for a in attorneys]
        
        # Pattern 1.5: Look for attorney profile containers with title/location
        if not names:
            attorneys = find_attorneys_by_profile_pattern(soup)
            if attorneys:
                print(f"[INFO] Pattern 1.5 (profile) found {len(attorneys)} attorneys")
                names = [a["name"] for a in attorneys]
        
        # Pattern 2: Look for common attorney listing classes
        if not names:
            attorneys = find_attorneys_by_class(soup)
            if attorneys:
                print(f"[INFO] Pattern 2 (class) found {len(attorneys)} attorneys")
                names = [a["name"] for a in attorneys]
        
        # Pattern 3: Fallback to generic container detection
        if not names:
            print("[INFO] Using generic name extraction approach (Pattern 3)")
            all_texts = get_all_tag_texts(soup)
            potential_names = find_potential_names_from_texts(all_texts)
            valid_names = validate_human_names(potential_names)
            tag_name, classes = find_most_common_container(valid_names)
            if tag_name:
                names = extract_names_from_container(soup, tag_name, classes)
        
        if names:
            print(f"✅ Found {len(names)} names:")
            for n in names:
                print("  -", n)
            save_domain_results(domain, names, soup)
        else:
            print("⚠️ Could not determine common container for names.")
    finally:
        driver.quit()


# Batch runner
def main():
    df = pd.read_excel("data/attorney_list.xlsx")
    for _, row in df.iterrows():
        url = row["Attorney Page URL"]
        firm_name = row.get("FIRM NAME", "Unknown Firm")
        if not isinstance(url, str) or not url.startswith("http"):
            continue
        domain = urlparse(url).netloc
        try:
            run_combined_scraper(url, firm_name)
        except Exception as e:
            print(f"❌ Error scraping {domain}: {e}")


if __name__ == "__main__":
    main()
