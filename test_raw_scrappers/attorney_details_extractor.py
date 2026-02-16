"""
Container Details Extractor
Parses html_snippets.txt to extract attorney details (emails, phones, titles, offices)
from the saved HTML containers.

This is a general-purpose extractor that works with HTML containers from any law firm website.
It uses multiple extraction strategies and patterns to maximize coverage.
"""

import re
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urlparse, urljoin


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
# REGEX PATTERNS - General patterns that work across different websites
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

# ============================================================================
# NOISE PATTERNS - Text to filter out from extracted data
# ============================================================================

# Patterns that indicate UI/navigation text (not actual data)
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
# FILE PARSING
# ============================================================================

def parse_html_snippets(filepath="results/html_snippets.txt"):
    """Parse the html_snippets.txt file and extract containers by firm."""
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
            # Save previous container if exists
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
            # Save previous container if exists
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


# ============================================================================
# GENERAL EXTRACTION HELPERS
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
    """
    Detect if text appears to be multiple items concatenated without spaces.
    E.g., "Kit AdderholtAttorneyKansas City, MO" or "Trusts & EstatesLitigation"
    """
    if not text:
        return False
    
    # Check for lowercase immediately followed by uppercase (missing space)
    # This catches things like "AdderholtAttorney" or "EstatesLitigation"
    if re.search(r'[a-z][A-Z]', text):
        # Count occurrences - multiple suggests concatenation issue
        matches = re.findall(r'[a-z][A-Z]', text)
        if len(matches) >= 2:
            return True
    
    return False


def validate_url(url):
    """
    Validate if a URL is a proper profile link.
    Returns cleaned URL or None if invalid.
    """
    if not url:
        return None
    
    url = url.strip()
    
    # Check for invalid patterns
    for pattern in INVALID_URL_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            return None
    
    # Must start with http, https, or /
    if not re.match(r'^(https?://|/)', url):
        # Check if it looks like a relative path (e.g., "professionals/john-doe")
        if re.match(r'^[a-zA-Z0-9][\w\-/]+$', url) and '/' in url:
            return url
        # Single path segment with hyphens might be valid (e.g., "professionals-JohnDoe")
        if re.match(r'^[\w]+-[\w\-]+$', url):
            return url
        return None
    
    # Check URL doesn't have too many query params (likely a search/filter page)
    if url.count('?') > 0:
        query_part = url.split('?')[1] if '?' in url else ''
        # If query has search/filter indicators, reject
        if any(ind in query_part.lower() for ind in ['search', 'filter', 'sort', 'page=', 'letter=']):
            return None
    
    return url


def extract_clean_value(text, field_type="generic"):
    """
    Extract and clean a value, removing noise and validating format.
    """
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    # Check for noise patterns
    if contains_noise(text):
        return None
    
    # Check for badly concatenated text
    if is_concatenated_text(text):
        return None
    
    # Field-specific length checks
    if field_type == "title":
        # Titles should be reasonably short
        if len(text) > 80:
            return None
        # Should contain at least one title keyword
        if not any(kw.lower() in text.lower() for kw in TITLE_KEYWORDS):
            return None
    
    elif field_type == "office":
        # Offices should be short
        if len(text) > 60:
            return None
    
    elif field_type == "practice_area":
        # Practice areas can be longer but not too long
        if len(text) > 150:
            return None
    
    return text


# ============================================================================
# EMAIL EXTRACTION - Multiple strategies
# ============================================================================

def extract_email(soup):
    """Extract email from a container using multiple strategies."""
    
    # Strategy 1: Look for mailto: links (most reliable)
    mailto_links = soup.find_all("a", href=re.compile(r"^mailto:", re.IGNORECASE))
    for link in mailto_links:
        href = link.get("href", "")
        match = re.search(EMAIL_PATTERN, href)
        if match:
            return match.group(0).lower()
    
    # Strategy 2: Look for buttons/links with "email" text that might trigger mailto
    for elem in soup.find_all(["button", "a"]):
        text = elem.get_text(strip=True).lower()
        if "email" in text and ("me" in text or "contact" in text):
            # Check if it has an aria-label with email info
            aria_label = elem.get("aria-label", "")
            if aria_label:
                match = re.search(EMAIL_PATTERN, aria_label)
                if match:
                    return match.group(0).lower()
    
    # Strategy 3: Look for elements with email-related classes or data attributes
    email_class_patterns = [r"email", r"mail", r"e-mail", r"contact.*email"]
    email_elements = find_by_class_pattern(soup, email_class_patterns)
    for elem in email_elements:
        text = elem.get_text(strip=True)
        match = re.search(EMAIL_PATTERN, text)
        if match:
            return match.group(0).lower()
    
    # Strategy 4: Look for wpgb-block elements with mailto links (WP Grid Builder)
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        for link in block.find_all("a", href=re.compile(r"^mailto:", re.IGNORECASE)):
            href = link.get("href", "")
            match = re.search(EMAIL_PATTERN, href)
            if match:
                return match.group(0).lower()
    
    # Strategy 5: Look for data-* attributes related to email
    email_data_patterns = [r"email", r"mail", r"contact"]
    data_elements = find_by_data_attr_pattern(soup, email_data_patterns)
    for elem in data_elements:
        text = elem.get_text(strip=True)
        match = re.search(EMAIL_PATTERN, text)
        if match:
            return match.group(0).lower()
    
    # Strategy 6: Look in <a> tags with email-like text
    for link in soup.find_all("a"):
        text = link.get_text(strip=True)
        if re.match(EMAIL_PATTERN, text):
            return text.lower()
    
    # Strategy 7: Search all text content (fallback)
    full_text = soup.get_text()
    matches = re.findall(EMAIL_PATTERN, full_text)
    if matches:
        # Return first valid-looking email (avoid tracking/generic emails)
        for email in matches:
            email = email.lower()
            # Skip common non-personal emails
            skip_patterns = [r"info@", r"contact@", r"admin@", r"support@", r"noreply@"]
            if not any(re.match(p, email) for p in skip_patterns):
                return email
        # If all are generic, return the first one
        return matches[0].lower()
    
    return None


# ============================================================================
# PHONE EXTRACTION - Multiple strategies
# ============================================================================

def extract_phone(soup):
    """Extract phone number from a container using multiple strategies."""
    
    # Strategy 1: Look for tel: links (most reliable)
    tel_links = soup.find_all("a", href=re.compile(r"^tel:", re.IGNORECASE))
    for link in tel_links:
        href = link.get("href", "")
        # Clean tel: prefix and return
        phone = re.sub(r"^tel:", "", href, flags=re.IGNORECASE)
        phone = re.sub(r"[^\d+.\-\s()]", "", phone).strip()
        # Count actual digits (not formatting chars)
        digit_count = len(re.sub(r"\D", "", phone))
        if digit_count >= 7:  # Allow shorter numbers (7+ digits)
            # Prefer the link text if it's nicely formatted
            link_text = link.get_text(strip=True)
            if link_text:
                link_digits = len(re.sub(r"\D", "", link_text))
                if link_digits >= 7:
                    return link_text
            return phone
    
    # Strategy 2: Look for elements with phone-related classes
    phone_class_patterns = [r"phone", r"tel", r"number", r"dial", r"mobile", r"cell", r"contact.*phone"]
    phone_elements = find_by_class_pattern(soup, phone_class_patterns)
    for elem in phone_elements:
        text = elem.get_text(strip=True)
        for pattern in PHONE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
    
    # Strategy 3: Look for wpgb-block elements with phone numbers (WP Grid Builder)
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        text = block.get_text(strip=True)
        for pattern in PHONE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
    
    # Strategy 4: Look for data-* attributes related to phone
    phone_data_patterns = [r"phone", r"tel", r"dial", r"number", r"mobile"]
    data_elements = find_by_data_attr_pattern(soup, phone_data_patterns)
    for elem in data_elements:
        text = elem.get_text(strip=True)
        for pattern in PHONE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
    
    # Strategy 5: Search all text content
    full_text = soup.get_text()
    for pattern in PHONE_PATTERNS:
        match = re.search(pattern, full_text)
        if match:
            phone = match.group(0).strip()
            # Validate it looks like a phone (has enough digits - 7+ for local, 10+ for full)
            digits = re.sub(r"\D", "", phone)
            if len(digits) >= 7:
                return phone
    
    return None


# ============================================================================
# TITLE/POSITION EXTRACTION - Multiple strategies
# ============================================================================

def validate_title(text, attorney_name=None):
    """Validate and clean a title string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    # Check for noise patterns
    if contains_noise(text):
        return None
    
    # Remove attorney name if it's concatenated with the title
    # Example: "Michael B. KivortOf Counsel" -> "Of Counsel"
    if attorney_name:
        # Try to remove the name from the beginning
        name_parts = attorney_name.replace(",", "").replace(".", "").split()
        for part in name_parts:
            if len(part) > 2:  # Skip initials
                # Check if name part is at the start followed by a title keyword
                for kw in TITLE_KEYWORDS:
                    # Pattern: NamePartTitleKeyword (no space between)
                    pattern = rf"^.*{re.escape(part)}({re.escape(kw)})"
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        # Extract just the title keyword
                        text = match.group(1)
                        break
        
        # Also try direct name removal if name appears at start
        if text.startswith(attorney_name):
            text = text[len(attorney_name):].strip()
        
        # Try removing partial name matches at start
        for part in name_parts:
            if len(part) > 2 and text.lower().startswith(part.lower()):
                # Find where a title keyword starts
                for kw in TITLE_KEYWORDS:
                    idx = text.lower().find(kw.lower())
                    if idx > 0:
                        text = text[idx:].strip()
                        break
                break
    
    # Check for concatenated text (like "Kit AdderholtAttorneyKansas City")
    if is_concatenated_text(text):
        # Try to extract just the title keyword
        for kw in TITLE_KEYWORDS:
            if kw.lower() in text.lower():
                # Find the keyword and check if it's at a reasonable position
                match = re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE)
                if match:
                    text = kw
                    break
        else:
            return None
    
    text = clean_text(text)
    if not text:
        return None
    
    # Title should be reasonably short
    if len(text) > 60:
        return None
    
    # Must contain a title keyword
    has_keyword = any(
        re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE) 
        for kw in TITLE_KEYWORDS
    )
    if not has_keyword:
        return None
    
    # Extract just the title part if there's extra info
    if " - " in text:
        text = text.split(" - ")[0].strip()
    if " | " in text:
        text = text.split(" | ")[0].strip()
    
    return text


def extract_title(soup, attorney_name=None):
    """Extract job title/position from a container using multiple strategies."""
    
    # Strategy 1: Look for elements with title/position-related classes
    title_class_patterns = [
        r"^position$", r"^role$", r"^level$", r"^designation$",
        r"job[-_]?title", r"employee[-_]?title", r"professional[-_]?title"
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
    
    # Strategy 3: Look for <small> tags with title (common pattern)
    for small in soup.find_all("small"):
        text = small.get_text(strip=True)
        # Check if it's uppercase (often used for titles)
        if text.isupper() or any(kw.lower() in text.lower() for kw in TITLE_KEYWORDS):
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    # Strategy 4: Look for wpgb-block elements (WP Grid Builder pattern)
    for block in soup.find_all(class_=re.compile(r"wpgb-block", re.IGNORECASE)):
        text = block.get_text(strip=True)
        if len(text) < 40:
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    # Strategy 5: Look for <p>, <span>, <div> with title keywords (direct match only)
    for tag in soup.find_all(["p", "span", "div", "dd"]):
        text = tag.get_text(strip=True)
        # Only consider short text that's likely just a title
        if len(text) < 50:
            validated = validate_title(text, attorney_name)
            if validated:
                return validated
    
    return None


# ============================================================================
# OFFICE/LOCATION EXTRACTION - Multiple strategies
# ============================================================================

def validate_office(text):
    """Validate and clean an office/location string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    # Check for noise patterns
    if contains_noise(text):
        return None
    
    # Check for concatenated text
    if is_concatenated_text(text):
        return None
    
    # Office should be short
    if len(text) > 50:
        return None
    
    # Should not contain email
    if re.search(EMAIL_PATTERN, text):
        return None
    
    # Should contain a known city or look like a location
    has_city = any(city.lower() in text.lower() for city in KNOWN_CITIES)
    # Also accept state abbreviations like "MO", "CA", "NY"
    has_state = re.search(r'\b[A-Z]{2}\b', text) is not None
    
    if not (has_city or has_state):
        return None
    
    return text


def extract_office(soup):
    """Extract office/location from a container using multiple strategies."""
    
    # Strategy 1: Look for elements with office/location-related classes
    office_class_patterns = [
        r"^office$", r"^location$", r"^city$", r"^address$", r"^region$"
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
    
    # Strategy 3: Look for links to office/location pages
    for link in soup.find_all("a", href=True):
        href = link.get("href", "").lower()
        if any(kw in href for kw in ["office", "location", "contact-"]):
            text = link.get_text(strip=True)
            if text and len(text) < 40:
                validated = validate_office(text)
                if validated:
                    return validated
    
    # Strategy 4: Look for <p> tags with known city names (short text only)
    for p in soup.find_all(["p", "span", "div"]):
        text = p.get_text(strip=True)
        # Only consider short text that might be a location
        if len(text) < 40 and len(text) > 2:
            # Check if the entire text is a known city
            for city in KNOWN_CITIES:
                if text.lower() == city.lower() or text.lower().startswith(city.lower() + ","):
                    return text
    
    # Strategy 5: Look for tel: links and extract nearby location text
    for tel_link in soup.find_all("a", href=re.compile(r"^tel:", re.IGNORECASE)):
        # Check sibling or parent elements for location
        parent = tel_link.parent
        if parent:
            for sibling in parent.find_all(["p", "span", "div"]):
                text = sibling.get_text(strip=True)
                if len(text) < 40:
                    validated = validate_office(text)
                    if validated:
                        return validated
    
    # Strategy 6: Search for known cities in text (fallback)
    full_text = soup.get_text()
    for city in KNOWN_CITIES:
        # Look for city with optional state/area
        pattern = rf"\b{re.escape(city)}\b(?:,?\s*[A-Z]{{2}})?"
        match = re.search(pattern, full_text)
        if match:
            result = match.group(0).strip()
            if not contains_noise(result):
                return result
    
    return None


# ============================================================================
# PRACTICE AREA EXTRACTION - Multiple strategies
# ============================================================================

def validate_practice_area(text):
    """Validate and clean a practice area string."""
    if not text:
        return None
    
    text = clean_text(text)
    if not text:
        return None
    
    # Check for noise patterns
    if contains_noise(text):
        return None
    
    # Remove common prefixes like "PRACTICE AREAS" or "Practice Areas:"
    text = re.sub(r'^PRACTICE\s*AREAS?:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^AREAS?\s*OF\s*PRACTICE:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^SPECIALT(Y|IES):?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^EXPERTISE:?\s*', '', text, flags=re.IGNORECASE)
    text = text.strip()
    
    if not text:
        return None
    
    # Check for concatenated text - but try to fix it first
    if is_concatenated_text(text):
        return None
    
    # Practice area should be reasonable length
    if len(text) > 150 or len(text) < 3:
        return None
    
    # Should not be just a title keyword
    if text.lower() in [kw.lower() for kw in TITLE_KEYWORDS]:
        return None
    
    # Should not be a city
    if text in KNOWN_CITIES:
        return None
    
    # Should not contain email or phone patterns
    if re.search(EMAIL_PATTERN, text):
        return None
    if re.search(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', text):
        return None
    
    # Should not be just "highlight" or similar UI text
    if text.lower() in ["highlight", "practice areas", "areas of practice"]:
        return None
    
    return text


def extract_practice_areas_from_list(soup):
    """Extract practice areas from <ul>/<ol> list structures."""
    practice_areas = []
    
    # Look for lists with practice-related classes
    list_patterns = [r"practice", r"specialty", r"expertise", r"focus", r"area"]
    
    for ul in soup.find_all(["ul", "ol"]):
        classes = " ".join(ul.get("class", [])).lower()
        if any(pattern in classes for pattern in list_patterns):
            # Found a practice areas list
            for li in ul.find_all("li"):
                text = li.get_text(strip=True)
                # Skip empty items, headers, and highlights
                if not text or text.lower() in ["practice areas", "highlight", ""]:
                    continue
                # Skip if it's too short or too long
                if len(text) < 3 or len(text) > 100:
                    continue
                # Skip noise
                if contains_noise(text):
                    continue
                practice_areas.append(text)
    
    return practice_areas


def extract_practice_area(soup):
    """Extract practice area from a container using multiple strategies."""
    
    # Strategy 1: Look for practice areas in list format (ul/ol with li items)
    list_areas = extract_practice_areas_from_list(soup)
    if list_areas:
        # Return as comma-separated string, limit to first 3-4 for readability
        return ", ".join(list_areas[:4])
    
    # Strategy 2: Look for elements with practice-related classes (excluding lists)
    practice_class_patterns = [
        r"practice[-_]?area", r"specialty", r"expertise", r"focus[-_]?area",
        r"department", r"group", r"sector"
    ]
    practice_elements = find_by_class_pattern(soup, practice_class_patterns)
    for elem in practice_elements:
        # Skip if it's a list container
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
    
    # Strategy 4: Look for <small> tags with practice info (common pattern)
    for small in soup.find_all("small"):
        text = small.get_text(strip=True)
        # Skip noise like "(Tap to view profile)"
        if contains_noise(text):
            continue
        # Check if it looks like a practice area (not a name, not a title)
        if len(text) > 3 and len(text) < 80:
            # Should not be a title
            is_title = any(kw.lower() in text.lower() for kw in TITLE_KEYWORDS)
            if not is_title and not re.search(EMAIL_PATTERN, text):
                validated = validate_practice_area(text)
                if validated:
                    return validated
    
    # Strategy 5: Look for "Title - Practice Area" pattern in position divs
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
# PROFILE URL EXTRACTION
# ============================================================================

def extract_profile_url(soup, base_url=None):
    """Extract the attorney's profile URL from the container."""
    
    # Profile URL keywords - these indicate a valid profile link
    profile_keywords = [
        "professional", "people", "attorney", "lawyer", "team", 
        "bio", "profile", "staff", "member", "partner", "associate",
        "our-team", "our-attorneys", "attorneys", "our-people",
        "person", "about", "meet"
    ]
    
    # Keywords that indicate NOT a profile link
    skip_keywords = [
        "mailto:", "tel:", "javascript:", "#", "vcard", "download",
        "linkedin", "twitter", "facebook", "instagram", "youtube",
        "search", "filter", "sort", "contact-", "office", "location"
    ]
    
    def finalize_url(url):
        """Make URL absolute and validate."""
        if not url:
            return None
        
        # Skip non-profile links
        url_lower = url.lower()
        if any(skip in url_lower for skip in skip_keywords):
            return None
        
        validated = validate_url(url)
        if not validated:
            return None
        # Make absolute if we have a base URL
        if base_url and not validated.startswith(("http://", "https://")):
            validated = make_absolute_url(validated, base_url)
        return validated
    
    # Strategy 1: Look for links with aria-label containing "more about" or "read more"
    for link in soup.find_all("a", href=True):
        aria_label = link.get("aria-label", "").lower()
        if "more about" in aria_label or "read more" in aria_label:
            result = finalize_url(link.get("href", ""))
            if result:
                return result
    
    # Strategy 2: Look for links with profile keywords in href
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        
        # Check if it contains profile keywords
        href_lower = href.lower()
        if any(kw in href_lower for kw in profile_keywords):
            result = finalize_url(href)
            if result:
                return result
    
    # Strategy 3: Look for links that are the container itself (a tag wrapping entire card)
    if soup.name == "a" and soup.get("href"):
        result = finalize_url(soup.get("href"))
        if result:
            return result
    
    # Strategy 4: Look for links wrapping images (photo links often go to profile)
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        # Check if link contains an image
        if link.find("img"):
            result = finalize_url(href)
            if result:
                return result
    
    # Strategy 5: Look for card-layer-link class (common in card layouts)
    for link in soup.find_all("a", class_=re.compile(r"layer-link|card-link|profile-link", re.IGNORECASE)):
        href = link.get("href", "")
        result = finalize_url(href)
        if result:
            return result
    
    # Strategy 6: Return first valid non-utility link that looks like a profile
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        # Skip very short hrefs or query-only hrefs
        if len(href) < 5 or href.startswith("?"):
            continue
        # Skip links that are just text like "Email me" or phone links
        link_text = link.get_text(strip=True).lower()
        if any(skip in link_text for skip in ["email", "phone", "call", "contact", "vcard"]):
            continue
        result = finalize_url(href)
        if result:
            return result
    
    return None


# ============================================================================
# MAIN EXTRACTION FUNCTION
# ============================================================================

def extract_details_from_container(html, attorney_name=None, firm_url=None):
    """Extract all details from a single HTML container."""
    soup = BeautifulSoup(html, "html.parser")
    
    # Get base URL for making absolute URLs
    base_url = get_base_url(firm_url) if firm_url else None
    
    return {
        "email": extract_email(soup),
        "phone": extract_phone(soup),
        "title": extract_title(soup, attorney_name),
        "office": extract_office(soup),
        "practice_area": extract_practice_area(soup),
        "profile_url": extract_profile_url(soup, base_url),
    }


def save_results_txt(firms_data, output_file="results/extracted_details.txt"):
    """Save extracted details to a text file."""
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("ATTORNEY DETAILS EXTRACTION RESULTS\n")
        f.write("=" * 60 + "\n\n")
        
        for firm, attorneys in firms_data.items():
            f.write(f"\n{'='*60}\n")
            f.write(f"FIRM: {firm}\n")
            f.write(f"Total Attorneys: {len(attorneys)}\n")
            f.write(f"{'='*60}\n\n")
            
            for attorney in attorneys:
                f.write(f"Name: {attorney['name']}\n")
                details = attorney.get("details", {})
                
                if details.get("email"):
                    f.write(f"  Email: {details['email']}\n")
                if details.get("phone"):
                    f.write(f"  Phone: {details['phone']}\n")
                if details.get("title"):
                    f.write(f"  Title: {details['title']}\n")
                if details.get("office"):
                    f.write(f"  Office: {details['office']}\n")
                if details.get("practice_area"):
                    f.write(f"  Practice Area: {details['practice_area']}\n")
                if details.get("profile_url"):
                    f.write(f"  Profile URL: {details['profile_url']}\n")
                
                f.write("\n")
    
    print(f"[INFO] Results saved to {output_file}")


def save_results_excel(firms_data, output_file="results/extracted_details.xlsx"):
    """Save extracted details to an Excel file."""
    import pandas as pd
    
    rows = []
    for firm, attorneys in firms_data.items():
        for attorney in attorneys:
            details = attorney.get("details", {})
            rows.append({
                "Firm": firm,
                "Name": attorney["name"],
                "Email": details.get("email", ""),
                "Phone": details.get("phone", ""),
                "Title": details.get("title", ""),
                "Office": details.get("office", ""),
                "Practice Area": details.get("practice_area", ""),
                "Profile URL": details.get("profile_url", ""),
            })
    
    df = pd.DataFrame(rows)
    df.to_excel(output_file, index=False)
    print(f"[INFO] Results saved to {output_file}")


def save_emails_only(firms_data, output_file="results/emails_only.txt"):
    """Save just the emails for quick reference."""
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("EXTRACTED EMAIL ADDRESSES\n")
        f.write("=" * 40 + "\n\n")
        
        for firm, attorneys in firms_data.items():
            f.write(f"\n--- {firm} ---\n")
            for attorney in attorneys:
                email = attorney.get("details", {}).get("email")
                if email:
                    f.write(f"{attorney['name']}: {email}\n")
        
    print(f"[INFO] Emails saved to {output_file}")


def main():
    print("[INFO] Parsing html_snippets.txt...")
    print("=" * 60)
    
    firms = parse_html_snippets("results/html_snippets.txt")
    
    if not firms:
        print("[WARN] No firms found in html_snippets.txt")
        return
    
    print(f"[INFO] Found {len(firms)} firms with containers\n")
    
    # Statistics tracking
    stats = {
        "total_attorneys": 0,
        "emails_found": 0,
        "phones_found": 0,
        "titles_found": 0,
        "offices_found": 0,
        "practice_areas_found": 0,
        "profile_urls_found": 0,
    }
    
    # Extract details from each container
    for firm, attorneys in firms.items():
        print(f"\n[FIRM] {firm} ({len(attorneys)} attorneys)")
        print("-" * 40)
        
        firm_emails = 0
        for attorney in attorneys:
            # Pass attorney name and firm URL for better extraction
            details = extract_details_from_container(
                attorney["html"],
                attorney_name=attorney.get("name"),
                firm_url=firm
            )
            attorney["details"] = details
            
            # Update stats
            stats["total_attorneys"] += 1
            if details.get("email"):
                stats["emails_found"] += 1
                firm_emails += 1
            if details.get("phone"):
                stats["phones_found"] += 1
            if details.get("title"):
                stats["titles_found"] += 1
            if details.get("office"):
                stats["offices_found"] += 1
            if details.get("practice_area"):
                stats["practice_areas_found"] += 1
            if details.get("profile_url"):
                stats["profile_urls_found"] += 1
            
            # Print extracted details for verification
            if details.get("email"):
                print(f"  ✓ {attorney['name']}: {details['email']}")
            else:
                print(f"  ✗ {attorney['name']}: No email found")
        
        print(f"  [Firm Total] {firm_emails}/{len(attorneys)} emails extracted")
    
    # Save results
    print("\n" + "=" * 60)
    print("[INFO] Saving results...")
    save_results_txt(firms)
    save_results_excel(firms)
    save_emails_only(firms)
    
    # Summary
    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)
    print(f"  Total Firms:        {len(firms)}")
    print(f"  Total Attorneys:    {stats['total_attorneys']}")
    print(f"  Emails Found:       {stats['emails_found']} ({100*stats['emails_found']//max(1,stats['total_attorneys'])}%)")
    print(f"  Phones Found:       {stats['phones_found']} ({100*stats['phones_found']//max(1,stats['total_attorneys'])}%)")
    print(f"  Titles Found:       {stats['titles_found']} ({100*stats['titles_found']//max(1,stats['total_attorneys'])}%)")
    print(f"  Offices Found:      {stats['offices_found']} ({100*stats['offices_found']//max(1,stats['total_attorneys'])}%)")
    print(f"  Practice Areas:     {stats['practice_areas_found']} ({100*stats['practice_areas_found']//max(1,stats['total_attorneys'])}%)")
    print(f"  Profile URLs:       {stats['profile_urls_found']} ({100*stats['profile_urls_found']//max(1,stats['total_attorneys'])}%)")
    print("=" * 60)


if __name__ == "__main__":
    main()

