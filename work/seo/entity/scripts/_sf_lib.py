"""Shared utilities for Screaming Frog import pipeline."""
import re
from urllib.parse import urlparse, urlunparse

_EXT_RE = re.compile(r'\.[a-zA-Z0-9]{1,5}$')


def canonicalize(url: str) -> str:
    if not url:
        return url
    url = url.strip()
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path
    # Strip fragment and query
    # Ensure trailing slash if path non-empty and no file extension
    if path and not _EXT_RE.search(path.split('/')[-1]):
        if not path.endswith('/'):
            path = path + '/'
    return urlunparse((scheme, netloc, path, '', '', ''))


def is_papernest(url: str) -> bool:
    return url.startswith('https://www.papernest.it/')


def parse_bool(s: str):
    if not s:
        return None
    return 1 if s.strip().upper() == 'TRUE' else 0


def parse_int(s: str):
    if not s or not s.strip():
        return None
    try:
        return int(s.strip())
    except ValueError:
        return None
