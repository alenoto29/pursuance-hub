"""Contract check: page_registry.md — used by spec_offerte_ready to avoid cross-page cannibalization.
Validates the registry exists, has entries, and flags potential H2 duplicates.
Exit 0 = OK, exit 1 = FAIL.
"""
import re, sys, os

REGISTRY_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "spec_offerte_ready", "data", "page_registry.md"
)


def check():
    if not os.path.exists(REGISTRY_PATH):
        print(f"FAIL — page_registry.md not found at {REGISTRY_PATH}")
        return False

    with open(REGISTRY_PATH, encoding="utf-8") as f:
        content = f.read()

    if len(content.strip()) < 50:
        print("FAIL — page_registry.md is nearly empty")
        return False

    # Extract H2s to check for duplicates
    h2s = re.findall(r"#{2,3}\s+(.+)", content)
    h2_lower = [h.strip().lower() for h in h2s]
    # Etichette di sezione del template registry (si ripetono per OGNI entry pagina):
    # non sono heading di pagina, escluderle evita 98 falsi positivi permanenti (triage 2026-06-09).
    META_LABELS = {
        "content angle", "faq", "link interni usati", "h3 usati", "h2 usati",
        "competitor in tabella (sez.6)", "step attivazione (sez.8)",
        "profile card titles (sez.7)", "bold opening sentences", "yoast",
    }
    seen = {}
    dupes = []
    for h in h2_lower:
        if h in META_LABELS:
            continue
        if h in seen:
            dupes.append(h)
        seen[h] = seen.get(h, 0) + 1

    if dupes:
        print(f"WARN — {len(dupes)} duplicate H2/H3 across pages (cannibalization risk):")
        for d in list(set(dupes))[:5]:
            print(f"  '{d}' appears {seen[d]}x")

    # Count pages (look for offerta/fornitore markers)
    pages = re.findall(r"(?i)(offerta|fornitore|pagina)\s*:?\s*\w+", content)
    print(f"OK — registry has {len(h2s)} headings tracked{f', ~{len(set(pages))} page entries' if pages else ''}")
    return True


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
