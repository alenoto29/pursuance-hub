#!/usr/bin/env python3
"""URL normalization contract shared by all ingest scripts.

normalize(url) -> path-only key used to join content/GSC/SF/linking data:
  lowercase, strip scheme+host, strip query/fragment, strip trailing slash
  (root stays '/').
"""

from urllib.parse import urlsplit


def normalize(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    parts = urlsplit(url)
    path = parts.path or "/"
    path = path.lower()
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    if not path.startswith("/"):
        path = "/" + path
    return path


if __name__ == "__main__":
    cases = [
        ("https://www.papernest.it/Offerte-Luce/?utm=x", "/offerte-luce"),
        ("/offerte-luce", "/offerte-luce"),
        ("https://www.papernest.it/", "/"),
        ("https://www.papernest.it", "/"),
        ("http://papernest.it/luce-gas/Bolletta/#sez", "/luce-gas/bolletta"),
        ("luce-gas/bolletta", "/luce-gas/bolletta"),
        ("", ""),
        ("https://www.papernest.it/a//b/", "/a//b"),
    ]
    for raw, want in cases:
        got = normalize(raw)
        assert got == want, f"normalize({raw!r}) = {got!r}, want {want!r}"
    print(f"OK — {len(cases)} asserts passed")
