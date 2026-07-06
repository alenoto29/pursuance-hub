"""Helper condivisi per la pipeline di mappatura IA fornitori."""
import json
from urllib.parse import urlsplit, urlunsplit

PAPERNEST_HOST = "www.papernest.it"


def is_internal(url):
    """True se l'URL e' una pagina interna di papernest.it (no fragment-only, no esterni)."""
    if not url or url.startswith("#") or url.startswith("mailto:") or url.startswith("tel:"):
        return False
    parts = urlsplit(url)
    if parts.scheme == "" and parts.netloc:  # protocol-relative URL
        return parts.netloc.lower() in ("papernest.it", "www.papernest.it")
    if parts.scheme not in ("http", "https"):
        return False
    host = parts.netloc.lower()
    return host in ("papernest.it", "www.papernest.it")


def normalize_url(url):
    """Normalizza un URL papernest: https, host www, trailing slash, no query, no fragment."""
    parts = urlsplit(url.strip())
    path = parts.path
    if not path:
        path = "/"
    if not path.endswith("/"):
        path += "/"
    return urlunsplit(("https", PAPERNEST_HOST, path, "", ""))


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
