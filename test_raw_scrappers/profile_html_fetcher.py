"""
Profile HTML Fetcher
Opens attorney profile URLs and saves the main body HTML to a text file.
This separates the slow browser work from the fast extraction work.

Output format in profile_html_snippets.txt:
    ===PROFILE_START===
    Name: Attorney Name
    Firm: Firm Name
    URL: https://...
    ---HTML---
    <html content>22
    ===PROFILE_END===
"""

import time
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# ============================================================================
# BROWSER SETUP
# ============================================================================

def setup_browser(headless=True):
    """Set up Selenium Chrome browser with appropriate options."""
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument("--headless=new")
    
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    
    # Set a realistic user agent
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Set page load timeout
    driver.set_page_load_timeout(30)
    
    return driver


def fetch_page_html(driver, url, wait_time=2):
    """Fetch page HTML using Selenium."""
    try:
        driver.get(url)
        # Wait for page to load
        time.sleep(wait_time)
        
        # Wait for body to be present
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        return driver.page_source
    except Exception as e:
        print(f"  [ERROR] Failed to load {url}: {e}")
        return None


# ============================================================================
# HTML BODY EXTRACTION - Full body for testing (no exclusions)
# ============================================================================

def extract_main_body(html):
    """
    Extract the full body content from a profile page HTML.
    Only removes script/style elements, keeps everything else including sidebars.
    """
    if not html:
        return None
    
    soup = BeautifulSoup(html, "html.parser")
    
    # Only remove script and style elements (not visible content)
    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    
    # Return the full body without any exclusions
    body = soup.find("body")
    
    if body is None:
        return str(soup)
    
    return str(body)


# ============================================================================
# FILE I/O
# ============================================================================

def load_attorneys_from_excel(filepath="results/extracted_details_final.xlsx"):
    """Load attorney data from Excel file."""
    df = pd.read_excel(filepath)
    print(f"[INFO] Loaded {len(df)} attorneys from {filepath}")
    return df


def save_html_snippet(f, name, firm, url, html):
    """Save a single profile HTML snippet to file."""
    f.write("===PROFILE_START===\n")
    f.write(f"Name: {name}\n")
    f.write(f"Firm: {firm}\n")
    f.write(f"URL: {url}\n")
    f.write("---HTML---\n")
    f.write(html)
    f.write("\n===PROFILE_END===\n\n")


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("=" * 60)
    print("ATTORNEY PROFILE HTML FETCHER")
    print("=" * 60)
    
    # Load attorneys from Excel
    input_file = "results/extracted_details_final.xlsx"
    if not Path(input_file).exists():
        print(f"[ERROR] Input file not found: {input_file}")
        return
    
    df = load_attorneys_from_excel(input_file)
    
    # Filter to only attorneys with profile URLs
    df_with_urls = df[df["Profile URL"].notna() & (df["Profile URL"] != "")]
    print(f"[INFO] {len(df_with_urls)} attorneys have profile URLs")
    
    if len(df_with_urls) == 0:
        print("[WARN] No attorneys with profile URLs found")
        return
    
    # Output file
    output_file = "results/profile_html_snippets.txt"
    
    # Set up browser
    print("[INFO] Setting up browser...")
    driver = setup_browser(headless=True)
    
    # Statistics
    stats = {
        "processed": 0,
        "success": 0,
        "failed": 0,
    }
    
    try:
        print(f"\n[INFO] Fetching profile pages and saving to {output_file}...\n")
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("ATTORNEY PROFILE HTML SNIPPETS\n")
            f.write("=" * 60 + "\n")
            f.write("Generated by profile_html_fetcher.py\n")
            f.write("=" * 60 + "\n\n")
            
            for idx, row in df_with_urls.iterrows():
                name = row.get("Name", "Unknown")
                firm = row.get("Firm", "Unknown")
                profile_url = row.get("Profile URL", "")
                
                if not profile_url or pd.isna(profile_url):
                    continue
                
                stats["processed"] += 1
                print(f"[{stats['processed']}/{len(df_with_urls)}] {name}")
                print(f"    URL: {profile_url}")
                
                # Fetch page HTML
                html = fetch_page_html(driver, profile_url, wait_time=2)
                
                if not html:
                    stats["failed"] += 1
                    print("    [FAILED] Could not load page")
                    continue
                
                # Extract main body content
                main_body = extract_main_body(html)
                
                if not main_body:
                    stats["failed"] += 1
                    print("    [FAILED] Could not extract main body")
                    continue
                
                # Save to file
                save_html_snippet(f, name, firm, profile_url, main_body)
                stats["success"] += 1
                print(f"    [OK] Saved ({len(main_body)} chars)")
                
                # Small delay between requests
                time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user")
    
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Close browser
        print("\n[INFO] Closing browser...")
        driver.quit()
    
    # Summary
    print("\n" + "=" * 60)
    print("FETCH SUMMARY")
    print("=" * 60)
    print(f"  Total Processed:    {stats['processed']}")
    print(f"  Successful:         {stats['success']}")
    print(f"  Failed:             {stats['failed']}")
    print(f"  Output File:        {output_file}")
    print("=" * 60)
    print("\n[INFO] Now run profile_page_extractor.py to extract details from saved HTML")


if __name__ == "__main__":
    main()

