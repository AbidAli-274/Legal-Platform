import re
import time
import pandas as pd
from datetime import datetime
from collections import Counter, defaultdict
from urllib.parse import urlparse
from bs4 import BeautifulSoup, Tag
import os

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, StaleElementReferenceException

# Import LLM fallback functions
try:
    from job_list_LLM import fetch_html_content, extract_job_containers_from_html
except ImportError:
    print("Warning: job_list_LLM module not found. LLM fallback functionality will be disabled.")
    # Create stub functions
    def fetch_html_content(url):
        print(f"LLM fetch_html_content not available for: {url}")
        return None
    
    def extract_job_containers_from_html(html_content, api_key):
        print("LLM extract_job_containers_from_html not available")
        return []

from legalData.settings import OPENAI_API_KEY

# Import openai for link analysis
try:
    import openai
except ImportError:
    print("Warning: openai package not installed. LLM link analysis will not be available.")
    openai = None

def setup_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    return webdriver.Chrome(service=Service(), options=options)

def wait_for_page_load(driver, timeout=30):
    try:
        # Wait for document.readyState to be 'complete'
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
        # Wait for any dynamic content to load
        time.sleep(3)
        
        # Wait for common job listing elements
        selectors = [
            "div.row",  # iCIMS structure
            "ul.results_list",  # Simple list structure
            "div.job-listing",  # Generic job listing
            "div.careers-job",  # Common job class
            "div.job-card"  # Another common job class
        ]
        
        for selector in selectors:
            try:
                WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
            except TimeoutException:
                continue
                
    except TimeoutException:
        print("Warning: Page load timeout, but continuing anyway...")

def scroll_page(driver):
    # Get initial page height
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    while True:
        # Scroll down in smaller increments
        for y in range(0, last_height, 300):
            driver.execute_script(f"window.scrollTo(0, {y})")
            time.sleep(0.5)
        
        # Wait for new content to load
        time.sleep(2)
        
        # Calculate new scroll height
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        # Break if no more content
        if new_height == last_height:
            break
            
        last_height = new_height
    
    # Scroll back to top
    driver.execute_script("window.scrollTo(0, 0)")
    time.sleep(1)

def contains_job_signals(tag: Tag):
    # Skip navigation-related elements
    if tag.name in ['nav', 'header', 'footer']:
        return False
        
    # Skip elements with navigation-related classes
    if tag.get('class') and any(cls in str(tag.get('class')).lower() for cls in ['nav', 'menu', 'footer', 'header']):
        return False
        
    # Skip menu items and navigation elements
    if tag.name == 'li' and tag.get('class') and any('menu-item' in cls for cls in tag.get('class')):
        return False

    # Skip search interfaces and filters
    if tag.get('class') and any(cls in str(tag.get('class')).lower() for cls in ['search', 'filter', 'panel-search', 'search-bar', 'search-container']):
        return False
    
    # Skip form elements and input containers
    if tag.name in ['form', 'input', 'select', 'button']:
        return False
    
    # Skip elements with form-related classes
    if tag.get('class') and any(cls in str(tag.get('class')).lower() for cls in ['form', 'input', 'button', 'control']):
        return False
    
    # Skip sidebar and navigation containers
    if tag.get('class') and any(cls in str(tag.get('class')).lower() for cls in ['sidebar', 'side', 'left-sidebar', 'right-sidebar']):
        return False
    
    # Skip script and style elements
    if tag.name in ['script', 'style']:
        return False
    
    # Skip elements that are clearly not job listings
    if tag.get('id') and any(id_part in str(tag.get('id')).lower() for id_part in ['search', 'filter', 'panel', 'sidebar', 'menu', 'nav']):
        return False

    # Enhanced table structure detection
    if tag.name in ['table', 'tr', 'td', 'th']:
        text = tag.get_text(separator=" ", strip=True).lower()
        
        # Skip if this looks like a search/filter table
        if any(keyword in text for keyword in ['search', 'filter', 'keyword', 'location', 'category', 'select', 'option']):
            return False
        
        # Check for job-related text patterns
        job_keywords = [
            "assistant", "coordinator", "paralegal", "attorney", "counsel", 
            "recruiting", "job", "position", "career", "opening", "opportunity",
            "legal", "law", "firm", "practice", "department", "office",
            "apply", "application", "resume", "experience", "qualification",
            "responsibility", "duty", "requirement", "skill", "education"
        ]
        has_job_keywords = any(k in text for k in job_keywords)
        
        # Check for location pattern (City, State)
        location_patterns = [
            r"\b[a-zA-Z\s]+,\s+[A-Z]{2}\b",  # City, State
            r"\b[A-Z]{2}\b",                  # Just State
            r"\b(remote|hybrid|onsite)\b"     # Work location type
        ]
        has_location = any(re.search(pattern, text) for pattern in location_patterns)
        
        # Check for date patterns
        date_patterns = [
            r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}, \d{4}",
            r"\d{1,2}/\d{1,2}/\d{4}",
            r"\d{4}-\d{2}-\d{2}",
            r"(posted|updated|closing|deadline).*?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}, \d{4}"
        ]
        has_date = any(re.search(pattern, text) for pattern in date_patterns)
        
        # Check for job-related links
        link_patterns = [
            r'(job|position|career|opening|opportunity|apply|application)',
            r'(view|details|more|read)',
            r'(click|here|link)'
        ]
        has_job_links = any(
            bool(tag.find('a', href=True, string=re.compile(pattern, re.I)))
            for pattern in link_patterns
        )
        
        # Check for job-related headers
        header_patterns = [
            r'(job|position|career|opening|opportunity)',
            r'(title|role|department|location|date)',
            r'(description|requirement|qualification)'
        ]
        has_job_headers = any(
            bool(tag.find(['h1', 'h2', 'h3', 'h4', 'th'], string=re.compile(pattern, re.I)))
            for pattern in header_patterns
        )
        
        # Check for specific table structures
        is_job_table = False
        if tag.name == 'table':
            # Check for job-related table attributes
            table_attrs = str(tag.attrs).lower()
            table_attr_patterns = ['job', 'career', 'position', 'listing', 'posting', 'opening']
            is_job_table = any(attr in table_attrs for attr in table_attr_patterns)
            
            # Check for job-related table headers
            header_cells = tag.find_all(['th', 'td'], string=re.compile(r'(job|position|career|opening|opportunity|location|department|date|title|role)', re.I))
            is_job_table = is_job_table or len(header_cells) > 0
            
            # Check for nested job-related content
            nested_content = tag.find_all(['div', 'span', 'p'], string=re.compile(r'(job|position|career|opening|opportunity)', re.I))
            is_job_table = is_job_table or len(nested_content) > 0
        
        # For table rows, check if they contain job information
        if tag.name == 'tr':
            cells = tag.find_all(['td', 'th'])
            if cells:
                # Check if any cell contains job-related content
                has_job_cells = any(
                    bool(cell.find(['a', 'strong', 'b', 'div', 'span'], string=re.compile(r'(job|position|career|opening|opportunity)', re.I)))
                    or bool(cell.find('a', href=True))
                    or any(k in cell.get_text().lower() for k in job_keywords)
                    for cell in cells
                )
                if has_job_cells:
                    return True
        
        # For table cells, check for job-related content
        if tag.name in ['td', 'th']:
            # Check for job-related content in the cell
            cell_content = tag.get_text().lower()
            has_job_content = (
                any(k in cell_content for k in job_keywords) or
                bool(tag.find(['a', 'strong', 'b', 'div', 'span'], string=re.compile(r'(job|position|career|opening|opportunity)', re.I))) or
                bool(tag.find('a', href=True))
            )
            if has_job_content:
                return True
        
        # Return true if we have sufficient job signals
        return (has_job_keywords and (has_location or has_date or has_job_links or has_job_headers)) or is_job_table

    # Check for data-test-class="job-card" structure
    if tag.get('data-test-class') == 'job-card':
        return True
        
    # Check for WordPress entry-content structure
    if tag.name == 'div' and 'entry-content' in tag.get('class', []):
        # Look for job-related content within entry-content
        job_elements = tag.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'div'], string=re.compile(r'(job|position|career|opening|opportunity)', re.I))
        return len(job_elements) > 0

    # Check for iCIMS job board structure
    if tag.name == 'div' and 'row' in tag.get('class', []):
        has_title = bool(tag.find('div', class_='title'))
        has_description = bool(tag.find('div', class_='description'))
        has_additional_fields = bool(tag.find('div', class_='additionalFields'))
        return has_title and (has_description or has_additional_fields)
        
    # Check for simple list-based job structure
    if tag.name == 'li' and tag.find('div', class_='title') and tag.find('a'):
        return True

    # Check for the new structure with leftCon and careers-tab-content
    if tag.name == 'li' and tag.find('p', class_='MsoNormal', string=re.compile(r'(Attorney|Associate|Counsel|Position)', re.I)):
        return True
        
    # Check for generic job structures
    if tag.name in ['div', 'article'] and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job', 'career', 'position', 'listing', 'row']):
        return True
        
    # Check for iCIMS specific structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['iCIMS_JobListing', 'iCIMS_JobsTable', 'iCIMS_JobSearchResults']):
        return True

    # Check for job-tile and job-list-item structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-tile', 'job-list-item', 'search-results']):
        return True

    # Check for job posting structures with specific classes
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['posting', 'job-posting', 'career-posting']):
        return True

    # Check for job card structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-card', 'career-card', 'position-card']):
        return True

    # Check for job list structures
    if tag.name in ['ul', 'div'] and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-list', 'career-list', 'position-list', 'results-list']):
        return True

    # Check for job item structures
    if tag.name in ['li', 'div'] and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-item', 'career-item', 'position-item']):
        return True

    # Check for job header structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-header', 'career-header', 'position-header']):
        return True

    # Check for job content structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-content', 'career-content', 'position-content']):
        return True

    # Check for job details structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-details', 'career-details', 'position-details']):
        return True

    # Check for job info structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-info', 'career-info', 'position-info']):
        return True

    # Check for job actions structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-actions', 'career-actions', 'position-actions']):
        return True

    # Check for job tags structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-tags', 'career-tags', 'position-tags']):
        return True

    # Check for job search results structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['search-results', 'job-search-results', 'career-search-results']):
        return True

    # Check for job grid structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-grid', 'career-grid', 'position-grid']):
        return True

    # Check for job table structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-table', 'career-table', 'position-table']):
        return True

    # Check for job row structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-row', 'career-row', 'position-row']):
        return True

    # Check for job column structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-column', 'career-column', 'position-column']):
        return True

    # Check for job cell structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-cell', 'career-cell', 'position-cell']):
        return True

    # Check for job wrapper structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-wrapper', 'career-wrapper', 'position-wrapper']):
        return True

    # Check for job container structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-container', 'career-container', 'position-container']):
        return True

    # Check for job section structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-section', 'career-section', 'position-section']):
        return True

    # Check for job block structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-block', 'career-block', 'position-block']):
        return True

    # Check for job panel structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-panel', 'career-panel', 'position-panel']):
        return True

    # Check for job box structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-box', 'career-box', 'position-box']):
        return True

    # Check for job tile structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-tile', 'career-tile', 'position-tile']):
        return True

    # Check for job board structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-board', 'career-board', 'position-board']):
        return True

    # Check for job feed structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-feed', 'career-feed', 'position-feed']):
        return True

    # Check for job stream structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-stream', 'career-stream', 'position-stream']):
        return True

    # Check for job gallery structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-gallery', 'career-gallery', 'position-gallery']):
        return True

    # Check for job carousel structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-carousel', 'career-carousel', 'position-carousel']):
        return True

    # Check for job slider structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-slider', 'career-slider', 'position-slider']):
        return True

    # Check for job accordion structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-accordion', 'career-accordion', 'position-accordion']):
        return True

    # Check for job tab structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-tab', 'career-tab', 'position-tab']):
        return True

    # Check for job modal structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-modal', 'career-modal', 'position-modal']):
        return True

    # Check for job popup structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-popup', 'career-popup', 'position-popup']):
        return True

    # Check for job overlay structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-overlay', 'career-overlay', 'position-overlay']):
        return True

    # Check for job drawer structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-drawer', 'career-drawer', 'position-drawer']):
        return True

    # Check for job sidebar structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-sidebar', 'career-sidebar', 'position-sidebar']):
        return True

    # Check for job main structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-main', 'career-main', 'position-main']):
        return True

    # Check for job content area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-content-area', 'career-content-area', 'position-content-area']):
        return True

    # Check for job listing area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-listing-area', 'career-listing-area', 'position-listing-area']):
        return True

    # Check for job results area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-results-area', 'career-results-area', 'position-results-area']):
        return True

    # Check for job search area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-search-area', 'career-search-area', 'position-search-area']):
        return True

    # Check for job filter area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-filter-area', 'career-filter-area', 'position-filter-area']):
        return True

    # Check for job sort area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-sort-area', 'career-sort-area', 'position-sort-area']):
        return True

    # Check for job pagination area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-pagination-area', 'career-pagination-area', 'position-pagination-area']):
        return True

    # Check for job navigation area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-navigation-area', 'career-navigation-area', 'position-navigation-area']):
        return True

    # Check for job breadcrumb area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-breadcrumb-area', 'career-breadcrumb-area', 'position-breadcrumb-area']):
        return True

    # Check for job header area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-header-area', 'career-header-area', 'position-header-area']):
        return True

    # Check for job footer area structures
    if tag.name == 'div' and any(cls in str(tag.get('class', [])).lower() 
        for cls in ['job-footer-area', 'career-footer-area', 'position-footer-area']):
        return True

    # Original complex job signal checks
    text = tag.get_text(separator=" ", strip=True).lower()
    
    # Skip if this looks like search/filter content
    if any(keyword in text for keyword in ['search', 'filter', 'keyword', 'location', 'category', 'select', 'option', 'clear']):
        return False
    
    has_title = bool(tag.find(["h2", "h3", "h4", "a"], string=True))
    has_location = re.search(r"\b[a-zA-Z\s]+,\s+[A-Z]{2}\b", text)
    has_date = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}, \d{4}", text)
    has_keywords = any(k in text for k in ["assistant", "coordinator", "paralegal", "attorney", "counsel", "recruiting", "job", "position", "career"])
    return has_title and (has_location or has_date or has_keywords)

def analyze_page_structure(soup):
    """
    Analyze the page structure to find the most common repeating container pattern.
    Returns a list of potential job container selectors ordered by frequency.
    """
    # Dictionary to store container patterns and their frequencies
    container_patterns = defaultdict(int)
    
    # Common job container class patterns
    job_class_patterns = [
        r'job', r'career', r'position', r'opening', r'listing', r'posting',
        r'current-opening', r'job-item', r'career-item', r'position-item',
        r'job-card', r'career-card', r'position-card',
        r'job-row', r'career-row', r'position-row',
        r'job-list-item', r'career-list-item', r'position-list-item'
    ]
    
    # First pass: Look for elements with job-related classes
    for pattern in job_class_patterns:
        elements = soup.find_all(class_=re.compile(pattern, re.I))
        for element in elements:
            # Get the element's structure signature
            structure = get_structure_signature(element)
            if structure:
                container_patterns[structure] += 1
    
    # Second pass: Look for repeating table structures
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        if len(rows) > 1:  # Only consider tables with multiple rows
            # Check if rows have similar structure
            row_structures = [get_structure_signature(row) for row in rows]
            if len(set(row_structures)) == 1:  # All rows have same structure
                container_patterns[row_structures[0]] += len(rows)
    
    # Third pass: Look for repeating div structures
    divs = soup.find_all('div', class_=True)
    div_structures = defaultdict(list)
    for div in divs:
        structure = get_structure_signature(div)
        if structure:
            div_structures[structure].append(div)
    
    # Add div structures that appear multiple times
    for structure, elements in div_structures.items():
        if len(elements) > 1:
            container_patterns[structure] += len(elements)
    
    # Sort patterns by frequency
    sorted_patterns = sorted(container_patterns.items(), key=lambda x: x[1], reverse=True)
    
    # Return the most common patterns
    return [pattern for pattern, count in sorted_patterns if count > 1]

def has_no_job_listings(soup):
    """
    Check if the page indicates there are no job listings available.
    
    Args:
        soup: BeautifulSoup object
        
    Returns:
        bool: True if the page indicates no job listings
    """
    # Common "no positions" messages
    no_job_messages = [
        "no available positions",
        "no positions available",
        "no jobs available",
        "no openings available",
        "no current openings",
        "no positions found",
        "no jobs found",
        "no openings found",
        "there are no available positions",
        "there are no positions available",
        "there are no jobs available",
        "there are no openings available"
    ]
    
    # Check for these messages in the page text
    page_text = soup.get_text().lower()
    for message in no_job_messages:
        if message in page_text:
            return True
    
    # Check for specific elements that indicate no jobs
    no_job_selectors = [
        'div[id*="PositionNotFound"]',
        'div[id*="NoPositions"]',
        'div[id*="NoJobs"]',
        'div[class*="no-positions"]',
        'div[class*="no-jobs"]',
        'div[class*="empty"]',
        'div[class*="no-results"]'
    ]
    
    for selector in no_job_selectors:
        if soup.select(selector):
            return True
    
    return False

def find_best_job_container_structure(soup):
    """
    Find the best job container structure using multiple strategies.
    """
    # First check if the page indicates no job listings
    if has_no_job_listings(soup):
        print("Page indicates no job listings available")
        return []
    
    print("Searching for job containers...")
    
    # First, analyze the page structure to find common repeating containers
    common_containers = analyze_page_structure(soup)
    
    if common_containers:
        print(f"Found {len(common_containers)} common container patterns")
        # Get the most common container structure
        best_structure = common_containers[0]
        
        # Find all elements matching this structure
        job_containers = []
        for tag in soup.find_all(["div", "section", "article", "li", "table", "tr", "td"]):
            if get_structure_signature(tag) == best_structure:
                if contains_job_signals(tag):
                    job_containers.append(tag)
        
        if job_containers:
            print(f"Found {len(job_containers)} job containers using common structure pattern")
            return job_containers
    else:
        print("No common container patterns found")
    
    # If no common containers found, try specific structures
    
    # Check for custom components like the one in your example
    custom_components = soup.find_all('div', class_=lambda x: x and any(cls in str(x).lower() 
        for cls in ['current-openings-item', 'job-item', 'career-item', 'position-item']))
    if custom_components:
        print(f"Found {len(custom_components)} custom job components")
        return custom_components
    
    # Check for table-based structures
    job_tables = []
    for table in soup.find_all('table'):
        rows = table.find_all('tr')
        if len(rows) > 1:  # Only consider tables with multiple rows
            # Check if rows have job signals
            job_rows = [row for row in rows if contains_job_signals(row)]
            if job_rows:
                job_tables.extend(job_rows)
    
    if job_tables:
        print(f"Found {len(job_tables)} job table rows")
        return job_tables
    
    # Check for iframe content
    iframes = soup.find_all('iframe')
    for iframe in iframes:
        iframe_src = iframe.get('src', '')
        if any(x in iframe_src.lower() for x in ['career', 'job', 'position', 'recruiting']):
            # Note: We can't directly access iframe content here
            # The iframe handling is done in the main scraping function
            pass
    
    # If no specific structure found, use the original container detection
    container_scores = defaultdict(list)
    
    print("Performing detailed job container search...")
    elements_checked = 0
    elements_with_job_signals = 0
    
    for tag in soup.find_all(["div", "section", "article", "li", "table", "tr", "td"]):
        if not isinstance(tag, Tag) or not tag.get_text(strip=True):
            continue
        
        elements_checked += 1
        
        # Skip navigation menu items
        if tag.name == 'li' and tag.get('class') and any('menu-item' in cls for cls in tag.get('class')):
            continue
        
        # Skip search and filter elements
        if is_search_or_filter_element(tag):
            continue
        
        if contains_job_signals(tag):
            elements_with_job_signals += 1
            structure = get_structure_signature(tag)
            container_scores[structure].append(tag)
    
    print(f"Checked {elements_checked} elements, found {elements_with_job_signals} with job signals")
    
    if not container_scores:
        print("No job containers found")
        return []
    
    # Pick structure with most matches
    best_structure = max(container_scores.items(), key=lambda x: len(x[1]))
    print(f"Selected job container structure with {len(best_structure[1])} matches")
    return best_structure[1]

def is_search_or_filter_element(tag):
    """
    Check if an element is part of a search interface or filter system.
    
    Args:
        tag: BeautifulSoup Tag object
        
    Returns:
        bool: True if the element is part of search/filter interface
    """
    # Check for search-related classes
    if tag.get('class'):
        class_str = str(tag.get('class')).lower()
        search_keywords = ['search', 'filter', 'panel-search', 'search-bar', 'search-container', 'form-group', 'control-label']
        if any(keyword in class_str for keyword in search_keywords):
            return True
    
    # Check for search-related IDs
    if tag.get('id'):
        id_str = str(tag.get('id')).lower()
        search_id_keywords = ['search', 'filter', 'panel', 'keyword', 'location', 'category']
        if any(keyword in id_str for keyword in search_id_keywords):
            return True
    
    # Check for form elements
    if tag.name in ['form', 'input', 'select', 'button', 'label']:
        return True
    
    # Check for search-related text content
    text = tag.get_text().lower()
    search_text_keywords = ['search', 'filter', 'keyword', 'location', 'category', 'select', 'option', 'clear']
    if any(keyword in text for keyword in search_text_keywords):
        return True
    
    # Check for search-related attributes
    if tag.get('placeholder'):
        placeholder = tag.get('placeholder').lower()
        if any(keyword in placeholder for keyword in ['search', 'keyword', 'filter']):
            return True
    
    # Check for JavaScript postback patterns (common in ASP.NET search interfaces)
    if tag.find('a', href=re.compile(r'javascript:__doPostBack')):
        return True
    
    return False

def get_structure_signature(tag):
    def describe(t):
        if not isinstance(t, Tag): return ""
        cls = ",".join(sorted(t.get("class", []))) if t.has_attr("class") else ""
        return f"{t.name}({cls})"

    lines = [describe(tag)]
    for child in tag.find_all(recursive=False):
        lines.append("  " + describe(child))
    return "\n".join(lines)

def extract_job_details(tag):
    details = {}
    
    # Extract title and link
    title_div = tag.find('div', class_='title')
    if title_div and title_div.find('a'):
        link = title_div.find('a')
        details['title'] = link.get_text(strip=True)
        details['link'] = link.get('href')
    
    # Extract description
    desc_div = tag.find('div', class_='description')
    if desc_div:
        details['description'] = desc_div.get_text(strip=True)
    
    # Extract additional fields
    fields_div = tag.find('div', class_='additionalFields')
    if fields_div:
        details['additional_fields'] = {}
        for tag in fields_div.find_all('div', class_='iCIMS_JobHeaderTag'):
            field_name = tag.find('dt')
            field_value = tag.find('dd')
            if field_name and field_value:
                name = field_name.get_text(strip=True)
                value = field_value.get_text(strip=True)
                details['additional_fields'][name] = value
    
    return details

def save_html_results(domain, containers, filename="results/job_extracting_results.txt", base_url=None):
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"\n\n===== {domain.upper()} JOB LISTINGS ({len(containers)}) =====\n")
        for i, tag in enumerate(containers, 1):
            f.write(f"\nJob {i}:\n")
            if tag.name == 'div' and 'row' in tag.get('class', []):
                # Handle iCIMS job board structure
                job_details = extract_job_details(tag)
                f.write(f"Title: {job_details.get('title', 'N/A')}\n")
                f.write(f"Link: {job_details.get('link', 'N/A')}\n")
                f.write(f"Description: {job_details.get('description', 'N/A')}\n")
                if 'additional_fields' in job_details:
                    f.write("Additional Fields:\n")
                    for field, value in job_details['additional_fields'].items():
                        f.write(f"  {field}: {value}\n")
                
                # Extract and save links from this job container
                job_links = extract_job_links(tag, base_url)
                if job_links:
                    f.write(f"\nLinks found in Job {i}:\n")
                    for j, link in enumerate(job_links, 1):
                        f.write(f"  Link {j}:\n")
                        f.write(f"    Type: {link['type']}\n")
                        f.write(f"    Text: {link['text']}\n")
                        f.write(f"    URL: {link['href']}\n")
                    f.write(f"\nTotal links in Job {i}: {len(job_links)}\n")
                    f.write(f"Link types: {', '.join(set(link['type'] for link in job_links))}\n")
                else:
                    f.write(f"\nNo links found in Job {i}\n")
                
                f.write("--- END OF JOB ---\n")
            elif tag.name == 'li' and tag.find('div', class_='title'):
                # Handle simple list structure
                title_div = tag.find('div', class_='title')
                if title_div and title_div.find('a'):
                    job_link = title_div.find('a')
                    f.write(f"Title: {job_link.get_text(strip=True)}\n")
                    f.write(f"Link: {job_link.get('href')}\n")
                    
                    # Extract and save links from this job container
                    job_links = extract_job_links(tag, base_url)
                    if job_links:
                        f.write(f"\nLinks found in Job {i}:\n")
                        for j, link in enumerate(job_links, 1):
                            f.write(f"  Link {j}:\n")
                            f.write(f"    Type: {link['type']}\n")
                            f.write(f"    Text: {link['text']}\n")
                            f.write(f"    URL: {link['href']}\n")
                        f.write(f"\nTotal links in Job {i}: {len(job_links)}\n")
                        f.write(f"Link types: {', '.join(set(link['type'] for link in job_links))}\n")
                    else:
                        f.write(f"\nNo links found in Job {i}\n")
                    
                    f.write("--- END OF JOB ---\n")
            else:
                f.write(str(tag))
                
                # Extract and save links from this job container
                job_links = extract_job_links(tag, base_url)
                if job_links:
                    f.write(f"\nLinks found in Job {i}:\n")
                    for j, link in enumerate(job_links, 1):
                        f.write(f"  Link {j}:\n")
                        f.write(f"    Type: {link['type']}\n")
                        f.write(f"    Text: {link['text']}\n")
                        f.write(f"    URL: {link['href']}\n")
                    f.write(f"\nTotal links in Job {i}: {len(job_links)}\n")
                    f.write(f"Link types: {', '.join(set(link['type'] for link in job_links))}\n")
                else:
                    f.write(f"\nNo links found in Job {i}\n")
                
                f.write("\n--- END OF JOB ---\n")

def process_multiple_firms(excel_path, output_dir="results"):
    """
    Process multiple firms from an Excel file and save results for each firm in real-time.
    
    Args:
        excel_path (str): Path to the Excel file containing firm URLs
        output_dir (str): Directory to save the results
    """
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Create a timestamp for the batch
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_dir = os.path.join(output_dir, f"batch_{timestamp}")
    os.makedirs(batch_dir)
    
    # Create a summary file
    summary_path = os.path.join(batch_dir, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as summary_file:
        summary_file.write(f"Job Scraping Summary - {timestamp}\n")
        summary_file.write("=" * 50 + "\n\n")
    
    # Read the Excel file
    try:
        df = pd.read_excel(excel_path,sheet_name='Next 100 Firms')
        if 'Result URL' not in df.columns:
            print("Error: Excel file must contain a 'Job Listing Page' column")
            return
    except Exception as e:
        print(f"Error reading Excel file: {str(e)}")
        return
    
    # Process each firm
    total_firms = len(df)
    successful_scrapes = 0
    failed_scrapes = 0
    
    for index, row in df.iterrows():
        firm_name = row.get('Firm Name', f"Firm_{index+1}")
        url = row['Result URL']
        
        if pd.isna(url) or not isinstance(url, str):
            print(f"Skipping {firm_name}: Invalid URL")
            continue
            
        print(f"\nProcessing {firm_name} ({index+1}/{total_firms})")
        print(f"URL: {url}")
        
        # Create firm-specific output file
        firm_output_path = os.path.join(batch_dir, f"{firm_name.replace(' ', '_')}.txt")
        
        try:
            # Run the scraper and capture the output
            driver = setup_driver()
            domain = urlparse(url).netloc
            
            with open(firm_output_path, "w", encoding="utf-8") as f:
                f.write(f"Firm: {firm_name}\n")
                f.write(f"URL: {url}\n")
                f.write(f"Scraped on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                
                try:
                    driver.get(url)
                    wait_for_page_load(driver)
                    
                    # Initialize job_blocks variable
                    job_blocks = []
                    iframe_job_blocks = []
                    
                    # Enhanced iframe handling
                    iframe_selectors = [
                        "iframe#icims_content_iframe",
                        "iframe#noscript_icims_content_iframe",
                        "iframe[src*='icims.com']",
                        "iframe[src*='careers']",
                        "iframe[src*='job']",
                        "iframe[src*='position']",
                        "iframe[src*='recruiting']",
                        "iframe[src*='hire']",
                        "iframe[src*='apply']"
                    ]
                    
                    iframe_found = False
                    for selector in iframe_selectors:
                        try:
                            iframe = WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                            )
                            f.write(f"Found iframe with selector: {selector}\n")
                            driver.switch_to.frame(iframe)
                            iframe_found = True
                            
                            # Wait for iframe content to load
                            time.sleep(3)
                            scroll_page(driver)
                            time.sleep(3)
                            
                            # Try to find job containers in iframe
                            iframe_soup = BeautifulSoup(driver.page_source, "html.parser")
                            iframe_job_blocks = find_best_job_container_structure(iframe_soup)
                            
                            if iframe_job_blocks:
                                f.write(f"\nFound {len(iframe_job_blocks)} job listings in iframe:\n\n")
                                for i, block in enumerate(iframe_job_blocks, 1):
                                    # Use the new postback handling function
                                    success = process_job_container_with_postback_handling(block, driver, url, f, i)
                                    if success:
                                        print(f"iFrame Job {i} - Successfully extracted details via postback")
                                    else:
                                        print(f"iFrame Job {i} - Standard processing completed")
                                successful_scrapes += 1
                                break
                            else:
                                # Try LLM fallback for iframe content
                                f.write("\nNo job listings found in iframe.\n")
                                llm_job_blocks = try_llm_fallback(url, f)
                                if llm_job_blocks:
                                    f.write(f"\nLLM fallback found {len(llm_job_blocks)} job listings:\n\n")
                                    for i, block in enumerate(llm_job_blocks, 1):
                                        # Use the new postback handling function for LLM blocks
                                        success = process_job_container_with_postback_handling(block, driver, url, f, i)
                                        if success:
                                            print(f"LLM Job {i} - Successfully extracted details via postback")
                                        else:
                                            print(f"LLM Job {i} - Standard processing completed")
                                    successful_scrapes += 1
                                    iframe_job_blocks = llm_job_blocks  # Update iframe_job_blocks for summary
                                    break
                            
                            driver.switch_to.default_content()
                        except TimeoutException:
                            continue
                    
                    if not iframe_found or not iframe_job_blocks:
                        # If no iframe or no jobs in iframe, try main content
                        if iframe_found:
                            driver.switch_to.default_content()
                        
                        time.sleep(3)
                        scroll_page(driver)
                        time.sleep(3)
                        
                        soup = BeautifulSoup(driver.page_source, "html.parser")
                        job_blocks = find_best_job_container_structure(soup)
                        
                        if job_blocks:
                            f.write(f"\nFound {len(job_blocks)} job listings in main content:\n\n")
                            for i, block in enumerate(job_blocks, 1):
                                # Use the new postback handling function
                                success = process_job_container_with_postback_handling(block, driver, url, f, i)
                                if success:
                                    print(f"Job {i} - Successfully extracted details via postback")
                                else:
                                    print(f"Job {i} - Standard processing completed")
                            successful_scrapes += 1
                        else:
                            f.write("\nNo job listings found.\n")
                            
                            # Try LLM fallback if no job containers found
                            llm_job_blocks = try_llm_fallback(url, f)
                            if llm_job_blocks:
                                f.write(f"\nLLM fallback found {len(llm_job_blocks)} job listings:\n\n")
                                for i, block in enumerate(llm_job_blocks, 1):
                                    # Use the new postback handling function for LLM blocks
                                    success = process_job_container_with_postback_handling(block, driver, url, f, i)
                                    if success:
                                        print(f"LLM Job {i} - Successfully extracted details via postback")
                                    else:
                                        print(f"LLM Job {i} - Standard processing completed")
                                successful_scrapes += 1
                                job_blocks = llm_job_blocks  # Update job_blocks for summary
                            else:
                                failed_scrapes += 1
                                
                                # Save debug HTML
                                debug_path = os.path.join(batch_dir, f"{firm_name.replace(' ', '_')}_debug.html")
                                with open(debug_path, "w", encoding="utf-8") as debug_file:
                                    debug_file.write(driver.page_source)
                                f.write(f"\nDebug HTML saved to: {debug_path}\n")
                
                except Exception as e:
                    f.write(f"\nError during scraping: {str(e)}\n")
                    failed_scrapes += 1
                finally:
                    driver.quit()
                    
            # Update summary file after each firm is processed
            with open(summary_path, "a", encoding="utf-8") as summary_file:
                summary_file.write(f"\nProcessed {firm_name}:\n")
                summary_file.write(f"URL: {url}\n")
                # Use iframe_job_blocks if available, otherwise use job_blocks
                final_job_blocks = iframe_job_blocks if iframe_job_blocks else job_blocks
                summary_file.write(f"Status: {'Success' if final_job_blocks else 'Failed'}\n")
                if final_job_blocks:
                    summary_file.write(f"Jobs found: {len(final_job_blocks)}\n")
                summary_file.write("-" * 30 + "\n")
                    
        except Exception as e:
            print(f"Error processing {firm_name}: {str(e)}")
            failed_scrapes += 1
            # Update summary file even if there's an error
            with open(summary_path, "a", encoding="utf-8") as summary_file:
                summary_file.write(f"\nProcessed {firm_name}:\n")
                summary_file.write(f"URL: {url}\n")
                summary_file.write(f"Status: Failed - {str(e)}\n")
                summary_file.write("-" * 30 + "\n")
            continue
    
    # Write final summary statistics
    with open(summary_path, "a", encoding="utf-8") as summary_file:
        summary_file.write(f"\nFinal Summary:\n")
        summary_file.write(f"Total firms processed: {total_firms}\n")
        summary_file.write(f"Successful scrapes: {successful_scrapes}\n")
        summary_file.write(f"Failed scrapes: {failed_scrapes}\n")
        summary_file.write(f"\nResults saved in: {batch_dir}\n")
    
    print(f"\nProcessing complete. Results saved in: {batch_dir}")
    print(f"Successful scrapes: {successful_scrapes}")
    print(f"Failed scrapes: {failed_scrapes}")


def run_scraper(url):
    """
    Run the scraper for a single firm URL.
    
    Args:
        url (str): The URL of the job listing page
    """
    # Create output directory if it doesn't exist
    output_dir = "results"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Create a timestamp for the run
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    domain = urlparse(url).netloc
    output_path = os.path.join(output_dir, f"{domain}_{timestamp}.txt")
    
    print(f"\nProcessing URL: {url}")
    
    try:
        driver = setup_driver()
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"URL: {url}\n")
            f.write(f"Scraped on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            try:
                driver.get(url)
                wait_for_page_load(driver)
                
                # Initialize job_blocks variable
                job_blocks = []
                iframe_job_blocks = []
                
                # Enhanced iframe handling
                iframe_selectors = [
                    "iframe#icims_content_iframe",
                    "iframe#noscript_icims_content_iframe",
                    "iframe[src*='icims.com']",
                    "iframe[src*='careers']",
                    "iframe[src*='job']",
                    "iframe[src*='position']",
                    "iframe[src*='recruiting']",
                    "iframe[src*='hire']",
                    "iframe[src*='apply']"
                ]
                
                iframe_found = False
                for selector in iframe_selectors:
                    try:
                        iframe = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        f.write(f"Found iframe with selector: {selector}\n")
                        driver.switch_to.frame(iframe)
                        iframe_found = True
                        break
                    except TimeoutException:
                        continue
                
                if not iframe_found:
                    f.write("No iframe found, scraping main page content\n")
                    print("No iframe found, scraping main page content")
                else:
                    f.write("Successfully switched to iframe context\n")
                    print("Successfully switched to iframe context")
                
                time.sleep(3)
                scroll_page(driver)
                time.sleep(3)
                
                soup = BeautifulSoup(driver.page_source, "html.parser")
                job_blocks = find_best_job_container_structure(soup)
                
                if job_blocks:
                    f.write(f"\nFound {len(job_blocks)} job listings:\n\n")
                    print(f"\nFound {len(job_blocks)} job listings:")
                    for i, block in enumerate(job_blocks, 1):
                        # Use the new postback handling function
                        success = process_job_container_with_postback_handling(block, driver, url, f, i)
                        if success:
                            print(f"Job {i} - Successfully extracted details via postback")
                        else:
                            print(f"Job {i} - Standard processing completed")
                else:
                    f.write("\nNo job listings found.\n")
                    print("\nNo job listings found")
                    
                    # Try LLM fallback if no job containers found
                    llm_job_blocks = try_llm_fallback(url, f)
                    if llm_job_blocks:
                        f.write(f"\nLLM fallback found {len(llm_job_blocks)} job listings:\n\n")
                        print(f"\nLLM fallback found {len(llm_job_blocks)} job listings:")
                        for i, block in enumerate(llm_job_blocks, 1):
                            # Use the new postback handling function for LLM blocks too
                            success = process_job_container_with_postback_handling(block, driver, url, f, i)
                            if success:
                                print(f"LLM Job {i} - Successfully extracted details via postback")
                            else:
                                print(f"LLM Job {i} - Standard processing completed")
                    else:
                        # Save debug HTML
                        debug_path = os.path.join(output_dir, f"{domain}_{timestamp}_debug.html")
                        with open(debug_path, "w", encoding="utf-8") as debug_file:
                            debug_file.write(driver.page_source)
                        f.write(f"\nDebug HTML saved to: {debug_path}\n")
                        print(f"Debug HTML saved to: {debug_path}")
                
                if iframe_found:
                    driver.switch_to.default_content()
                    
            except Exception as e:
                f.write(f"\nError during scraping: {str(e)}\n")
                print(f"\nError during scraping: {str(e)}")
            finally:
                driver.quit()
                
        print(f"\nResults saved to: {output_path}")
        
    except Exception as e:
        print(f"Error processing URL: {str(e)}")

def identify_best_job_link(links, job_container_html=None, base_url=None):
    """
    Identify the best job-related link from a list of links.
    
    Args:
        links (list): List of link dictionaries with 'href', 'text', and 'type' keys
        job_container_html (str): Optional HTML content of the job container for LLM analysis
        base_url (str): Optional base URL for context
        
    Returns:
        dict: The best job-related link, or None if no suitable link found
    """
    if not links:
        return None
    
    # If there's only one link, return it
    if len(links) == 1:
        print(f"Single link found: {links[0].get('text', 'N/A')} ({links[0].get('type', 'unknown')})")
        return links[0]
    
    print(f"Multiple links found ({len(links)}). Analyzing for best job-related link...")
    
    # If there are multiple links, try to identify the job detail link
    job_detail_links = []
    apply_links = []
    
    for link in links:
        link_type = link.get('type', 'unknown')
        href = link.get('href', '').lower()
        text = link.get('text', '').lower()
        
        # Prioritize job detail links
        if link_type == 'job_details':
            job_detail_links.append(link)
        elif link_type == 'apply':
            apply_links.append(link)
        # Check for additional job detail indicators
        elif any(keyword in href for keyword in ['job', 'position', 'career', 'opening', 'detail', 'view', 'description']):
            job_detail_links.append(link)
        elif any(keyword in text for keyword in ['view', 'details', 'more', 'read', 'learn more', 'full description', 'job details']):
            job_detail_links.append(link)
    
    # If we found job detail links, return the first one
    if job_detail_links:
        best_link = job_detail_links[0]
        print(f"Found job detail link: {best_link.get('text', 'N/A')} ({best_link.get('type', 'unknown')})")
        return best_link
    
    # If we found apply links but no job detail links, return the first apply link
    if apply_links:
        best_link = apply_links[0]
        print(f"Found apply link: {best_link.get('text', 'N/A')} ({best_link.get('type', 'unknown')})")
        return best_link
    
    # If we can't determine the best link, use OpenAI API for analysis
    if job_container_html:
        print("Using LLM analysis to determine best job-related link...")
        return analyze_links_with_llm(links, job_container_html, base_url)
    
    # Fallback: return the first link that's not external or social
    for link in links:
        link_type = link.get('type', 'unknown')
        if link_type not in ['external', 'social', 'email', 'phone']:
            print(f"Using fallback link: {link.get('text', 'N/A')} ({link.get('type', 'unknown')})")
            return link
    
    # Last resort: return the first link
    best_link = links[0] if links else None
    if best_link:
        print(f"Using last resort link: {best_link.get('text', 'N/A')} ({best_link.get('type', 'unknown')})")
    return best_link

def analyze_links_with_llm(links, job_container_html, base_url=None):
    """
    Use OpenAI API to analyze links and determine the best job-related link.
    
    Args:
        links (list): List of link dictionaries
        job_container_html (str): HTML content of the job container
        base_url (str): Optional base URL for context
        
    Returns:
        dict: The best job-related link as determined by LLM, or None
    """
    # Check if openai is available
    if openai is None:
        print("OpenAI not available for link analysis. Using fallback logic.")
        # Fallback: return the first non-external link
        for link in links:
            if link.get('type') != 'external':
                return link
        return links[0] if links else None
    
    try:
        # Prepare the links information for the LLM
        links_info = []
        for i, link in enumerate(links):
            links_info.append(f"Link {i+1}: Text='{link.get('text', '')}', URL='{link.get('href', '')}', Type='{link.get('type', 'unknown')}'")
        
        links_text = "\n".join(links_info)
        
        # Create the prompt for the LLM
        prompt = f"""
        I have a job listing container with multiple links. I need to identify which link leads to the job details page (the page with full job description, requirements, etc.).

        Job Container HTML (truncated):
        {job_container_html[:2000]}...

        Available Links:
        {links_text}

        Base URL: {base_url or 'Not provided'}

        Please analyze these links and determine which one is most likely to lead to the job details page. Consider:
        1. Link text that suggests job details (view, details, more, read, etc.)
        2. URL patterns that suggest job pages (job, position, career, detail, etc.)
        3. Avoid links that are clearly for applying, contact, or external resources

        Respond with only the link number (1, 2, 3, etc.) that best represents the job details link. If none are suitable, respond with "none".
        """
        
        # Call OpenAI API
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that analyzes job listing links to identify which one leads to job details."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=50,
            temperature=0.1
        )
        
        # Parse the response
        result = response.choices[0].message.content.strip().lower()
        
        print(f"LLM analysis result: {result}")
        
        # Extract the link number
        if result.isdigit():
            link_index = int(result) - 1
            if 0 <= link_index < len(links):
                selected_link = links[link_index]
                print(f"LLM selected link {link_index + 1}: {selected_link.get('text', 'N/A')} ({selected_link.get('type', 'unknown')})")
                return selected_link
        elif result == "none":
            print("LLM determined no suitable job detail link found")
            return None
        
        # If parsing failed, return the first non-external link
        print("LLM response parsing failed, using fallback logic")
        for link in links:
            if link.get('type') != 'external':
                print(f"Using fallback link: {link.get('text', 'N/A')} ({link.get('type', 'unknown')})")
                return link
        
        return links[0] if links else None
        
    except Exception as e:
        print(f"Error in LLM link analysis: {str(e)}")
        # Fallback: return the first non-external link
        for link in links:
            if link.get('type') != 'external':
                return link
        return links[0] if links else None

def extract_job_links(job_container, base_url=None):
    """
    Extract all links from a job container HTML element and identify the best job-related link.
    
    Args:
        job_container: BeautifulSoup Tag object representing a job container
        base_url: Optional base URL to resolve relative links
        
    Returns:
        list: List of dictionaries containing link information, with the best job link prioritized
    """
    links = []
    
    # Find all anchor tags within the job container
    anchor_tags = job_container.find_all('a', href=True)
    
    for anchor in anchor_tags:
        href = anchor.get('href', '').strip()
        text = anchor.get_text(strip=True)
        
        # Skip empty links
        if not href or href == '#':
            continue
        
        # Handle ASP.NET postback links
        if href.startswith('javascript:__doPostBack'):
            link_type = "aspnet_postback"
            # Extract the control ID from the postback
            match = re.search(r"__doPostBack\('([^']+)'", href)
            if match:
                control_id = match.group(1)
                # Clean up the control ID for better readability
                clean_id = control_id.replace('$', '_').replace('ctl00_', '')
                text = f"Postback: {clean_id}"
            else:
                text = "ASP.NET Postback"
        else:
            # Resolve relative URLs if base_url is provided
            if base_url and not href.startswith(('http://', 'https://', 'mailto:', 'tel:')):
                from urllib.parse import urljoin
                href = urljoin(base_url, href)
                
            # Determine link type based on href and text
            link_type = "unknown"
            href_lower = href.lower()
            text_lower = text.lower()
            
            # Check for apply links
            if any(keyword in href_lower for keyword in ['apply', 'application', 'submit', 'apply-now']):
                link_type = "apply"
            elif any(keyword in text_lower for keyword in ['apply', 'application', 'submit', 'apply now', 'apply online']):
                link_type = "apply"
            
            # Check for job detail links
            elif any(keyword in href_lower for keyword in ['job', 'position', 'career', 'opening', 'detail', 'view']):
                link_type = "job_details"
            elif any(keyword in text_lower for keyword in ['view', 'details', 'more', 'read', 'learn more', 'full description']):
                link_type = "job_details"
            
            # Check for contact links
            elif any(keyword in href_lower for keyword in ['mailto:', 'email', 'contact']):
                link_type = "email"
            elif any(keyword in text_lower for keyword in ['email', 'contact', 'mail']):
                link_type = "email"
            
            # Check for phone links
            elif any(keyword in href_lower for keyword in ['tel:', 'phone', 'call']):
                link_type = "phone"
            elif any(keyword in text_lower for keyword in ['phone', 'call', 'telephone']):
                link_type = "phone"
            
            # Check for social media links
            elif any(keyword in href_lower for keyword in ['linkedin', 'facebook', 'twitter', 'instagram', 'youtube']):
                link_type = "social"
            elif any(keyword in text_lower for keyword in ['linkedin', 'facebook', 'twitter', 'instagram', 'youtube']):
                link_type = "social"
            
            # Check for external links
            elif href.startswith('http') and not any(keyword in href_lower for keyword in ['apply', 'job', 'position', 'career']):
                link_type = "external"
        
        link_info = {
            'href': href,
            'text': text,
            'type': link_type
        }
        links.append(link_info)
    
    # If we have multiple links, identify the best job-related link
    if len(links) > 1:
        best_link = identify_best_job_link(links, str(job_container), base_url)
        if best_link:
            # Reorder the list to put the best link first
            links.remove(best_link)
            links.insert(0, best_link)
    
    return links

def convert_llm_containers_to_soup(llm_containers):
    """
    Convert LLM-extracted HTML container strings to BeautifulSoup objects.
    
    Args:
        llm_containers (list): List of HTML strings from LLM extraction
        
    Returns:
        list: List of BeautifulSoup Tag objects
    """
    soup_containers = []
    for html_string in llm_containers:
        try:
            soup = BeautifulSoup(html_string, 'html.parser')
            # Get the first meaningful element (usually the root element)
            if soup.find():
                soup_containers.append(soup.find())
        except Exception as e:
            print(f"Error converting LLM container to soup: {str(e)}")
            continue
    return soup_containers

def try_llm_fallback(url, f):
    """
    Try LLM-based job container extraction as a fallback.
    
    Args:
        url (str): The URL to process
        f: File object to write results
        
    Returns:
        list: List of BeautifulSoup Tag objects representing job containers
    """
    try:
        f.write(f"\nTrying LLM fallback for: {url}\n")
        print(f"Trying LLM fallback for: {url}")
        
        # Fetch HTML content using LLM function
        html_content = fetch_html_content(url)
        if not html_content:
            f.write("LLM fallback failed: Could not fetch HTML content\n")
            print("LLM fallback failed: Could not fetch HTML content")
            return []
        
        # Extract job containers using LLM
        llm_containers = extract_job_containers_from_html(html_content, OPENAI_API_KEY)
        if not llm_containers:
            f.write("LLM fallback failed: No job containers found\n")
            print("LLM fallback failed: No job containers found")
            return []
        
        # Convert to BeautifulSoup objects
        soup_containers = convert_llm_containers_to_soup(llm_containers)
        
        f.write(f"LLM fallback successful: Found {len(soup_containers)} job containers\n")
        print(f"LLM fallback successful: Found {len(soup_containers)} job containers")
        
        return soup_containers
        
    except Exception as e:
        f.write(f"LLM fallback error: {str(e)}\n")
        print(f"LLM fallback error: {str(e)}")
        return []

def handle_aspnet_postback_links(job_container, driver, base_url=None):
    """
    Handle ASP.NET WebForms postback links by clicking them and capturing the resulting page.
    
    Args:
        job_container: BeautifulSoup Tag object representing a job container
        driver: Selenium WebDriver instance
        base_url: Optional base URL for context
        
    Returns:
        dict: Dictionary containing job details extracted from the postback result
    """
    job_details = {}
    
    # Find all postback links in the job container
    postback_links = job_container.find_all('a', href=re.compile(r'javascript:__doPostBack'))
    
    if not postback_links:
        return job_details
    
    print(f"Found {len(postback_links)} ASP.NET postback links")
    
    for i, link in enumerate(postback_links):
        try:
            # Get the link text and aria-label for identification
            link_text = link.get_text(strip=True)
            aria_label = link.get('aria-label', '')
            link_id = link.get('id', '')
            
            print(f"Processing postback link {i+1}: {link_text} (aria-label: {aria_label}, id: {link_id})")
            
            # Find the corresponding Selenium element
            try:
                # Try to find by ID first
                if link_id:
                    selenium_element = driver.find_element(By.ID, link_id)
                # Try to find by aria-label
                elif aria_label:
                    selenium_element = driver.find_element(By.CSS_SELECTOR, f'a[aria-label="{aria_label}"]')
                # Try to find by text content
                elif link_text:
                    selenium_element = driver.find_element(By.XPATH, f"//a[contains(text(), '{link_text}')]")
                else:
                    # Fallback: find by href pattern
                    selenium_element = driver.find_element(By.CSS_SELECTOR, f'a[href*="__doPostBack"]')
                
                # Store current URL before clicking
                current_url = driver.current_url
                
                # Click the postback link
                print(f"Clicking postback link: {link_text}")
                selenium_element.click()
                
                # Wait for page to load after postback
                time.sleep(3)
                wait_for_page_load(driver)
                
                # Check if URL changed or page content changed
                new_url = driver.current_url
                if new_url != current_url:
                    print(f"URL changed after postback: {new_url}")
                    job_details['postback_url'] = new_url
                
                # Extract job details from the resulting page
                postback_soup = BeautifulSoup(driver.page_source, "html.parser")
                
                # Look for job details in common patterns
                job_title = extract_job_title_from_page(postback_soup)
                if job_title:
                    job_details['title'] = job_title
                
                job_description = extract_job_description_from_page(postback_soup)
                if job_description:
                    job_details['description'] = job_description
                
                job_location = extract_job_location_from_page(postback_soup)
                if job_location:
                    job_details['location'] = job_location
                
                job_requirements = extract_job_requirements_from_page(postback_soup)
                if job_requirements:
                    job_details['requirements'] = job_requirements
                
                # If we found job details, break (we got what we needed)
                if len(job_details) > 1:  # More than just postback_url
                    print(f"Successfully extracted job details from postback")
                    break
                
                # Go back to the original page for next iteration
                driver.back()
                time.sleep(2)
                wait_for_page_load(driver)
                
            except Exception as e:
                print(f"Error clicking postback link {i+1}: {str(e)}")
                continue
                
        except Exception as e:
            print(f"Error processing postback link {i+1}: {str(e)}")
            continue
    
    return job_details

def extract_job_title_from_page(soup):
    """Extract job title from a job details page."""
    # Common selectors for job titles
    title_selectors = [
        'h1',
        '.job-title',
        '.position-title',
        '.career-title',
        '#job-title',
        '#position-title',
        '.title',
        'h2.job-title',
        'h2.position-title'
    ]
    
    for selector in title_selectors:
        element = soup.select_one(selector)
        if element:
            title = element.get_text(strip=True)
            if title and len(title) > 5:  # Basic validation
                return title
    
    return None

def extract_job_description_from_page(soup):
    """Extract job description from a job details page."""
    # Common selectors for job descriptions
    desc_selectors = [
        '.job-description',
        '.position-description',
        '.career-description',
        '#job-description',
        '#position-description',
        '.description',
        '.job-details',
        '.position-details',
        '.career-details'
    ]
    
    for selector in desc_selectors:
        element = soup.select_one(selector)
        if element:
            description = element.get_text(strip=True)
            if description and len(description) > 20:  # Basic validation
                return description
    
    return None

def extract_job_location_from_page(soup):
    """Extract job location from a job details page."""
    # Common selectors for job locations
    location_selectors = [
        '.job-location',
        '.position-location',
        '.career-location',
        '#job-location',
        '#position-location',
        '.location',
        '[data-location]'
    ]
    
    for selector in location_selectors:
        element = soup.select_one(selector)
        if element:
            location = element.get_text(strip=True)
            if location and len(location) > 2:
                return location
    
    return None

def extract_job_requirements_from_page(soup):
    """Extract job requirements from a job details page."""
    # Common selectors for job requirements
    req_selectors = [
        '.job-requirements',
        '.position-requirements',
        '.career-requirements',
        '#job-requirements',
        '#position-requirements',
        '.requirements',
        '.qualifications',
        '.skills'
    ]
    
    for selector in req_selectors:
        element = soup.select_one(selector)
        if element:
            requirements = element.get_text(strip=True)
            if requirements and len(requirements) > 10:
                return requirements
    
    return None

def process_job_container_with_postback_handling(job_container, driver, base_url, f, job_index):
    """
    Process a job container with special handling for ASP.NET postback links.
    
    Args:
        job_container: BeautifulSoup Tag object representing a job container
        driver: Selenium WebDriver instance
        base_url: Base URL for the page
        f: File object to write results
        job_index: Index of the job being processed
        
    Returns:
        bool: True if job details were successfully extracted
    """
    f.write(f"Job {job_index}:\n")
    f.write(str(job_container))
    
    # Extract and save links from this job container
    job_links = extract_job_links(job_container, base_url)
    if job_links:
        f.write(f"\nLinks found in Job {job_index}:\n")
        for j, link in enumerate(job_links, 1):
            f.write(f"  Link {j}:\n")
            f.write(f"    Type: {link['type']}\n")
            f.write(f"    Text: {link['text']}\n")
            f.write(f"    URL: {link['href']}\n")
        f.write(f"\nTotal links in Job {job_index}: {len(job_links)}\n")
        f.write(f"Link types: {', '.join(set(link['type'] for link in job_links))}\n")
        
        # Check if we have ASP.NET postback links
        postback_links = [link for link in job_links if link['type'] == 'aspnet_postback']
        if postback_links:
            f.write(f"\nFound {len(postback_links)} ASP.NET postback links. Attempting to extract job details...\n")
            print(f"Job {job_index} - Found {len(postback_links)} ASP.NET postback links")
            
            # Try to handle postback links to get job details
            job_details = handle_aspnet_postback_links(job_container, driver, base_url)
            if job_details:
                f.write(f"\nJob details extracted from postback:\n")
                for key, value in job_details.items():
                    f.write(f"  {key}: {value}\n")
                print(f"Job {job_index} - Successfully extracted job details from postback")
                f.write("\n" + "-" * 30 + "\n\n")
                return True
            else:
                f.write(f"\nNo job details could be extracted from postback links\n")
                print(f"Job {job_index} - No job details extracted from postback")
        else:
            print(f"Job {job_index} - Found {len(job_links)} links")
    else:
        f.write(f"\nNo links found in Job {job_index}\n")
        print(f"Job {job_index} - No links found")
    
    f.write("\n" + "-" * 30 + "\n\n")
    print(f"Job {job_index} saved")
    return False

# --- Django Model Integration for Celery Task ---
def scrape_job_listing_page_to_model(job_listing_page):
    """
    Scrape a JobListingPage, accept cookies, extract job containers and links, and save results to JobLink model.
    This function includes all the original logic from run_scraper but saves to Django models instead of files.
    
    Args:
        job_listing_page (JobListingPage): The JobListingPage instance to process
    """
    import logging
    from jobs.models import JobLink
    from services.cookies.cookie_accept import handle_cookie_banner, try_saved_cookie_selector
    from firms.models import CookieBannerRecord
    from django.db import transaction
    
    logger = logging.getLogger(__name__)
    
    firm = job_listing_page.firm
    url = job_listing_page.job_listing_page_link
    if not url or not firm:
        logger.warning(f"Skipping JobListingPage {job_listing_page.id}: missing URL or firm.")
        return

    # Setup Selenium driver
    driver = setup_driver()
    try:
        # Step 1: Accept cookies if needed
        domain = firm.website_url if hasattr(firm, 'website_url') else None
        if domain:
            logger.info(f"Handling cookies for domain: {domain}")
            driver.get(domain)
            time.sleep(2)
            latest = CookieBannerRecord.objects.filter(firm=firm).order_by("-created_at").first()
            if latest and latest.instruction_type and latest.instruction_text:
                clicked, sel_type, sel_val, btn_text, banner_removed = try_saved_cookie_selector(
                    driver, domain, latest.instruction_type, latest.instruction_text
                )
                if not (clicked and banner_removed):
                    logger.info("Saved cookie selector failed, trying automatic handling")
                    handle_cookie_banner(driver, domain, firm.name)
            else:
                logger.info("No saved cookie selector found, trying automatic handling")
                handle_cookie_banner(driver, domain, firm.name)
        
        # Step 2: Navigate to job listing page
        logger.info(f"Navigating to job listing page: {url}")
        driver.get(url)
        wait_for_page_load(driver)
        
        # Initialize job_blocks variable
        job_blocks = []
        iframe_job_blocks = []
        
        # Step 3: Enhanced iframe handling (from original run_scraper)
        iframe_selectors = [
            "iframe#icims_content_iframe",
            "iframe#noscript_icims_content_iframe",
            "iframe[src*='icims.com']",
            "iframe[src*='careers']",
            "iframe[src*='job']",
            "iframe[src*='position']",
            "iframe[src*='recruiting']",
            "iframe[src*='hire']",
            "iframe[src*='apply']"
        ]
        
        iframe_found = False
        for selector in iframe_selectors:
            try:
                iframe = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                logger.info(f"Found iframe with selector: {selector}")
                driver.switch_to.frame(iframe)
                iframe_found = True
                break
            except TimeoutException:
                continue
        
        if not iframe_found:
            logger.info("No iframe found, scraping main page content")
        else:
            logger.info("Successfully switched to iframe context")
        
        # Step 4: Scroll and wait for content
        time.sleep(3)
        scroll_page(driver)
        time.sleep(3)
        
        # Step 5: Find job containers
        soup = BeautifulSoup(driver.page_source, "html.parser")
        job_blocks = find_best_job_container_structure(soup)
        
        if job_blocks:
            logger.info(f"Found {len(job_blocks)} job listings")
            
            # Step 6: Process each job block and save to database
            with transaction.atomic():
                for i, block in enumerate(job_blocks, 1):
                    logger.info(f"Processing job block {i}/{len(job_blocks)}")
                    
                    # Extract links from this job container
                    job_links = extract_job_links(block, base_url=url)
                    
                    if job_links:
                        # Use the original logic to identify the best job link
                        best_link = identify_best_job_link(job_links, str(block), url)
                        
                        if best_link:
                            job_url = best_link['href']
                            
                            # Check if we have ASP.NET postback links and handle them
                            postback_links = [link for link in job_links if link['type'] == 'aspnet_postback']
                            if postback_links:
                                logger.info(f"Job {i} - Found {len(postback_links)} ASP.NET postback links")
                                # Try to handle postback links to get job details
                                job_details = handle_aspnet_postback_links(block, driver, url)
                                if job_details:
                                    logger.info(f"Job {i} - Successfully extracted job details from postback")
                                    # You could save additional details here if needed
                            
                            # Create JobLink record
                            JobLink.objects.get_or_create(
                                firm=firm,
                                job_url=job_url,
                                defaults={
                                    "job_listing_page": job_listing_page,
                                    "job_container": str(block),
                                    "status": "pending",
                                },
                            )
                            logger.info(f"Job {i} - Saved to database: {job_url}")
                        else:
                            logger.warning(f"Job {i} - No suitable job link found")
                    else:
                        logger.warning(f"Job {i} - No links found in job container")
        else:
            logger.info("No job listings found, trying LLM fallback")
            
            # Step 7: Try LLM fallback if no job containers found
            llm_job_blocks = try_llm_fallback_for_model(url)
            if llm_job_blocks:
                logger.info(f"LLM fallback found {len(llm_job_blocks)} job listings")
                
                with transaction.atomic():
                    for i, block in enumerate(llm_job_blocks, 1):
                        logger.info(f"Processing LLM job block {i}/{len(llm_job_blocks)}")
                        
                        # Extract links from this job container
                        job_links = extract_job_links(block, base_url=url)
                        
                        if job_links:
                            # Use the original logic to identify the best job link
                            best_link = identify_best_job_link(job_links, str(block), url)
                            
                            if best_link:
                                job_url = best_link['href']
                                
                                # Check if we have ASP.NET postback links and handle them
                                postback_links = [link for link in job_links if link['type'] == 'aspnet_postback']
                                if postback_links:
                                    logger.info(f"LLM Job {i} - Found {len(postback_links)} ASP.NET postback links")
                                    # Try to handle postback links to get job details
                                    job_details = handle_aspnet_postback_links(block, driver, url)
                                    if job_details:
                                        logger.info(f"LLM Job {i} - Successfully extracted job details from postback")
                                        # You could save additional details here if needed
                                
                                # Create JobLink record
                                JobLink.objects.get_or_create(
                                    firm=firm,
                                    job_url=job_url,
                                    defaults={
                                        "job_listing_page": job_listing_page,
                                        "job_container": str(block),
                                        "status": "pending",
                                    },
                                )
                                logger.info(f"LLM Job {i} - Saved to database: {job_url}")
                            else:
                                logger.warning(f"LLM Job {i} - No suitable job link found")
                        else:
                            logger.warning(f"LLM Job {i} - No links found in job container")
            else:
                logger.warning("LLM fallback also failed to find job listings")
        
        # Step 8: Switch back from iframe if needed
        if iframe_found:
            driver.switch_to.default_content()
            
    except Exception as e:
        logger.error(f"Error scraping JobListingPage {job_listing_page.id}: {e}", exc_info=True)
    finally:
        driver.quit()

def try_llm_fallback_for_model(url):
    """
    Try LLM-based job container extraction as a fallback for model integration.
    This version doesn't require a file object for output.
    
    Args:
        url (str): The URL to process
        
    Returns:
        list: List of BeautifulSoup Tag objects representing job containers
    """
    try:
        print(f"Trying LLM fallback for: {url}")
        
        # Fetch HTML content using LLM function
        html_content = fetch_html_content(url)
        if not html_content:
            print("LLM fallback failed: Could not fetch HTML content")
            return []
        
        # Extract job containers using LLM
        llm_containers = extract_job_containers_from_html(html_content, OPENAI_API_KEY)
        if not llm_containers:
            print("LLM fallback failed: No job containers found")
            return []
        
        # Convert to BeautifulSoup objects
        soup_containers = convert_llm_containers_to_soup(llm_containers)
        
        print(f"LLM fallback successful: Found {len(soup_containers)} job containers")
        
        return soup_containers
        
    except Exception as e:
        print(f"LLM fallback error: {str(e)}")
        return []

# === Test ===
if __name__ == "__main__":
    # Test single URL
    # test_url = "https://bsfcareers.viglobalcloud.com/viRecruitSelfApply/RecDefault.aspx?FilterREID=2"
    # run_scraper(test_url)
    
    excel_path = "data/job_listings.xlsx"   # Update this path to your Excel file
    process_multiple_firms(excel_path)