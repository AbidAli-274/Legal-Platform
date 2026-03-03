"""
Rule-based attorney extraction (container + profile).
Reuses logic from test_raw_scrappers.unified_attorney_extractor.
"""
from bs4 import BeautifulSoup

# Reuse extraction logic from raw script
from test_raw_scrappers.unified_attorney_extractor import (
    get_base_url,
    make_absolute_url,
    extract_profile_url as _extract_profile_url_from_soup,
    extract_from_container,
    extract_from_profile,
    normalize_name,
    merge_details,
    count_extracted_fields,
    process_attorney,
)


def extract_profile_url(soup, base_url=None):
    """Extract the attorney's profile URL from a container soup. Re-export."""
    return _extract_profile_url_from_soup(soup, base_url)


def extract_name_from_container(html):
    """
    Extract attorney name from container HTML when extracted_name is not set.
    Uses first h1-h6 text that passes name validation (reg_ex + nameparser).
    """
    if not html:
        return None
    try:
        from reg_ex import is_potential_name
        from nameparser import HumanName
    except ImportError:
        return None
    soup = BeautifulSoup(html, "html.parser")
    for tag_name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
        tag = soup.find(tag_name)
        if tag:
            name = tag.get_text(strip=True)
            if not name or len(name) > 80:
                continue
            if not is_potential_name(name):
                continue
            hn = HumanName(name)
            if hn.first and hn.last:
                return name
    return None
