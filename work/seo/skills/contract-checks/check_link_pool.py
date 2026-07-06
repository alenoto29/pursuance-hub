"""Contract check: link_pool.md — used by off-page, spec_offerte_ready.
Run before any pipeline that picks internal links from the pool.
Exit 0 = OK, exit 1 = FAIL.
"""
import re, sys, os

POOL_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "spec_offerte_ready", "references", "link_pool.md"
)

def check():
    if not os.path.exists(POOL_PATH):
        print(f"FAIL — link_pool.md not found at {POOL_PATH}")
        return False

    with open(POOL_PATH, encoding="utf-8") as f:
        content = f.read()

    links = re.findall(r"https?://[^\s\)]+", content)

    if len(links) < 50:
        print(f"FAIL — only {len(links)} links found (expected 50+, pool likely corrupted)")
        return False

    non_papernest = [l for l in links if "papernest.it" not in l]
    if non_papernest:
        print(f"WARN — {len(non_papernest)} non-papernest links found:")
        for l in non_papernest[:5]:
            print(f"  {l}")

    dupes = len(links) - len(set(links))
    if dupes > 0:
        print(f"WARN — {dupes} duplicate links in pool")

    print(f"OK — {len(links)} links ({len(set(links))} unique)")
    return True


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
