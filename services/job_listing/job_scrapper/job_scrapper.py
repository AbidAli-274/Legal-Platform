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

def setup_driver():
    options = Options()
    # options.add_argument("--headless")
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

    # Enhanced table structure detection
    if tag.name in ['table', 'tr', 'td', 'th']:
        text = tag.get_text(separator=" ", strip=True).lower()
        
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

def find_best_job_container_structure(soup):
    """
    Find the best job container structure using multiple strategies.
    """
    # First, analyze the page structure to find common repeating containers
    common_containers = analyze_page_structure(soup)
    
    if common_containers:
        # Get the most common container structure
        best_structure = common_containers[0]
        
        # Find all elements matching this structure
        job_containers = []
        for tag in soup.find_all(["div", "section", "article", "li", "table", "tr", "td"]):
            if get_structure_signature(tag) == best_structure:
                if contains_job_signals(tag):
                    job_containers.append(tag)
        
        if job_containers:
            return job_containers
    
    # If no common containers found, try specific structures
    
    # Check for custom components like the one in your example
    custom_components = soup.find_all('div', class_=lambda x: x and any(cls in str(x).lower() 
        for cls in ['current-openings-item', 'job-item', 'career-item', 'position-item']))
    if custom_components:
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
    
    for tag in soup.find_all(["div", "section", "article", "li", "table", "tr", "td"]):
        if not isinstance(tag, Tag) or not tag.get_text(strip=True):
            continue
        
        # Skip navigation menu items
        if tag.name == 'li' and tag.get('class') and any('menu-item' in cls for cls in tag.get('class')):
            continue
        
        if contains_job_signals(tag):
            structure = get_structure_signature(tag)
            container_scores[structure].append(tag)
    
    if not container_scores:
        return []
    
    # Pick structure with most matches
    best_structure = max(container_scores.items(), key=lambda x: len(x[1]))
    return best_structure[1]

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

def save_html_results(domain, containers, filename="results/job_extracting_results.txt"):
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"\n\n===== {domain.upper()} JOB LISTINGS ({len(containers)}) =====\n")
        for tag in containers:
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
                f.write("--- END OF JOB ---\n")
            elif tag.name == 'li' and tag.find('div', class_='title'):
                # Handle simple list structure
                title_div = tag.find('div', class_='title')
                if title_div and title_div.find('a'):
                    job_link = title_div.find('a')
                    f.write(f"Title: {job_link.get_text(strip=True)}\n")
                    f.write(f"Link: {job_link.get('href')}\n")
                    f.write("--- END OF JOB ---\n")
            else:
                f.write(str(tag))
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
                                    f.write(f"Job {i}:\n")
                                    f.write(str(block))
                                    f.write("\n" + "-" * 30 + "\n\n")
                                successful_scrapes += 1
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
                                f.write(f"Job {i}:\n")
                                f.write(str(block))
                                f.write("\n" + "-" * 30 + "\n\n")
                            successful_scrapes += 1
                        else:
                            f.write("\nNo job listings found.\n")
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
                summary_file.write(f"Status: {'Success' if job_blocks else 'Failed'}\n")
                if job_blocks:
                    summary_file.write(f"Jobs found: {len(job_blocks)}\n")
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
                        f.write(f"Job {i}:\n")
                        f.write(str(block))
                        f.write("\n" + "-" * 30 + "\n\n")
                        print(f"Job {i} saved")
                else:
                    f.write("\nNo job listings found.\n")
                    print("\nNo job listings found")
                    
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


# === Test ===
if __name__ == "__main__":
    # Test single URL
    # test_url = "https://recruiting.seyfarth.com/viRecruitSelfApply/RecDefault.aspx?Tag=8feb1bec-3c79-490f-865b-7d634f16f295"
    # run_scraper(test_url)
    
    # Test multiple firms from Excel
    excel_path = "data/job_listings.xlsx"   # Update this path to your Excel file
    process_multiple_firms(excel_path)
