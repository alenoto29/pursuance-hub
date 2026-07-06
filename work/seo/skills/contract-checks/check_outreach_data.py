"""Contract check: outreach data.json — used by outreach-planner and outreach-engine.
Validates structure, required fields, and basic integrity.
Exit 0 = OK, exit 1 = FAIL.
"""
import json, sys, os

DATA_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..",
    "new-off-page", "outreach-publishers", "dashboard", "data.json"
)

REQUIRED_JOURNALIST_FIELDS = [
    "market", "publisher", "email", "first_name", "last_name", "topics"
]


def check():
    if not os.path.exists(DATA_PATH):
        print(f"FAIL — data.json not found at {DATA_PATH}")
        return False

    try:
        with open(DATA_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"FAIL — invalid JSON: {e}")
        return False

    if "journalists" not in data or not isinstance(data["journalists"], list):
        print("FAIL — missing or invalid 'journalists' array")
        return False

    journalists = data["journalists"]
    if len(journalists) < 100:
        print(f"FAIL — only {len(journalists)} journalists (expected 100+, data likely truncated)")
        return False

    # Check required fields on first 10
    missing = {}
    for j in journalists[:10]:
        for field in REQUIRED_JOURNALIST_FIELDS:
            if field not in j:
                missing.setdefault(field, 0)
                missing[field] += 1

    if missing:
        print(f"FAIL — missing fields in sample: {missing}")
        return False

    # Check market distribution
    markets = {}
    no_email = 0
    for j in journalists:
        m = j.get("market", "UNKNOWN")
        markets[m] = markets.get(m, 0) + 1
        if not j.get("email"):
            no_email += 1

    print(f"OK — {len(journalists)} journalists across {dict(markets)}")
    # Baseline triage 2026-06-09: 71 contatti storici senza email noti e accettati
    # (irrecuperabili via enrichment). WARN solo se il numero CRESCE oltre la baseline.
    NO_EMAIL_BASELINE = 71
    if no_email > NO_EMAIL_BASELINE:
        print(f"  WARN — {no_email} journalists without email ({no_email - NO_EMAIL_BASELINE} nuovi oltre baseline {NO_EMAIL_BASELINE})")
    elif no_email:
        print(f"  ok — {no_email} senza email (entro baseline {NO_EMAIL_BASELINE}, noti)")
    return True


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
