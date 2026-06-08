#!/usr/bin/env python3
"""run_tests.py — test deterministici report-journalist-finder. Zero rete, zero LLM.

    python3 run_tests.py    # exit 0 = tutti pass
"""
import importlib.util
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
FIX = Path(__file__).resolve().parent / "fixtures"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


extract = load("extract", TOOLS / "00_extract_authors.py")

PASS, FAIL = 0, 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}")


# --- 00_extract_authors.extract_author_from_html ---
print("00_extract_authors")
html = (FIX / "article_meta_author.html").read_text()
res = extract.extract_author_from_html(html, "https://www.corriere.it/economia/art.html")
check("author name from meta", res["author_name"] == "Federico Fubini")
check("author_page_url absolutized", res["author_page_url"] == "https://www.corriere.it/autori/federico-fubini/")

res2 = extract.extract_author_from_html("<html><head></head><body>no author</body></html>", "https://x.it/a")
check("no author -> None name", res2["author_name"] is None)
check("no author_page -> None", res2["author_page_url"] is None)

print(f"\n{PASS} pass, {FAIL} fail")
sys.exit(1 if FAIL else 0)
