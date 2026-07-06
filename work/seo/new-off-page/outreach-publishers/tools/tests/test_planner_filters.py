"""
Regression tests for the outreach-planner validator.

Each test builds a minimal in-memory data.json + planner_results.js and feeds
them to validate_planner_output.py functions, then asserts the violation count.

Run:
    python3 tools/tests/test_planner_filters.py

Exit 0 = all pass, 1 = at least one failure.
"""

import sys
from pathlib import Path

# Make tools/ importable
TOOLS = Path(__file__).parent.parent
sys.path.insert(0, str(TOOLS))

from validate_planner_output import (
    build_email_index,
    check_emails,
    check_identity,
    check_cooldown,
    check_scope,
    check_loyal,
    check_uniqueness,
)


# ── Fixtures ───────────────────────────────────────────────────────────

FIXTURE_DATA = {
    "journalists": [
        {
            "first_name": "Roberta", "last_name": "Amoruso",
            "email": "roberta.amoruso@ilmessaggero.it",
            "publisher": "Il Messaggero", "domain": "ilmessaggero.it",
            "publisher_scope": "national", "dr": 82,
            "weeks_since_contact": 2, "response_status": "",
            "reports_sent": ["PUN", "Gas"], "topics": ["Pun", "Gas"],
        },
        {
            "first_name": "Fausta", "last_name": "Chiesa",
            "email": "fachiesa@rcs.it",
            "publisher": "Corriere della Sera", "domain": "corriere.it",
            "publisher_scope": "national", "dr": 90,
            "weeks_since_contact": 12, "response_status": "Loyal",
            "reports_sent": ["PUN", "Rinnovabili"], "topics": ["Energia"],
        },
        {
            "first_name": "Alessio", "last_name": "Dell'Anna",
            "email": "alessio.dellanna@euronews.com",
            "publisher": "Euronews", "domain": "euronews.com",
            "publisher_scope": "european", "dr": 90,
            "weeks_since_contact": 20, "response_status": "",
            "reports_sent": [], "topics": ["Gas", "Europe"],
        },
        {
            "first_name": "Antonio", "last_name": "Ruggiero",
            "email": "a.ruggiero@qualenergia.it",  # REAL email — non-standard
            "publisher": "Qual Energia", "domain": "qualenergia.it",
            "publisher_scope": "national", "dr": 70,
            "weeks_since_contact": 30, "response_status": "Report Sent",
            "reports_sent": ["Gas"], "topics": ["Energia"],
        },
        {
            "first_name": "Marco", "last_name": "Rossi",
            "email": "marco.rossi@repubblica.it",
            "publisher": "La Repubblica", "domain": "repubblica.it",
            "publisher_scope": "national", "dr": 90,
            "weeks_since_contact": 0, "response_status": "",  # never contacted
            "reports_sent": [], "topics": ["Energia"],
        },
        {
            "first_name": "Lucia", "last_name": "Bianchi",
            "email": "l.bianchi@repubblica.it",  # same publisher as Marco
            "publisher": "La Repubblica", "domain": "repubblica.it",
            "publisher_scope": "national", "dr": 90,
            "weeks_since_contact": 40, "response_status": "",
            "reports_sent": [], "topics": ["Gas"],
        },
    ]
}

POLICY = {
    "exclusivity": {"min_weeks_since_contact": 8,  "override_if_different_topic": 4},
    "newsjacking": {"min_weeks_since_contact": 4,  "override_if_different_topic": 2},
    "discovery":   {"min_weeks_since_contact": 26, "override_if_different_topic": None},
    "followup":    {"min_weeks_since_contact": 0,  "override_if_different_topic": None},
    "escalation":  {"min_weeks_since_contact": 12, "override_if_different_topic": 6},
    "loyal-boost": {"min_weeks_since_contact": 6,  "override_if_different_topic": 3},
}

EMAIL_IDX = build_email_index(FIXTURE_DATA)


# ── Assertion helpers ─────────────────────────────────────────────────

_passed = 0
_failed = 0


def assert_eq(name: str, expected, actual):
    global _passed, _failed
    if expected == actual:
        print(f"  ✅ {name}")
        _passed += 1
    else:
        print(f"  ❌ {name}\n      expected={expected}\n      actual={actual}")
        _failed += 1


# ── Tests ─────────────────────────────────────────────────────────────

def test_cooldown_blocks_recent_contact():
    """Roberta contacted 2w ago, exclusivity requires >=8w → must be flagged."""
    results = [{
        "first_name": "Roberta", "last_name": "Amoruso",
        "email": "roberta.amoruso@ilmessaggero.it",
        "publisher": "Il Messaggero",
        "topics_matched": ["Pun"],  # same as reports_sent → no override
    }]
    v = check_cooldown(results, EMAIL_IDX, "exclusivity", POLICY)
    assert_eq("cooldown blocks Roberta (2w < 8w, same topic)", 1, len(v))


def test_cooldown_allows_different_topic():
    """Roberta contacted 2w ago, new topic is different → exclusivity override=4w is NOT met (2<4), still blocked."""
    results = [{
        "first_name": "Roberta", "last_name": "Amoruso",
        "email": "roberta.amoruso@ilmessaggero.it",
        "publisher": "Il Messaggero",
        "topics_matched": ["Nucleare"],  # different from Pun/Gas
    }]
    v = check_cooldown(results, EMAIL_IDX, "exclusivity", POLICY)
    # 2w < override 4w → still blocked
    assert_eq("cooldown blocks Roberta (2w < override 4w)", 1, len(v))


def test_cooldown_override_allows_different_topic_when_above_override():
    """Build a fake recent contact with weeks=5 and different topic → exclusivity override 4w satisfied → allowed."""
    # Patch fixture temporarily: clone Roberta with weeks=5
    data2 = {"journalists": [dict(FIXTURE_DATA["journalists"][0], weeks_since_contact=5)]}
    idx2 = build_email_index(data2)
    results = [{
        "first_name": "Roberta", "last_name": "Amoruso",
        "email": "roberta.amoruso@ilmessaggero.it",
        "publisher": "Il Messaggero",
        "topics_matched": ["Nucleare"],
    }]
    v = check_cooldown(results, idx2, "exclusivity", POLICY)
    assert_eq("cooldown override allows different topic at 5w", 0, len(v))


def test_scope_excludes_euronews_on_local_topic():
    """Alessio Dell'Anna is on Euronews (european). Topic scope=national should exclude him."""
    results = [{
        "first_name": "Alessio", "last_name": "Dell'Anna",
        "email": "alessio.dellanna@euronews.com",
        "publisher": "Euronews",
    }]
    v = check_scope(results, EMAIL_IDX, "national")
    assert_eq("scope excludes Euronews on national topic", 1, len(v))


def test_scope_allows_euronews_on_european_topic():
    results = [{
        "first_name": "Alessio", "last_name": "Dell'Anna",
        "email": "alessio.dellanna@euronews.com",
        "publisher": "Euronews",
    }]
    v = check_scope(results, EMAIL_IDX, "european")
    assert_eq("scope allows Euronews on european topic", 0, len(v))


def test_loyal_excluded_from_primo_batch():
    """Fausta Chiesa is Loyal → must be excluded from any non-loyal-boost batch."""
    results = [{
        "first_name": "Fausta", "last_name": "Chiesa",
        "email": "fachiesa@rcs.it",
        "publisher": "Corriere della Sera",
    }]
    v = check_loyal(results, EMAIL_IDX, "exclusivity")
    assert_eq("loyal excluded from exclusivity batch", 1, len(v))


def test_loyal_allowed_in_loyal_boost():
    results = [{
        "first_name": "Fausta", "last_name": "Chiesa",
        "email": "fachiesa@rcs.it",
        "publisher": "Corriere della Sera",
    }]
    v = check_loyal(results, EMAIL_IDX, "loyal-boost")
    assert_eq("loyal allowed in loyal-boost batch", 0, len(v))


def test_email_validation_catches_hallucinated():
    """Antonio Ruggiero with made-up email antonio.ruggiero@qualenergia.it must fail."""
    results = [{
        "first_name": "Antonio", "last_name": "Ruggiero",
        "email": "antonio.ruggiero@qualenergia.it",  # WRONG
        "publisher": "Qual Energia", "domain": "qualenergia.it",
    }]
    v = check_emails(results, EMAIL_IDX)
    assert_eq("email validation catches hallucinated address", 1, len(v))
    # and it should find the real one
    if v:
        assert_eq("email validation reports real address",
                  "a.ruggiero@qualenergia.it", v[0].get("email_real"))


def test_email_validation_passes_real_email():
    results = [{
        "first_name": "Antonio", "last_name": "Ruggiero",
        "email": "a.ruggiero@qualenergia.it",  # CORRECT
        "publisher": "Qual Energia", "domain": "qualenergia.it",
    }]
    v = check_emails(results, EMAIL_IDX)
    assert_eq("email validation passes real address", 0, len(v))


def test_identity_catches_name_swap():
    """Email belongs to Roberta but planner wrote it under a different name → flagged."""
    results = [{
        "first_name": "Mario", "last_name": "Rossi",
        "email": "roberta.amoruso@ilmessaggero.it",  # not Mario's email
        "publisher": "Il Messaggero",
    }]
    v = check_identity(results, EMAIL_IDX)
    assert_eq("identity catches name-swap", 1, len(v))


def test_uniqueness_one_per_publisher_exclusivity():
    """Two journalists from La Repubblica in exclusivity batch → second is a violation."""
    results = [
        {"first_name": "Marco", "last_name": "Rossi",
         "email": "marco.rossi@repubblica.it", "publisher": "La Repubblica"},
        {"first_name": "Lucia", "last_name": "Bianchi",
         "email": "l.bianchi@repubblica.it",  "publisher": "La Repubblica"},
    ]
    v = check_uniqueness(results, "exclusivity")
    assert_eq("uniqueness flags duplicate publisher in exclusivity", 1, len(v))


def test_uniqueness_allows_duplicates_in_newsjacking():
    results = [
        {"first_name": "Marco", "last_name": "Rossi",
         "email": "marco.rossi@repubblica.it", "publisher": "La Repubblica"},
        {"first_name": "Lucia", "last_name": "Bianchi",
         "email": "l.bianchi@repubblica.it",  "publisher": "La Repubblica"},
    ]
    v = check_uniqueness(results, "newsjacking")
    assert_eq("uniqueness allows duplicate publisher in newsjacking", 0, len(v))


# ── Runner ────────────────────────────────────────────────────────────

def main() -> int:
    print("\n═══ Planner filter regression tests ═══\n")
    tests = [
        test_cooldown_blocks_recent_contact,
        test_cooldown_allows_different_topic,
        test_cooldown_override_allows_different_topic_when_above_override,
        test_scope_excludes_euronews_on_local_topic,
        test_scope_allows_euronews_on_european_topic,
        test_loyal_excluded_from_primo_batch,
        test_loyal_allowed_in_loyal_boost,
        test_email_validation_catches_hallucinated,
        test_email_validation_passes_real_email,
        test_identity_catches_name_swap,
        test_uniqueness_one_per_publisher_exclusivity,
        test_uniqueness_allows_duplicates_in_newsjacking,
    ]
    for t in tests:
        t()

    print(f"\n═══ {_passed} passed, {_failed} failed ═══")
    return 0 if _failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
