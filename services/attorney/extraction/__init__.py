"""
Rule-based attorney extraction and profile fetch helpers.
Used by Stage 2 (profile fetch) and Stage 3 (unified extraction).
"""
from .extractors import (
    get_base_url,
    make_absolute_url,
    extract_profile_url,
    extract_from_container,
    extract_from_profile,
    normalize_name,
    merge_details,
    count_extracted_fields,
    process_attorney,
    extract_name_from_container,
)
from .profile_fetcher import fetch_page_html, extract_main_body

__all__ = [
    "get_base_url",
    "make_absolute_url",
    "extract_profile_url",
    "extract_from_container",
    "extract_from_profile",
    "normalize_name",
    "merge_details",
    "count_extracted_fields",
    "process_attorney",
    "extract_name_from_container",
    "fetch_page_html",
    "extract_main_body",
]
