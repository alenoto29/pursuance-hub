"""Merge cand_a1/a2/a3 -> candidates.json, generate tier-B pattern emails for those
without a scraped tier-A, and write why_in_target from real evidence. Deterministic.
Then 01_scoring is run separately. NEVER invents an email (tier B via the pattern tool only).
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent          # CONDIZIONATORI/
PR = HERE.parent                                 # PR/
TMP = HERE / ".tmp"

# load 02_email_patterns (module name starts with a digit -> load by path)
spec = importlib.util.spec_from_file_location(
    "email_patterns", PR / "skills" / "journalist-finder" / "tools" / "02_email_patterns.py")
ep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ep)

plan = json.loads((HERE / "PLAN" / "condizionatori_plan.json").read_text(encoding="utf-8"))
hints = plan.get("email_pattern_hints", {})
pub_dom = plan.get("publisher_email_domain", {})
exc = json.loads((TMP / "exclude_dashboard.json").read_text(encoding="utf-8"))
exn = set(exc["exclude_names"])
exe = set(exc["exclude_emails"])

# merge + dedup
merged, seen = [], set()
for f in sorted(TMP.glob("cand_a*.json")):
    for c in json.load(open(f, encoding="utf-8")):
        key = (c.get("name", "").strip().lower(), c.get("surname", "").strip().lower())
        if key in seen:
            continue
        full = f"{key[0]} {key[1]}".strip()
        if full in exn:                           # safety re-check vs dashboard
            print(f"  SKIP (in dashboard): {full}")
            continue
        if any(e.get("email", "").lower() in exe for e in c.get("email_candidates", [])):
            print(f"  SKIP (email in dashboard): {full}")
            continue
        seen.add(key)
        merged.append(c)


def why(c):
    arts = [a for a in c.get("articles", []) if a.get("on_topic")]
    n = len(arts)
    dated = sorted([a for a in arts if a.get("date")], key=lambda a: a["date"], reverse=True)
    recent = dated[0]["date"][:7] if dated else "n.d."
    head = next((a for a in arts if a.get("in_headline")), arts[0] if arts else None)
    title = (head or {}).get("title", "")
    beat = c.get("beat", "")
    fr = " (freelance)" if c.get("is_freelance") else ""
    t = f"{n} articoli on-topic su condizionatori/bollette, ultimo {recent}{fr}. Beat: {beat}."
    if title:
        t += f' Es.: "{title}".'
    return t


for c in merged:
    # tier-B pattern emails (append after any scraped tier-A)
    has_a = any(e.get("tier") == "A" and e.get("email") for e in c.get("email_candidates", []))
    if not has_a:
        dom = pub_dom.get(c["domain"].lower(), c["domain"].lower())
        pats = ep.generate(c.get("name", ""), c.get("surname", ""), dom, hints)
        c.setdefault("email_candidates", [])
        c["email_candidates"].extend(pats[:2])     # top-2 pattern guesses (confirmed=false)
    c["why_in_target"] = why(c)

(TMP / "candidates.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
na = sum(1 for c in merged if any(e.get("tier") == "A" for e in c["email_candidates"]))
nb = sum(1 for c in merged if c["email_candidates"] and not any(e.get("tier") == "A" for e in c["email_candidates"]))
print(f"OK -> candidates.json: {len(merged)} candidati ({na} tier-A, {nb} tier-B pattern)")
