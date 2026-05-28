"""V2 shared helpers — parent path and related utilities."""
from urllib.parse import urlsplit, urlunsplit


def parent_url(url: str) -> str | None:
    """Return immediate parent path URL. Removes last non-empty slug.

    Examples:
      parent_url("https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/mov-luce/")
        == "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/"
      parent_url("https://www.papernest.it/luce-gas/")
        == "https://www.papernest.it/"
      parent_url("https://www.papernest.it/") is None  # HP has no parent
    """
    parts = urlsplit(url)
    path = parts.path.rstrip("/")
    if not path:
        return None  # HP: path is '' or '/' after strip
    segments = path.split("/")
    parent_path = "/".join(segments[:-1]) + "/"
    return urlunsplit((parts.scheme, parts.netloc, parent_path, "", ""))


if __name__ == "__main__":
    # Inline tests (Step 1.2 + 1.3)
    cases = [
        (
            "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/mov-luce/",
            "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/",
        ),
        (
            "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
            "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/",
        ),
        (
            "https://www.papernest.it/luce-gas/",
            "https://www.papernest.it/",
        ),
        (
            "https://www.papernest.it/",
            None,
        ),
    ]
    all_ok = True
    for url, expected in cases:
        result = parent_url(url)
        ok = result == expected
        all_ok = all_ok and ok
        status = "✓" if ok else "✗"
        print(f"  {status}  {url!r}")
        if not ok:
            print(f"     expected: {expected!r}")
            print(f"     got:      {result!r}")
    if all_ok:
        print("All tests passed.")
    else:
        raise AssertionError("Some tests failed.")
