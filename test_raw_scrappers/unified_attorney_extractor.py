"""
Unified Attorney Details Extractor
Combines logic from profile_page_extractor.py and container_details_extractor.py
to maximize attorney details extraction.

Logic:
1. Check if profile page URL is present for each attorney
2. If profile URL exists: extract from profile page (including bio details)
3. If profile URL doesn't exist: extract from attorney container only
4. If profile extraction yields < 2 fields: also try container extraction
5. Compare both extractions and combine to get maximum fields

Input Files:
- results/html_snippets.txt (attorney containers from listing pages)
- results/profile_html_snippets.txt (full profile page HTML)

Output Files:
- results/unified_extracted_details.xlsx
- results/unified_extracted_details.txt
"""

import re
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urlparse, urljoin


# ============================================================================
# URL HELPERS
# ============================================================================

def get_base_url(firm_url):
    """Extract base URL (scheme + domain) from a full URL."""
    if not firm_url:
        return None
    parsed = urlparse(firm_url)
    if parsed.scheme and parsed.netloc:
        return f"{parsed.scheme}://{parsed.netloc}"
    return None


def make_absolute_url(relative_url, base_url):
    """Convert a relative URL to absolute using the base URL."""
    if not relative_url:
        return None
    if not base_url:
        return relative_url
    
    # Already absolute
    if relative_url.startswith(("http://", "https://")):
        return relative_url
    
    # Use urljoin for proper URL resolution
    return urljoin(base_url + "/", relative_url)


# ============================================================================
# REGEX PATTERNS
# ============================================================================

EMAIL_PATTERN = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

PHONE_PATTERNS = [
    r"\+\d{1,3}[\d.\-\s()]{7,20}",  # International: +1.213.891.7889, +44 20 7710 1000
    r"\(\d{3}\)\s*\d{3}[-.\s]?\d{4}",  # US: (123) 456-7890
    r"\d{3}[-.\s]\d{3}[-.\s]\d{4}",  # US: 123-456-7890, 123.456.7890
    r"\d{3}\.\d{3}\.\d{4}",  # Dotted: 213.891.7889
    r"\d{2,4}[-.\s]\d{3,4}[-.\s]\d{4}",  # Various formats
]

# Common legal titles/positions
TITLE_KEYWORDS = [
    # Partners
    "Managing Partner", "Senior Partner", "Founding Partner", "Partner",
    "Equity Partner", "Non-Equity Partner", "Income Partner",
    # Associates
    "Senior Associate", "Associate", "Junior Associate",
    # Counsel
    "Senior Counsel", "Of Counsel", "Counsel", "Special Counsel", "General Counsel",
    # Legal professionals
    "Attorney", "Lawyer", "Solicitor", "Barrister", "Advocate",
    # Leadership/Management
    "Director", "Principal", "Member", "Shareholder",
    "President", "CEO", "COO", "CMO", "CIO", "CFO",
    "President & CEO", "Chief Executive Officer", "Chief Operating Officer",
    "Chief Marketing Officer", "Chief Innovation Officer", "Chief Financial Officer",
    "Firm Chair", "Chair", "Chairman", "Vice Chair",
    # Support staff
    "Paralegal", "Paralegal Coordinator", "Senior Paralegal", "Legal Assistant",
    "Nurse Consultant", "Technical Advisor", "Litigation Support Specialist",
    "Legal Secretary", "Legal Administrator", "Office Manager",
    # Other
    "Fellow", "Clerk", "Intern", "Law Clerk",
]

# Common US and international cities for law firms
KNOWN_CITIES = [
    "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
    "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "San Francisco",
    "Boston", "Seattle", "Denver", "Washington", "Atlanta", "Miami", "Detroit",
    "Minneapolis", "Charlotte", "Portland", "Sacramento", "Las Vegas", "Baltimore",
    "London", "Paris", "Frankfurt", "Munich", "Berlin", "Amsterdam", "Brussels",
    "Madrid", "Barcelona", "Milan", "Rome", "Zurich", "Geneva", "Vienna",
    "Dubai", "Abu Dhabi", "Riyadh", "Doha", "Hong Kong", "Singapore", "Tokyo",
    "Sydney", "Melbourne", "Toronto", "Vancouver", "Montreal", "Mexico City",
    "São Paulo", "Shanghai", "Beijing", "Seoul", "Mumbai", "Delhi",
    "Oklahoma City", "Kansas City", "Salt Lake City", "St. Louis", "New Orleans",
    "Cleveland", "Pittsburgh", "Cincinnati", "Columbus", "Indianapolis", "Nashville",
    "Memphis", "Louisville", "Milwaukee", "Raleigh", "Tampa", "Orlando",
]

# Noise patterns to filter out
NOISE_PATTERNS = [
    r"tap to view",
    r"click to view",
    r"view profile",
    r"view bio",
    r"read more",
    r"learn more",
    r"filter by",
    r"sort by",
    r"search",
    r"show more",
    r"load more",
    r"see all",
    r"back to",
    r"return to",
    r"jump to",
    r"skip to",
    r"go to",
    r"select",
    r"choose",
    r"browse",
    r"explore",
    r"disclaimer",
    r"privacy policy",
    r"terms of use",
    r"cookie",
    r"subscribe",
    r"newsletter",
    r"follow us",
    r"share this",
    r"print this",
    r"download",
    r"pdf",
    r"vcard",
]

# Invalid URL patterns
INVALID_URL_PATTERNS = [
    r"^#",  # Anchor only
    r"^javascript:",  # JavaScript
    r"^mailto:",  # Email links
    r"^tel:",  # Phone links
    r"\?.*search",  # Search query params
    r"\?.*filter",  # Filter query params
    r"#form",  # Form anchors
    r"do_item_search",  # Search actions
]


# ============================================================================
# EXTRACTION HELPERS
# ============================================================================

def find_by_class_pattern(soup, class_patterns, tag_types=None):
    """Find elements by class name patterns (case-insensitive)."""
    results = []
    for pattern in class_patterns:
        regex = re.compile(pattern, re.IGNORECASE)
        if tag_types:
            found = soup.find_all(tag_types, class_=regex)
        else:
            found = soup.find_all(class_=regex)
        results.extend(found)
    return results


def find_by_data_attr_pattern(soup, attr_patterns):
    """Find elements by data-* attribute patterns."""
    results = []
    for tag in soup.find_all(True):
        for attr, value in tag.attrs.items():
            if isinstance(value, str):
                for pattern in attr_patterns:
                    if re.search(pattern, attr, re.IGNORECASE) or re.search(pattern, value, re.IGNORECASE):
                        results.append(tag)
                        break
    return results


def clean_text(text):
    """Clean and normalize extracted text."""
    if not text:
        return None
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    # Remove common noise prefixes
    text = re.sub(r'^(Email|Phone|Tel|Fax|Office|Location|Title|Position):\s*', '', text, flags=re.IGNORECASE)
    return text if text else None


def contains_noise(text):
    """Check if text contains noise patterns that indicate UI/navigation elements."""
    if not text:
        return False
    text_lower = text.lower()
    for pattern in NOISE_PATTERNS:
        if re.search(pattern, text_lower):
            return True
    return False


def is_concatenated_text(text):
    """Detect if text appears to be multiple items concatenated without spaces."""
    if not text:
        return False
    
    # Check for lowercase immediately followed by uppercase (missing space)
    if re.search(r'[a-z][A-Z]', text):
        matches = re.findall(r'[a-z][A-Z]', text)
        if len(matches) >= 2:
            return True
    
    return False


def validate_url(url):
    """Validate if a URL is a proper profile link."""
    if not url:
        return None
    
    url = url.strip()
    
    # Check for invalid patterns
    for pattern in INVALID_URL_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            return None
    
    # Must start with http, https, or /
    if not re.match(r'^(https?://|/)', url):
        if re.match(r'^[a-zA-Z0-9][\w\-/]+$', url) and '/' in url:
            return url
        if re.match(r'^[\w]+-[\w\-]+$', url):
            return url
        return None
    
    # Check URL doesn't have too many query params
    if url.count('?') > 0:
        query_part = url.split('?')[1] if '?' in url else ''
        if any(ind in query_part.lower() for ind in ['search', 'filter', 'sort', 'page=', 'letter=']):
            return None
    
    return url


# ============================================================================
# EMAIL EXTRACTION
# ============================================================================

def extract_email(soup):
    """Extract email from HTML using multiple strategies."""
    
    # Strategy 1: Look for mailto: links (most reliable)
    mailto_links = soup.find_all("a", href=re.compile(r"^mailto:", re.IGNORECASE))
    for link in mailto_links:
        href = link.get("href", "")
        match = re.search(EMAIL_PATTERN, href)
        if match:
            email = match.group(0).lower()
            # Skip generic emails
            skip_patterns = [r"info@", r"contact@", r"admin@", r"support@", r"noreply@", r"careers@", r"hr@"]
            if not any(re.match(p, email) for p in skip_patterns):
                return email
    
    # Strategy 2: Look for buttons/links with "email" text
    for elem in soup.find_all(["button", "a"]):
        text = elem.get_text(strip=True).lower()
        if "email" in text and ("me" in text or "contact" in text):
            aria_label = elem.get("aria-label", "")
            if aria_label:
                match = re.search(EMAIL_PATTERN, aria_label)
                if match:
                    return match.group(0).lower()
    
    # Strategy 3: Look for elements with email-related classes
    email_class_patterns = [r"email", r"mail", r"e-mail", r"contact.*email"]
    email_elements = find_by_class_pattern(soup, email_class_patterns)
    for elem in email_elements:
        if elem.name == "a":
            href = elem.get("href", "")
            match = re.search(EMAIL_PATTERN, href)
            if match:
                return match.group(0).lower()
        text = elem.get_text(strip=True)
        match = re.search(EMAIL_PATTERN, text)
        if match:
            return match.group(0).lower()
    
    # Strategy 4: Look for wpgb-block elements with mailto links
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        for link in block.find_all("a", href=re.compile(r"^mailto:", re.IGNORECASE)):
            href = link.get("href", "")
            match = re.search(EMAIL_PATTERN, href)
            if match:
                return match.group(0).lower()
    
    # Strategy 5: Look for <a> tags with email-like text
    for link in soup.find_all("a"):
        text = link.get_text(strip=True)
        if re.match(EMAIL_PATTERN, text):
            return text.lower()
    
    # Strategy 6: Look for labels like "Email:" followed by email
    for elem in soup.find_all(["dt", "th", "label", "strong", "b", "span"]):
        text = elem.get_text(strip=True).lower()
        if text in ["email", "email:", "e-mail", "e-mail:"]:
            next_elem = elem.find_next_sibling()
            if next_elem:
                next_text = next_elem.get_text(strip=True)
                match = re.search(EMAIL_PATTERN, next_text)
                if match:
                    return match.group(0).lower()
            parent = elem.parent
            if parent:
                parent_text = parent.get_text(strip=True)
                match = re.search(EMAIL_PATTERN, parent_text)
                if match:
                    return match.group(0).lower()
    
    # Strategy 7: Search all text content (fallback)
    full_text = soup.get_text()
    matches = re.findall(EMAIL_PATTERN, full_text)
    if matches:
        for email in matches:
            email = email.lower()
            skip_patterns = [r"info@", r"contact@", r"admin@", r"support@", r"noreply@", r"careers@", r"hr@"]
            if not any(re.match(p, email) for p in skip_patterns):
                return email
        return matches[0].lower()
    
    return None


# ============================================================================
# PHONE EXTRACTION
# ============================================================================

def extract_phone(soup):
    """Extract phone number from HTML using multiple strategies."""
    
    # Strategy 1: Look for tel: links (most reliable)
    tel_links = soup.find_all("a", href=re.compile(r"^tel:", re.IGNORECASE))
    for link in tel_links:
        href = link.get("href", "")
        phone = re.sub(r"^tel:", "", href, flags=re.IGNORECASE)
        phone = re.sub(r"[^\d+.\-\s()]", "", phone).strip()
        digit_count = len(re.sub(r"\D", "", phone))
        if digit_count >= 7:
            link_text = link.get_text(strip=True)
            if link_text:
                link_digits = len(re.sub(r"\D", "", link_text))
                if link_digits >= 7:
                    return link_text
            return phone
    
    # Strategy 2: Look for elements with phone-related classes
    phone_class_patterns = [r"phone", r"tel", r"number", r"dial", r"mobile", r"cell", r"contact.*phone", r"direct"]
    phone_elements = find_by_class_pattern(soup, phone_class_patterns)
    for elem in phone_elements:
        text = elem.get_text(strip=True)
        for pattern in PHONE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
    
    # Strategy 3: Look for wpgb-block elements with phone numbers
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        text = block.get_text(strip=True)
        for pattern in PHONE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
    
    # Strategy 4: Look for labels like "Phone:" or "Tel:"
    for elem in soup.find_all(["dt", "th", "label", "strong", "b", "span"]):
        text = elem.get_text(strip=True).lower()
        if text in ["phone", "phone:", "telephone", "telephone:", "tel", "tel:", "direct", "direct:", "office", "office:"]:
            next_elem = elem.find_next_sibling()
            if next_elem:
                next_text = next_elem.get_text(strip=True)
                for pattern in PHONE_PATTERNS:
                    match = re.search(pattern, next_text)
                    if match:
                        return match.group(0).strip()
            parent = elem.parent
            if parent:
                parent_text = parent.get_text(strip=True)
                for pattern in PHONE_PATTERNS:
                    match = re.search(pattern, parent_text)
                    if match:
                        return match.group(0).strip()
    
    # Strategy 5: Search all text content
    full_text = soup.get_text()
    for pattern in PHONE_PATTERNS:
        match = re.search(pattern, full_text)
        if match:
            phone = match.group(0).strip()
            digits = re.sub(r"\D", "", phone)
            if len(digits) >= 7:
                return phone
    
    return None


# ============================================================================
# TITLE/POSITION EXTRACTION
# ============================================================================

def validate_title(text, attorney_name=None):
    """Validate and clean a title string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    if contains_noise(text):
        return None
    
    # Remove attorney name if concatenated
    if attorney_name:
        name_parts = attorney_name.replace(",", "").replace(".", "").split()
        for part in name_parts:
            if len(part) > 2:
                for kw in TITLE_KEYWORDS:
                    pattern = rf"^.*{re.escape(part)}({re.escape(kw)})"
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        text = match.group(1)
                        break
        
        if text.startswith(attorney_name):
            text = text[len(attorney_name):].strip()
        
        for part in name_parts:
            if len(part) > 2 and text.lower().startswith(part.lower()):
                for kw in TITLE_KEYWORDS:
                    idx = text.lower().find(kw.lower())
                    if idx > 0:
                        text = text[idx:].strip()
                        break
                break
    
    if is_concatenated_text(text):
        for kw in TITLE_KEYWORDS:
            if kw.lower() in text.lower():
                match = re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE)
                if match:
                    text = kw
                    break
        else:
            return None
    
    text = clean_text(text)
    if not text:
        return None
    
    if len(text) > 80:
        return None
    
    has_keyword = any(
        re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE) 
        for kw in TITLE_KEYWORDS
    )
    if not has_keyword:
        return None
    
    if " - " in text:
        text = text.split(" - ")[0].strip()
    if " | " in text:
        text = text.split(" | ")[0].strip()
    
    return text


def extract_title(soup, attorney_name=None):
    """Extract job title/position from HTML."""
    
    # Strategy 1: Look for elements with title/position-related classes
    title_class_patterns = [
        r"^position$", r"^role$", r"^level$", r"^designation$",
        r"job[-_]?title", r"employee[-_]?title", r"professional[-_]?title",
        r"^title$", r"attorney[-_]?title", r"bio[-_]?title",
    ]
    title_elements = find_by_class_pattern(soup, title_class_patterns)
    for elem in title_elements:
        text = elem.get_text(strip=True)
        validated = validate_title(text, attorney_name)
        if validated:
            return validated
    
    # Strategy 2: Look for data-* attributes related to title
    title_data_patterns = [r"title", r"position", r"role", r"level", r"employee"]
    data_elements = find_by_data_attr_pattern(soup, title_data_patterns)
    for elem in data_elements:
        text = elem.get_text(strip=True)
        validated = validate_title(text, attorney_name)
        if validated:
            return validated
    
    # Strategy 3: Look for h2/h3 elements that might contain title
    for heading in soup.find_all(["h2", "h3", "h4"]):
        text = heading.get_text(strip=True)
        if len(text) < 60:
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    # Strategy 4: Look for <small> tags with title
    for small in soup.find_all("small"):
        text = small.get_text(strip=True)
        if text.isupper() or any(kw.lower() in text.lower() for kw in TITLE_KEYWORDS):
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    # Strategy 5: Look for wpgb-block elements
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        text = block.get_text(strip=True)
        if len(text) < 40:
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    # Strategy 6: Look for labels like "Title:" or "Position:"
    for elem in soup.find_all(["dt", "th", "label", "strong", "b"]):
        text = elem.get_text(strip=True).lower()
        if text in ["title", "title:", "position", "position:", "role", "role:"]:
            next_elem = elem.find_next_sibling()
            if next_elem:
                next_text = next_elem.get_text(strip=True)
                validated = validate_title(next_text, attorney_name)
                if validated:
                    return validated
    
    # Strategy 7: Look for <p>, <span>, <div> with title keywords
    for tag in soup.find_all(["p", "span", "div", "dd"]):
        text = tag.get_text(strip=True)
        if len(text) < 60:
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    return None


# ============================================================================
# OFFICE/LOCATION EXTRACTION
# ============================================================================

def validate_office(text):
    """Validate and clean an office/location string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    if contains_noise(text):
        return None
    
    if is_concatenated_text(text):
        return None
    
    if len(text) > 60:
        return None
    
    if re.search(EMAIL_PATTERN, text):
        return None
    
    has_city = any(city.lower() in text.lower() for city in KNOWN_CITIES)
    has_state = re.search(r'\b[A-Z]{2}\b', text) is not None
    
    if not (has_city or has_state):
        return None
    
    return text


def extract_office(soup):
    """Extract office/location from HTML."""
    
    # Strategy 1: Look for elements with office/location-related classes
    office_class_patterns = [
        r"^office$", r"^location$", r"^city$", r"^address$", r"^region$",
        r"office[-_]?location", r"bio[-_]?office", r"attorney[-_]?office",
    ]
    office_elements = find_by_class_pattern(soup, office_class_patterns)
    for elem in office_elements:
        text = elem.get_text(strip=True)
        validated = validate_office(text)
        if validated:
            return validated
    
    # Strategy 2: Look for data-* attributes related to office
    office_data_patterns = [r"office", r"location", r"city", r"address"]
    data_elements = find_by_data_attr_pattern(soup, office_data_patterns)
    for elem in data_elements:
        text = elem.get_text(strip=True)
        validated = validate_office(text)
        if validated:
            return validated
    
    # Strategy 3: Look for labels like "Office:" or "Location:"
    for elem in soup.find_all(["dt", "th", "label", "strong", "b"]):
        text = elem.get_text(strip=True).lower()
        if text in ["office", "office:", "location", "location:", "city", "city:"]:
            next_elem = elem.find_next_sibling()
            if next_elem:
                next_text = next_elem.get_text(strip=True)
                validated = validate_office(next_text)
                if validated:
                    return validated
    
    # Strategy 4: Look for links to office/location pages
    for link in soup.find_all("a", href=True):
        href = link.get("href", "").lower()
        if any(kw in href for kw in ["office", "location", "contact-"]):
            text = link.get_text(strip=True)
            if text and len(text) < 50:
                validated = validate_office(text)
                if validated:
                    return validated
    
    # Strategy 5: Look for <p> tags with known city names
    for p in soup.find_all(["p", "span", "div"]):
        text = p.get_text(strip=True)
        if len(text) < 40 and len(text) > 2:
            for city in KNOWN_CITIES:
                if text.lower() == city.lower() or text.lower().startswith(city.lower() + ","):
                    return text
    
    # Strategy 6: Search for known cities in text (fallback)
    full_text = soup.get_text()
    for city in KNOWN_CITIES:
        pattern = rf"\b{re.escape(city)}\b(?:,?\s*[A-Z]{{2}})?"
        match = re.search(pattern, full_text)
        if match:
            result = match.group(0).strip()
            if not contains_noise(result):
                return result
    
    return None


# ============================================================================
# BIO EXTRACTION (Profile Page Only)
# ============================================================================

def clean_bio_text(text):
    """Clean and normalize bio text."""
    if not text:
        return None
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'\s*(Read More|Read Less|Show More|Show Less)\s*', ' ', text, flags=re.IGNORECASE)
    text = text.strip()
    return text if text and len(text) > 20 else None


def extract_full_content(container, skip_filter=True):
    """Extract all text content from a container, including paragraphs and list items."""
    if not container:
        return []
    
    parts = []
    
    skip_sections = ["credentials", "education", "news", "insights", 
                    "qualifications", "publication", "areas", 
                    "events", "awards", "honors", "speaking", "articles",
                    "distinctions", "presentations", "professional-and-civic"]
    
    for elem in container.find_all(["p", "li"], recursive=True):
        if skip_filter:
            parent_ids = []
            for p in elem.parents:
                if p == container:
                    break
                pid = p.get("id", "")
                if pid:
                    parent_ids.append(pid)
            
            if any(skip in pid.lower() for pid in parent_ids for skip in skip_sections):
                continue
        
        text = elem.get_text(strip=True)
        if text and len(text) > 10:
            if elem.name == "li":
                text = "• " + text
            parts.append(text)
    
    return parts


def extract_bio(soup):
    """Extract attorney bio/description from profile HTML using multiple strategies."""
    
    bio_parts = []
    
    # Strategy 1: Look for "impactful-lead-copy" class (Skadden pattern)
    impactful_lead = soup.find("div", class_="impactful-lead-copy")
    if impactful_lead:
        text = impactful_lead.get_text(strip=True)
        cleaned = clean_bio_text(text)
        if cleaned:
            bio_parts.append(cleaned)
    
    # Strategy 2: Look for "field-bioprofile" class (Latham pattern)
    bio_profile = soup.find("div", class_=re.compile(r"field-bioprofile", re.IGNORECASE))
    if bio_profile:
        content_parts = extract_full_content(bio_profile)
        for text in content_parts:
            if text and text not in bio_parts:
                bio_parts.append(text)
    
    # Strategy 3: Look for section with id="about"
    about_section = soup.find("section", id="about")
    if about_section:
        read_more = about_section.find("div", class_=re.compile(r"read-more-intro|read-more", re.IGNORECASE))
        if read_more:
            content_parts = extract_full_content(read_more)
            for text in content_parts:
                if text and text not in bio_parts:
                    bio_parts.append(text)
    
    # Strategy 4: Look for section with id="profile"
    profile_section = soup.find("section", id="profile")
    if profile_section:
        content = profile_section.find("div", class_="section-content")
        if content:
            content_parts = extract_full_content(content)
            for text in content_parts:
                if text and text not in bio_parts:
                    bio_parts.append(text)
    
    # Strategy 5: Look for section--bio class
    bio_section = soup.find("section", class_=re.compile(r"section--bio", re.IGNORECASE))
    if bio_section and "experience" not in bio_section.get("id", "").lower():
        content_div = bio_section.find("div", class_=re.compile(r"section-content|wrapper", re.IGNORECASE))
        if content_div:
            content_parts = extract_full_content(content_div)
            for text in content_parts:
                if text and text not in bio_parts:
                    bio_parts.append(text)
    
    # Strategy 6: Look for overview-wrapper with Bio header
    overview = soup.find("div", class_="overview-wrapper")
    if overview:
        header = overview.find("h2", class_="section-heading")
        if header and "bio" in header.get_text(strip=True).lower():
            read_more = overview.find("div", class_=re.compile(r"read-more", re.IGNORECASE))
            if read_more:
                content_parts = extract_full_content(read_more)
                for text in content_parts:
                    if text and text not in bio_parts:
                        bio_parts.append(text)
    
    # Strategy 7: Look for id="bio_content"
    bio_content = soup.find(id="bio_content")
    if bio_content:
        content_parts = extract_full_content(bio_content)
        for text in content_parts:
            if text and text not in bio_parts:
                bio_parts.append(text)
        if not bio_parts:
            paragraphs = bio_content.find_all("p", recursive=True)
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20 and text not in bio_parts:
                    bio_parts.append(text)
    
    # Strategy 8: Look for div with class containing "bio_content" or "bioContent"
    bio_content_div = soup.find("div", class_=re.compile(r"bio[_-]?content|bioContent", re.IGNORECASE))
    if bio_content_div and bio_content_div != bio_content:
        content_parts = extract_full_content(bio_content_div)
        for text in content_parts:
            if text and text not in bio_parts:
                bio_parts.append(text)
    
    # Strategy 9: Look for main content with Overview section
    main_content = soup.find("main", id="mainContent")
    if main_content and not bio_parts:
        overview_heading = main_content.find(["h2", "h3"], string=re.compile(r"Overview", re.IGNORECASE))
        if overview_heading:
            next_elem = overview_heading.find_next_sibling()
            while next_elem:
                if next_elem.name == "div" and next_elem.get("id", "").startswith("bio"):
                    content_parts = extract_full_content(next_elem)
                    for text in content_parts:
                        if text and text not in bio_parts:
                            bio_parts.append(text)
                    break
                elif next_elem.name in ["h2", "h3"]:
                    break
                next_elem = next_elem.find_next_sibling()
    
    # Strategy 9a: Look for section with id containing "overview"
    if not bio_parts:
        overview_heading = soup.find(["h2", "h3"], id=re.compile(r"jump[-_]?overview|overview", re.IGNORECASE))
        if overview_heading:
            parent = overview_heading.parent
            if parent:
                body_content = parent.find("div", class_="body-content")
                if body_content:
                    paragraphs = body_content.find_all("p", recursive=True)
                    for p in paragraphs:
                        text = p.get_text(strip=True)
                        if text and len(text) > 30 and text not in bio_parts:
                            bio_parts.append(text)
    
    # Strategy 9b: Look for section element containing Overview heading
    if not bio_parts:
        sections = soup.find_all("section")
        for section in sections:
            section_id = section.get("id", "").lower()
            if "overview" in section_id or section.find(["h2", "h3"], string=re.compile(r"Overview", re.IGNORECASE)):
                if any(skip in section_id for skip in ["experience", "credential", "education", "news"]):
                    continue
                paragraphs = section.find_all("p", recursive=True)
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 30 and text not in bio_parts:
                        bio_parts.append(text)
                if bio_parts:
                    break
    
    # Strategy 10: Look for itemSection with bio content
    if not bio_parts:
        item_sections = soup.find_all("div", class_=re.compile(r"itemSection", re.IGNORECASE))
        for section in item_sections:
            section_id = section.get("id", "").lower()
            if section_id.startswith("bio") and not any(x in section_id for x in ["education", "bar", "cert", "area", "news"]):
                content_parts = extract_full_content(section)
                for text in content_parts:
                    if text and text not in bio_parts:
                        bio_parts.append(text)
                if bio_parts:
                    break
    
    # Strategy 11: Look for "entry-content" class
    entry_content = soup.find("div", class_=re.compile(r"entry-content", re.IGNORECASE))
    if entry_content:
        content_parts = extract_full_content(entry_content)
        for text in content_parts:
            if text and text not in bio_parts:
                bio_parts.append(text)
        if not bio_parts:
            paragraphs = entry_content.find_all("p", recursive=True)
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20 and text not in bio_parts:
                    bio_parts.append(text)
    
    # Strategy 12: Look for "rte" class (Rich Text Editor)
    rte_elements = soup.find_all("div", class_=re.compile(r"^rte$|richTextElement", re.IGNORECASE))
    for rte in rte_elements:
        if rte.find_parent(["nav", "footer", "header"]):
            continue
        if rte == entry_content:
            continue
        content_parts = extract_full_content(rte)
        for text in content_parts:
            if text and text not in bio_parts:
                bio_parts.append(text)
        if not bio_parts:
            paragraphs = rte.find_all("p", recursive=True)
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20 and text not in bio_parts:
                    bio_parts.append(text)
        if bio_parts:
            break
    
    # Strategy 13: Look for "intro-text" or "intro-content" class
    intro_elements = soup.find_all("div", class_=re.compile(r"intro[-_]?text|intro[-_]?content", re.IGNORECASE))
    for intro in intro_elements:
        if intro.find("p"):
            content_parts = extract_full_content(intro)
            for text in content_parts:
                if text and text not in bio_parts:
                    bio_parts.append(text)
            if not bio_parts:
                paragraphs = intro.find_all("p", recursive=True)
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20 and text not in bio_parts:
                        bio_parts.append(text)
    
    # Strategy 14: Look for classes containing "_bio_"
    if not bio_parts:
        all_divs = soup.find_all("div")
        for div in all_divs:
            classes = div.get("class", [])
            class_str = " ".join(classes) if isinstance(classes, list) else str(classes)
            if re.search(r"_bio_|_bio\b", class_str, re.IGNORECASE):
                rich_text = div.find("div", class_=re.compile(r"richText|rich[-_]?text", re.IGNORECASE))
                target = rich_text if rich_text else div
                content_parts = extract_full_content(target)
                for text in content_parts:
                    if text and text not in bio_parts:
                        bio_parts.append(text)
                if not bio_parts:
                    paragraphs = target.find_all("p", recursive=True)
                    for p in paragraphs:
                        text = p.get_text(strip=True)
                        if text and len(text) > 20 and text not in bio_parts:
                            bio_parts.append(text)
                if bio_parts:
                    break
    
    # Strategy 15: Look for classes containing "richText" or "rich-text"
    if not bio_parts:
        rich_text_elements = soup.find_all("div", class_=re.compile(r"richText|rich[-_]?text|RichText_richtext", re.IGNORECASE))
        for elem in rich_text_elements:
            if elem.find_parent(["nav", "footer", "header"]):
                continue
            parent_section = elem.find_parent("div", class_=re.compile(r"publication|presentation|distinction|credential|news|event", re.IGNORECASE))
            if parent_section:
                continue
            parent_with_label = elem.find_parent(attrs={"aria-label": True})
            if parent_with_label:
                label = parent_with_label.get("aria-label", "").lower()
                if any(skip in label for skip in ["publication", "presentation", "distinction", "credential", "news", "event"]):
                    continue
            content_parts = extract_full_content(elem)
            if content_parts and len(content_parts) > 0:
                for text in content_parts:
                    if text and text not in bio_parts:
                        bio_parts.append(text)
            if not bio_parts:
                paragraphs = elem.find_all("p", recursive=True)
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20 and text not in bio_parts:
                        bio_parts.append(text)
            if bio_parts:
                break
    
    # Strategy 16: Look for article or main content with paragraphs
    if not bio_parts:
        main_containers = soup.find_all(["article", "main"])
        for container in main_containers:
            nav_count = len(container.find_all("nav"))
            p_count = len(container.find_all("p"))
            if p_count > nav_count and p_count > 0:
                content_divs = container.find_all("div", recursive=True)
                for div in content_divs:
                    paragraphs = div.find_all("p", recursive=False)
                    if len(paragraphs) >= 1:
                        total_text_len = sum(len(p.get_text(strip=True)) for p in paragraphs)
                        if total_text_len > 100:
                            content_parts = extract_full_content(div)
                            for text in content_parts:
                                if text and text not in bio_parts:
                                    bio_parts.append(text)
                            if bio_parts:
                                break
                if bio_parts:
                    break
    
    # Strategy 17: Generic bio/biography class patterns
    bio_class_patterns = [
        r"^bio$", r"^biography$", r"bio[-_]?text", r"bio[-_]?description",
        r"attorney[-_]?bio", r"profile[-_]?bio", r"lead[-_]?copy", 
        r"intro[-_]?copy", r"about[-_]?text", r"overview[-_]?text",
        r"lawyer[-_]?bio", r"professional[-_]?bio", r"person[-_]?bio",
    ]
    if not bio_parts:
        bio_elements = find_by_class_pattern(soup, bio_class_patterns)
        for elem in bio_elements:
            if elem.name in ["nav", "button", "a"]:
                continue
            content_parts = extract_full_content(elem)
            if content_parts:
                for text in content_parts:
                    if text and text not in bio_parts:
                        bio_parts.append(text)
                break
    
    # Strategy 18: Look for any element with id containing "bio"
    if not bio_parts:
        bio_id_elements = soup.find_all(id=re.compile(r"bio", re.IGNORECASE))
        for elem in bio_id_elements:
            elem_id = elem.get("id", "").lower()
            if any(skip in elem_id for skip in ["education", "bar", "cert", "area", "news", "pub", "event"]):
                continue
            paragraphs = elem.find_all("p", recursive=True)
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20 and text not in bio_parts:
                    bio_parts.append(text)
            if bio_parts:
                break
    
    # Strategy 19: Look for itemSection class with paragraphs
    if not bio_parts:
        item_sections = soup.find_all("div", class_=re.compile(r"itemSection", re.IGNORECASE))
        for section in item_sections:
            paragraphs = section.find_all("p", recursive=True)
            if len(paragraphs) >= 1:
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20 and text not in bio_parts:
                        bio_parts.append(text)
                if bio_parts:
                    break
    
    # Strategy 20: Ultimate fallback
    if not bio_parts:
        all_divs = soup.find_all("div")
        for div in all_divs:
            if div.find_parent(["nav", "footer", "header"]):
                continue
            div_classes = " ".join(div.get("class", []))
            if re.search(r"nav|menu|footer|header|sidebar|cookie|consent", div_classes, re.IGNORECASE):
                continue
            paragraphs = div.find_all("p", recursive=False)
            if len(paragraphs) >= 2:
                total_text = sum(len(p.get_text(strip=True)) for p in paragraphs)
                if total_text > 150:
                    for p in paragraphs:
                        text = p.get_text(strip=True)
                        if text and len(text) > 20 and text not in bio_parts:
                            bio_parts.append(text)
                    if bio_parts:
                        break
    
    # Combine all bio parts
    if bio_parts:
        seen = set()
        unique_parts = []
        for part in bio_parts:
            if part not in seen:
                seen.add(part)
                unique_parts.append(part)
        
        full_bio = " ".join(unique_parts)
        
        if len(full_bio) > 3000:
            full_bio = full_bio[:3000] + "..."
        
        return full_bio
    
    return None


# ============================================================================
# PRACTICE AREA EXTRACTION
# ============================================================================

def validate_practice_area(text):
    """Validate and clean a practice area string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    if contains_noise(text):
        return None
    
    text = re.sub(r'^PRACTICE\s*AREAS?:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^AREAS?\s*OF\s*PRACTICE:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^SPECIALT(Y|IES):?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^EXPERTISE:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^FOCUS\s*AREAS?:?\s*', '', text, flags=re.IGNORECASE)
    text = text.strip()
    
    if not text:
        return None
    
    if is_concatenated_text(text):
        return None
    
    if len(text) > 200 or len(text) < 3:
        return None
    
    if text.lower() in [kw.lower() for kw in TITLE_KEYWORDS]:
        return None
    
    if text in KNOWN_CITIES:
        return None
    
    if re.search(EMAIL_PATTERN, text):
        return None
    if re.search(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', text):
        return None
    
    if text.lower() in ["highlight", "practice areas", "areas of practice"]:
        return None
    
    return text


def extract_practice_areas_from_list(soup):
    """Extract practice areas from list structures."""
    practice_areas = []
    
    # Look for sections with practice-related headers
    practice_headers = soup.find_all(["h2", "h3", "h4", "h5"], string=re.compile(
        r"(practice|specialt|expertise|focus|area)", re.IGNORECASE
    ))
    
    for header in practice_headers:
        next_elem = header.find_next_sibling()
        while next_elem:
            if next_elem.name in ["ul", "ol"]:
                for li in next_elem.find_all("li"):
                    text = li.get_text(strip=True)
                    if text and len(text) > 2 and len(text) < 100:
                        if not contains_noise(text):
                            practice_areas.append(text)
                break
            elif next_elem.name in ["h2", "h3", "h4", "h5"]:
                break
            next_elem = next_elem.find_next_sibling()
    
    # Also look for lists with practice-related classes
    list_patterns = [r"practice", r"specialty", r"expertise", r"focus", r"area"]
    for ul in soup.find_all(["ul", "ol"]):
        classes = " ".join(ul.get("class", [])).lower()
        if any(pattern in classes for pattern in list_patterns):
            for li in ul.find_all("li"):
                text = li.get_text(strip=True)
                if text and len(text) > 2 and len(text) < 100:
                    if not contains_noise(text) and text not in practice_areas:
                        practice_areas.append(text)
    
    return practice_areas


def extract_practice_area(soup):
    """Extract practice area from HTML."""
    
    # Strategy 1: Look for practice areas in list format
    list_areas = extract_practice_areas_from_list(soup)
    if list_areas:
        return ", ".join(list_areas[:5])
    
    # Strategy 2: Look for elements with practice-related classes
    practice_class_patterns = [
        r"practice[-_]?area", r"specialty", r"expertise", r"focus[-_]?area",
        r"department", r"group", r"sector", r"services",
    ]
    practice_elements = find_by_class_pattern(soup, practice_class_patterns)
    for elem in practice_elements:
        if elem.name in ["ul", "ol"]:
            continue
        text = elem.get_text(strip=True)
        validated = validate_practice_area(text)
        if validated:
            return validated
    
    # Strategy 3: Look for data-* attributes related to practice
    practice_data_patterns = [r"practice", r"specialty", r"expertise", r"focus", r"primary"]
    data_elements = find_by_data_attr_pattern(soup, practice_data_patterns)
    for elem in data_elements:
        text = elem.get_text(strip=True)
        validated = validate_practice_area(text)
        if validated:
            return validated
    
    # Strategy 4: Look for labels like "Practice Areas:" or "Expertise:"
    for elem in soup.find_all(["dt", "th", "label", "strong", "b", "h3", "h4"]):
        text = elem.get_text(strip=True).lower()
        if any(kw in text for kw in ["practice", "specialty", "expertise", "focus area"]):
            next_elem = elem.find_next_sibling()
            if next_elem:
                next_text = next_elem.get_text(strip=True)
                validated = validate_practice_area(next_text)
                if validated:
                    return validated
    
    # Strategy 5: Look for <small> tags with practice info
    for small in soup.find_all("small"):
        text = small.get_text(strip=True)
        if contains_noise(text):
            continue
        if len(text) > 3 and len(text) < 80:
            is_title = any(kw.lower() in text.lower() for kw in TITLE_KEYWORDS)
            if not is_title and not re.search(EMAIL_PATTERN, text):
                validated = validate_practice_area(text)
                if validated:
                    return validated
    
    # Strategy 6: Look for "Title - Practice Area" pattern
    position_class_patterns = [r"^position$"]
    position_elements = find_by_class_pattern(soup, position_class_patterns)
    for elem in position_elements:
        text = elem.get_text(strip=True)
        if " - " in text:
            parts = text.split(" - ", 1)
            if len(parts) > 1:
                practice = parts[1].strip()
                validated = validate_practice_area(practice)
                if validated:
                    return validated
        if " | " in text:
            parts = text.split(" | ", 1)
            if len(parts) > 1:
                practice = parts[1].strip()
                validated = validate_practice_area(practice)
                if validated:
                    return validated
    
    return None


# ============================================================================
# PROFILE URL EXTRACTION (Container Only)
# ============================================================================

def extract_profile_url(soup, base_url=None):
    """Extract the attorney's profile URL from the container."""
    
    profile_keywords = [
        "professional", "people", "attorney", "lawyer", "team", 
        "bio", "profile", "staff", "member", "partner", "associate",
        "our-team", "our-attorneys", "attorneys", "our-people",
        "person", "about", "meet"
    ]
    
    skip_keywords = [
        "mailto:", "tel:", "javascript:", "#", "vcard", "download",
        "linkedin", "twitter", "facebook", "instagram", "youtube",
        "search", "filter", "sort", "contact-", "office", "location"
    ]
    
    def finalize_url(url):
        if not url:
            return None
        
        url_lower = url.lower()
        if any(skip in url_lower for skip in skip_keywords):
            return None
        
        validated = validate_url(url)
        if not validated:
            return None
        if base_url and not validated.startswith(("http://", "https://")):
            validated = make_absolute_url(validated, base_url)
        return validated
    
    # Strategy 1: Look for links with aria-label containing "more about"
    for link in soup.find_all("a", href=True):
        aria_label = link.get("aria-label", "").lower()
        if "more about" in aria_label or "read more" in aria_label:
            result = finalize_url(link.get("href", ""))
            if result:
                return result
    
    # Strategy 2: Look for links with profile keywords in href
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        href_lower = href.lower()
        if any(kw in href_lower for kw in profile_keywords):
            result = finalize_url(href)
            if result:
                return result
    
    # Strategy 3: Look for links that are the container itself
    if soup.name == "a" and soup.get("href"):
        result = finalize_url(soup.get("href"))
        if result:
            return result
    
    # Strategy 4: Look for links wrapping images
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        if link.find("img"):
            result = finalize_url(href)
            if result:
                return result
    
    # Strategy 5: Look for card-layer-link class
    for link in soup.find_all("a", class_=re.compile(r"layer-link|card-link|profile-link", re.IGNORECASE)):
        href = link.get("href", "")
        result = finalize_url(href)
        if result:
            return result
    
    # Strategy 6: Return first valid non-utility link
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        if len(href) < 5 or href.startswith("?"):
            continue
        link_text = link.get_text(strip=True).lower()
        if any(skip in link_text for skip in ["email", "phone", "call", "contact", "vcard"]):
            continue
        result = finalize_url(href)
        if result:
            return result
    
    return None


# ============================================================================
# FILE PARSING
# ============================================================================

def parse_container_snippets(filepath="results/html_snippets.txt"):
    """Parse the html_snippets.txt file and extract containers by firm."""
    if not Path(filepath).exists():
        print(f"[WARN] Container file not found: {filepath}")
        return {}
    
    firms = {}
    current_firm = None
    current_name = None
    current_html = []
    
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Check for firm header: ===== domain HTML Snippets =====
        firm_match = re.match(r"^===== (.+?) HTML Snippets =====$", line.strip())
        if firm_match:
            if current_firm and current_name and current_html:
                if current_firm not in firms:
                    firms[current_firm] = []
                firms[current_firm].append({
                    "name": current_name,
                    "html": "".join(current_html)
                })
            
            current_firm = firm_match.group(1)
            current_name = None
            current_html = []
            i += 1
            continue
        
        # Check for name header: --- Name: XYZ ---
        name_match = re.match(r"^--- Name: (.+?) ---$", line.strip())
        if name_match:
            if current_firm and current_name and current_html:
                if current_firm not in firms:
                    firms[current_firm] = []
                firms[current_firm].append({
                    "name": current_name,
                    "html": "".join(current_html)
                })
            
            current_name = name_match.group(1)
            current_html = []
            i += 1
            continue
        
        # Check for end of snippet
        if line.strip() == "--- End of snippet ---":
            if current_firm and current_name and current_html:
                if current_firm not in firms:
                    firms[current_firm] = []
                firms[current_firm].append({
                    "name": current_name,
                    "html": "".join(current_html)
                })
            current_name = None
            current_html = []
            i += 1
            continue
        
        # Collect HTML lines
        if current_name:
            current_html.append(line)
        
        i += 1
    
    return firms


def parse_profile_snippets(filepath="results/profile_html_snippets.txt"):
    """Parse the profile HTML snippets file and return dict keyed by (name, firm)."""
    if not Path(filepath).exists():
        print(f"[WARN] Profile file not found: {filepath}")
        return {}
    
    profiles = {}
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Split by profile markers
    profile_parts = content.split("===PROFILE_START===")
    
    for profile in profile_parts:
        if "===PROFILE_END===" not in profile:
            continue
        
        profile = profile.split("===PROFILE_END===")[0]
        
        # Parse metadata
        lines = profile.strip().split("\n")
        name = None
        firm = None
        url = None
        html_start = 0
        
        for i, line in enumerate(lines):
            if line.startswith("Name: "):
                name = line[6:].strip()
            elif line.startswith("Firm: "):
                firm = line[6:].strip()
            elif line.startswith("URL: "):
                url = line[5:].strip()
            elif line == "---HTML---":
                html_start = i + 1
                break
        
        if html_start > 0 and name:
            html = "\n".join(lines[html_start:])
            # Create key from name (normalized)
            key = normalize_name(name)
            profiles[key] = {
                "name": name,
                "firm": firm,
                "url": url,
                "html": html,
            }
    
    return profiles


def normalize_name(name):
    """Normalize attorney name for matching."""
    if not name:
        return ""
    # Remove common suffixes and punctuation
    name = re.sub(r'\s+(Jr\.?|Sr\.?|III?|IV|V|Esq\.?|Ph\.?D\.?|J\.?D\.?|LL\.?M\.?)$', '', name, flags=re.IGNORECASE)
    # Remove commas and periods
    name = name.replace(",", "").replace(".", "")
    # Lowercase and normalize whitespace
    name = " ".join(name.lower().split())
    return name


# ============================================================================
# EXTRACTION FUNCTIONS
# ============================================================================

def extract_from_container(html, attorney_name=None, firm_url=None):
    """Extract details from an attorney container HTML."""
    if not html:
        return {}
    
    soup = BeautifulSoup(html, "html.parser")
    base_url = get_base_url(firm_url) if firm_url else None
    
    return {
        "email": extract_email(soup),
        "phone": extract_phone(soup),
        "title": extract_title(soup, attorney_name),
        "office": extract_office(soup),
        "practice_area": extract_practice_area(soup),
        "profile_url": extract_profile_url(soup, base_url),
    }


def extract_from_profile(html, attorney_name=None):
    """Extract details from a full profile page HTML (including bio)."""
    if not html:
        return {}
    
    soup = BeautifulSoup(html, "html.parser")
    
    return {
        "email": extract_email(soup),
        "phone": extract_phone(soup),
        "title": extract_title(soup, attorney_name),
        "office": extract_office(soup),
        "practice_area": extract_practice_area(soup),
        "bio": extract_bio(soup),
    }


def count_extracted_fields(details):
    """Count how many fields were successfully extracted (excluding profile_url and bio for threshold)."""
    count = 0
    # Core fields: email, phone, title, office, practice_area
    core_fields = ["email", "phone", "title", "office", "practice_area"]
    for field in core_fields:
        if details.get(field):
            count += 1
    return count


def merge_details(profile_details, container_details):
    """
    Merge details from profile and container extractions.
    Prefer profile details when available, fill gaps from container.
    """
    merged = {}
    
    # All possible fields
    all_fields = ["email", "phone", "title", "office", "practice_area", "bio", "profile_url"]
    
    for field in all_fields:
        # Get values from both sources
        profile_val = profile_details.get(field)
        container_val = container_details.get(field)
        
        # Use profile value if available, otherwise container
        if profile_val:
            merged[field] = profile_val
        elif container_val:
            merged[field] = container_val
        else:
            merged[field] = None
    
    return merged


# ============================================================================
# MAIN UNIFIED EXTRACTION
# ============================================================================

def process_attorney(attorney_name, firm, container_html, profile_data, firm_url=None):
    """
    Process a single attorney with unified extraction logic.
    
    Logic:
    1. Check if profile page data exists
    2. If profile exists: extract from profile (including bio)
    3. If profile extraction yields < 2 core fields OR no profile: also extract from container
    4. Merge results to maximize extracted fields
    """
    
    result = {
        "source": "none",
        "profile_extracted": False,
        "container_extracted": False,
        "details": {}
    }
    
    profile_details = {}
    container_details = {}
    
    # Check if we have profile data for this attorney
    normalized_name = normalize_name(attorney_name)
    has_profile = normalized_name in profile_data
    
    # Step 1: If profile exists, extract from it first
    if has_profile:
        profile_info = profile_data[normalized_name]
        profile_html = profile_info.get("html", "")
        profile_url = profile_info.get("url", "")
        
        if profile_html:
            profile_details = extract_from_profile(profile_html, attorney_name)
            profile_details["profile_url"] = profile_url  # Keep the original profile URL
            result["profile_extracted"] = True
            result["source"] = "profile"
    
    # Step 2: Count extracted fields from profile
    profile_field_count = count_extracted_fields(profile_details)
    
    # Step 3: Determine if we need container extraction
    # - If no profile exists, extract from container
    # - If profile exists but has < 2 fields, also extract from container for comparison
    need_container_extraction = not has_profile or profile_field_count < 2
    
    if need_container_extraction and container_html:
        container_details = extract_from_container(container_html, attorney_name, firm_url)
        result["container_extracted"] = True
        
        if not has_profile:
            result["source"] = "container"
    
    # Step 4: Merge results based on extraction outcomes
    if has_profile and need_container_extraction:
        # Both extractions performed - merge to get maximum fields
        result["details"] = merge_details(profile_details, container_details)
        container_field_count = count_extracted_fields(container_details)
        
        if container_field_count > profile_field_count:
            result["source"] = "merged (container dominant)"
        else:
            result["source"] = "merged (profile dominant)"
    elif has_profile:
        # Only profile extraction
        result["details"] = profile_details
    elif container_html:
        # Only container extraction
        result["details"] = container_details
    else:
        # No extraction possible
        result["details"] = {}
    
    return result


def main():
    print("=" * 70)
    print("UNIFIED ATTORNEY DETAILS EXTRACTOR")
    print("=" * 70)
    print("\nThis script combines profile page and container extraction")
    print("to maximize attorney details extraction.\n")
    
    # Input files
    container_file = "results/html_snippets.txt"
    profile_file = "results/profile_html_snippets.txt"
    
    # Check which input files exist
    container_exists = Path(container_file).exists()
    profile_exists = Path(profile_file).exists()
    
    if not container_exists and not profile_exists:
        print("[ERROR] No input files found!")
        print(f"  Expected: {container_file} or {profile_file}")
        return
    
    print(f"[INFO] Container file: {'Found' if container_exists else 'Not found'}")
    print(f"[INFO] Profile file: {'Found' if profile_exists else 'Not found'}")
    
    # Parse input files
    print("\n[INFO] Parsing input files...")
    
    container_data = parse_container_snippets(container_file) if container_exists else {}
    profile_data = parse_profile_snippets(profile_file) if profile_exists else {}
    
    total_containers = sum(len(attorneys) for attorneys in container_data.values())
    total_profiles = len(profile_data)
    
    print(f"[INFO] Loaded {total_containers} container snippets from {len(container_data)} firms")
    print(f"[INFO] Loaded {total_profiles} profile page snippets")
    
    # Statistics
    stats = {
        "total_processed": 0,
        "from_profile_only": 0,
        "from_container_only": 0,
        "merged": 0,
        "no_extraction": 0,
        "emails_found": 0,
        "phones_found": 0,
        "titles_found": 0,
        "offices_found": 0,
        "practice_areas_found": 0,
        "bios_found": 0,
        "profile_urls_found": 0,
    }
    
    results = []
    
    # Process each attorney from container data
    print("\n" + "=" * 70)
    print("[INFO] Processing attorneys...")
    print("=" * 70)
    
    for firm, attorneys in container_data.items():
        print(f"\n[FIRM] {firm} ({len(attorneys)} attorneys)")
        print("-" * 50)
        
        for attorney in attorneys:
            attorney_name = attorney.get("name", "Unknown")
            container_html = attorney.get("html", "")
            
            stats["total_processed"] += 1
            
            # Process attorney with unified logic
            extraction_result = process_attorney(
                attorney_name=attorney_name,
                firm=firm,
                container_html=container_html,
                profile_data=profile_data,
                firm_url=firm
            )
            
            details = extraction_result["details"]
            source = extraction_result["source"]
            
            # Update source statistics
            if source == "profile":
                stats["from_profile_only"] += 1
            elif source == "container":
                stats["from_container_only"] += 1
            elif "merged" in source:
                stats["merged"] += 1
            else:
                stats["no_extraction"] += 1
            
            # Build result row
            row = {
                "Firm": firm,
                "Name": attorney_name,
                "Source": source,
                "Profile URL": details.get("profile_url", ""),
                "Email": details.get("email", ""),
                "Phone": details.get("phone", ""),
                "Title": details.get("title", ""),
                "Office": details.get("office", ""),
                "Practice Area": details.get("practice_area", ""),
                "Bio": details.get("bio", ""),
            }
            results.append(row)
            
            # Update field statistics
            if details.get("email"):
                stats["emails_found"] += 1
            if details.get("phone"):
                stats["phones_found"] += 1
            if details.get("title"):
                stats["titles_found"] += 1
            if details.get("office"):
                stats["offices_found"] += 1
            if details.get("practice_area"):
                stats["practice_areas_found"] += 1
            if details.get("bio"):
                stats["bios_found"] += 1
            if details.get("profile_url"):
                stats["profile_urls_found"] += 1
            
            # Print status
            field_count = count_extracted_fields(details)
            has_bio = "✓" if details.get("bio") else "✗"
            
            if details.get("email"):
                print(f"  ✓ {attorney_name}: {details['email']} [Bio:{has_bio}] ({source})")
            else:
                print(f"  ✗ {attorney_name}: No email [Bio:{has_bio}] ({source})")
    
    # Process any profile-only attorneys (not in containers)
    processed_names = set()
    for firm, attorneys in container_data.items():
        for attorney in attorneys:
            processed_names.add(normalize_name(attorney.get("name", "")))
    
    profile_only_count = 0
    for key, profile_info in profile_data.items():
        if key not in processed_names:
            profile_only_count += 1
            attorney_name = profile_info.get("name", "Unknown")
            firm = profile_info.get("firm", "Unknown")
            profile_html = profile_info.get("html", "")
            profile_url = profile_info.get("url", "")
            
            stats["total_processed"] += 1
            
            # Extract from profile only
            details = extract_from_profile(profile_html, attorney_name)
            details["profile_url"] = profile_url
            
            stats["from_profile_only"] += 1
            
            # Build result row
            row = {
                "Firm": firm,
                "Name": attorney_name,
                "Source": "profile_only",
                "Profile URL": details.get("profile_url", ""),
                "Email": details.get("email", ""),
                "Phone": details.get("phone", ""),
                "Title": details.get("title", ""),
                "Office": details.get("office", ""),
                "Practice Area": details.get("practice_area", ""),
                "Bio": details.get("bio", ""),
            }
            results.append(row)
            
            # Update field statistics
            if details.get("email"):
                stats["emails_found"] += 1
            if details.get("phone"):
                stats["phones_found"] += 1
            if details.get("title"):
                stats["titles_found"] += 1
            if details.get("office"):
                stats["offices_found"] += 1
            if details.get("practice_area"):
                stats["practice_areas_found"] += 1
            if details.get("bio"):
                stats["bios_found"] += 1
            if details.get("profile_url"):
                stats["profile_urls_found"] += 1
    
    if profile_only_count > 0:
        print(f"\n[INFO] Processed {profile_only_count} profile-only attorneys")
    
    # Save results
    if not results:
        print("\n[WARN] No attorneys processed")
        return
    
    print("\n" + "=" * 70)
    print("[INFO] Saving results...")
    
    # Save to Excel
    df = pd.DataFrame(results)
    excel_file = "results/unified_extracted_details.xlsx"
    df.to_excel(excel_file, index=False)
    print(f"[INFO] Results saved to {excel_file}")
    
    # Save to text file
    txt_file = "results/unified_extracted_details.txt"
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write("UNIFIED ATTORNEY EXTRACTION RESULTS\n")
        f.write("=" * 70 + "\n\n")
        
        for row in results:
            f.write(f"Name: {row['Name']}\n")
            f.write(f"  Firm: {row['Firm']}\n")
            f.write(f"  Source: {row['Source']}\n")
            
            if row.get("Profile URL"):
                f.write(f"  Profile URL: {row['Profile URL']}\n")
            if row.get("Email"):
                f.write(f"  Email: {row['Email']}\n")
            if row.get("Phone"):
                f.write(f"  Phone: {row['Phone']}\n")
            if row.get("Title"):
                f.write(f"  Title: {row['Title']}\n")
            if row.get("Office"):
                f.write(f"  Office: {row['Office']}\n")
            if row.get("Practice Area"):
                f.write(f"  Practice Area: {row['Practice Area']}\n")
            if row.get("Bio"):
                bio = row['Bio']
                if len(bio) > 300:
                    bio = bio[:300] + "..."
                f.write(f"  Bio: {bio}\n")
            
            f.write("\n")
    
    print(f"[INFO] Results saved to {txt_file}")
    
    # Print summary
    print("\n" + "=" * 70)
    print("EXTRACTION SUMMARY")
    print("=" * 70)
    total = stats["total_processed"]
    print(f"\nSource Breakdown:")
    print(f"  Total Processed:      {total}")
    print(f"  From Profile Only:    {stats['from_profile_only']} ({100*stats['from_profile_only']//max(1,total)}%)")
    print(f"  From Container Only:  {stats['from_container_only']} ({100*stats['from_container_only']//max(1,total)}%)")
    print(f"  Merged (Both):        {stats['merged']} ({100*stats['merged']//max(1,total)}%)")
    print(f"  No Extraction:        {stats['no_extraction']} ({100*stats['no_extraction']//max(1,total)}%)")
    
    print(f"\nField Extraction Rates:")
    print(f"  Emails Found:         {stats['emails_found']} ({100*stats['emails_found']//max(1,total)}%)")
    print(f"  Phones Found:         {stats['phones_found']} ({100*stats['phones_found']//max(1,total)}%)")
    print(f"  Titles Found:         {stats['titles_found']} ({100*stats['titles_found']//max(1,total)}%)")
    print(f"  Offices Found:        {stats['offices_found']} ({100*stats['offices_found']//max(1,total)}%)")
    print(f"  Practice Areas:       {stats['practice_areas_found']} ({100*stats['practice_areas_found']//max(1,total)}%)")
    print(f"  Bios Found:           {stats['bios_found']} ({100*stats['bios_found']//max(1,total)}%)")
    print(f"  Profile URLs:         {stats['profile_urls_found']} ({100*stats['profile_urls_found']//max(1,total)}%)")
    print("=" * 70)


if __name__ == "__main__":
    main()
