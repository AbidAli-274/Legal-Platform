import hashlib
import re
from urllib.parse import urlparse

_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")


def normalize_domain(value):
    """Return a bare, lowercase host for a URL or domain.

    ``"HTTPS://www.Example.com/careers"`` and ``"example.com"`` both normalise
    to a form where scheme, path, port and a leading ``www.`` are removed.
    """
    value = (value or "").strip()
    if not value:
        return ""
    if not _SCHEME.match(value):
        value = "//" + value
    host = urlparse(value).hostname or ""
    host = host.lower()
    return host[4:] if host.startswith("www.") else host


def content_hash(text):
    """Stable SHA-256 hex digest of whitespace-normalised text."""
    normalised = " ".join((text or "").split())
    return hashlib.sha256(normalised.encode("utf-8")).hexdigest()
