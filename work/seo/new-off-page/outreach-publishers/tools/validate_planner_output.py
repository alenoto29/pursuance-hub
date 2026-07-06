"""
Deterministic QA gate for outreach-planner output.

Validates planner_results.js against data.json BEFORE the batch is sent to the
off-page team. Catches 4 classes of bugs:

1. Email hallucination — LLM guessed an email by pattern (name.surname@domain)
   instead of reading it from the database. Every email in planner output MUST
   exist exactly in data.json.
2. Name/email mismatch — email in planner belongs to a different journalist in
   data.json (no name-swap).
3. Cooldown violation — journalist contacted too recently for the strategy.
4. Scope/loyal violation — publisher scope incompatible with topic scope;
   loyal contacts included in a non-loyal-boost batch.

Usage:
    python3 tools/validate_planner_output.py \\
        --results dashboard/planner_results.js \\
        --data dashboard/data.json \\
        --strategy primo \\
        --topic-scope national

Exit codes:
    0 — all checks passed
    1 — at least one hard failure (block release)
    2 — warning only (empty batch, missing optional data)
"""

import argparse
import json
import re
import sys
from pathlib import Path


# ── Loaders ───────────────────────────────────────────────────────────

def load_planner_results(path: Path) -> dict:
    """Extract window.PLANNER_RESULTS = {...}; from a JS file."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"window\.PLANNER_RESULTS\s*=\s*(\{.*\})\s*;?\s*$", text, re.DOTALL)
    if not match:
        raise ValueError(f"Could not find window.PLANNER_RESULTS in {path}")
    return json.loads(match.group(1))


def load_data(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_cooldown_policy(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ── Index builders ─────────────────────────────────────────────────────

def build_email_index(data: dict) -> dict:
    """Map lowercase email → journalist record."""
    idx = {}
    for j in data.get("journalists", []):
        email = (j.get("email") or "").lower().strip()
        if email:
            idx[email] = j
    return idx


def norm_name(s: str) -> str:
    return (s or "").lower().strip()


# ── Scope compatibility ───────────────────────────────────────────────

SCOPE_COMPAT = {
    "national": {"national"},
    "european": {"national", "european"},
    "global":   {"national", "european", "global"},
}


def scope_compatible(topic_scope: str, publisher_scope: str) -> bool:
    allowed = SCOPE_COMPAT.get(topic_scope, {"national"})
    return (publisher_scope or "national") in allowed


# ── Checks ────────────────────────────────────────────────────────────

def check_emails(results: list, email_idx: dict) -> list:
    """Return list of violations. Each = dict with name, email_planner, email_real, reason."""
    violations = []
    for r in results:
        email = (r.get("email") or "").lower().strip()
        if not email:
            violations.append({
                "name": f"{r.get('first_name','')} {r.get('last_name','')}".strip(),
                "email_planner": "(empty)",
                "reason": "no email in planner result",
            })
            continue
        if email not in email_idx:
            # try to find the journalist by name+domain for a helpful diff
            target_fn = norm_name(r.get("first_name", ""))
            target_ln = norm_name(r.get("last_name", ""))
            target_dom = (r.get("domain") or "").lower().strip()
            real_email = None
            for j in email_idx.values():
                if (norm_name(j.get("first_name", "")) == target_fn
                        and norm_name(j.get("last_name", "")) == target_ln
                        and target_dom in (j.get("domain") or "").lower()):
                    real_email = j.get("email")
                    break
            violations.append({
                "name": f"{r.get('first_name','')} {r.get('last_name','')}".strip(),
                "email_planner": email,
                "email_real": real_email or "(not found)",
                "reason": "email not in data.json (likely hallucinated)",
            })
    return violations


def check_identity(results: list, email_idx: dict) -> list:
    """For every email that exists in data.json, verify first+last name match."""
    violations = []
    for r in results:
        email = (r.get("email") or "").lower().strip()
        if not email or email not in email_idx:
            continue  # already caught by check_emails
        real = email_idx[email]
        planner_fn = norm_name(r.get("first_name", ""))
        planner_ln = norm_name(r.get("last_name", ""))
        real_fn = norm_name(real.get("first_name", ""))
        real_ln = norm_name(real.get("last_name", ""))
        if planner_fn != real_fn or planner_ln != real_ln:
            violations.append({
                "email": email,
                "planner_name": f"{planner_fn} {planner_ln}",
                "real_name": f"{real_fn} {real_ln}",
                "reason": "name swap (email belongs to different journalist)",
            })
    return violations


def check_cooldown(results: list, email_idx: dict, strategy: str, policy: dict) -> list:
    """Verify each contact respects cooldown_policy[strategy]."""
    violations = []
    rule = policy.get(strategy)
    if not rule:
        return [{"reason": f"unknown strategy '{strategy}' in cooldown_policy.json"}]

    min_weeks = rule.get("min_weeks_since_contact", 0)
    override = rule.get("override_if_different_topic")

    for r in results:
        email = (r.get("email") or "").lower().strip()
        if not email or email not in email_idx:
            continue
        real = email_idx[email]
        weeks = real.get("weeks_since_contact", 0) or 0
        if weeks == 0:
            continue  # never contacted → always OK

        if weeks >= min_weeks:
            continue

        # Check override: is the topic different from previous reports?
        if override is not None and weeks >= override:
            planner_topics = {t.lower() for t in r.get("topics_matched", [])}
            prev_reports = {t.lower() for t in real.get("reports_sent", [])}
            if planner_topics and not (planner_topics & prev_reports):
                continue  # different topic → override allows it

        violations.append({
            "name": f"{real.get('first_name','')} {real.get('last_name','')}".strip(),
            "email": email,
            "weeks_since_contact": weeks,
            "min_required": min_weeks,
            "strategy": strategy,
            "reason": f"contacted {weeks}w ago, strategy '{strategy}' requires ≥{min_weeks}w",
        })
    return violations


def check_scope(results: list, email_idx: dict, topic_scope: str) -> list:
    """Verify each journalist's publisher_scope is compatible with topic_scope."""
    violations = []
    for r in results:
        email = (r.get("email") or "").lower().strip()
        real = email_idx.get(email)
        pub_scope = (real.get("publisher_scope") if real else None) or "national"
        if not scope_compatible(topic_scope, pub_scope):
            violations.append({
                "name": f"{r.get('first_name','')} {r.get('last_name','')}".strip(),
                "publisher": r.get("publisher", ""),
                "publisher_scope": pub_scope,
                "topic_scope": topic_scope,
                "reason": f"publisher scope '{pub_scope}' incompatible with topic scope '{topic_scope}'",
            })
    return violations


def check_loyal(results: list, email_idx: dict, strategy: str) -> list:
    """In any strategy except 'loyal-boost', journalists with response_status='Loyal' are excluded."""
    if strategy == "loyal-boost":
        return []
    violations = []
    for r in results:
        email = (r.get("email") or "").lower().strip()
        real = email_idx.get(email)
        if not real:
            continue
        if (real.get("response_status") or "").strip().lower() == "loyal":
            violations.append({
                "name": f"{real.get('first_name','')} {real.get('last_name','')}".strip(),
                "email": email,
                "publisher": real.get("publisher", ""),
                "reason": f"loyal contact included in '{strategy}' batch (reserved for loyal-boost)",
            })
    return violations


def check_uniqueness(results: list, strategy: str) -> list:
    """Exclusivity/discovery: max 1 journalist per publisher."""
    if strategy not in ("exclusivity", "discovery"):
        return []
    seen = {}
    violations = []
    for r in results:
        pub = (r.get("publisher") or "").strip().lower()
        if not pub:
            continue
        if pub in seen:
            violations.append({
                "publisher": r.get("publisher", ""),
                "name": f"{r.get('first_name','')} {r.get('last_name','')}".strip(),
                "duplicate_of": seen[pub],
                "reason": f"duplicate publisher in '{strategy}' batch",
            })
        else:
            seen[pub] = f"{r.get('first_name','')} {r.get('last_name','')}".strip()
    return violations


# ── Reporter ──────────────────────────────────────────────────────────

def print_report(title: str, violations: list) -> None:
    print(f"\n── {title} ──")
    if not violations:
        print("  ✅ OK")
        return
    print(f"  ❌ {len(violations)} violation(s):")
    for v in violations:
        parts = [f"{k}={v}" for k, v in v.items() if k != "reason"]
        print(f"    • {v.get('reason', '')}")
        if parts:
            print(f"      {' | '.join(parts)}")


# ── Main ───────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=Path(__file__).parent.parent / "dashboard" / "planner_results.js")
    parser.add_argument("--data", type=Path, default=Path(__file__).parent.parent / "dashboard" / "data.json")
    parser.add_argument("--policy", type=Path, default=Path(__file__).parent.parent / "references" / "cooldown_policy.json")
    parser.add_argument("--strategy", required=True,
                        choices=["primo", "exclusivity", "newsjacking", "followup", "escalation", "discovery", "loyal-boost"],
                        help="Batch strategy (determines which checks apply)")
    parser.add_argument("--topic-scope", default="national",
                        choices=["national", "european", "global"],
                        help="Geographic scope of the topic")
    args = parser.parse_args()

    # Map 'primo' to the actual strategy inside the results file when possible
    cooldown_strategy = args.strategy

    try:
        results_data = load_planner_results(args.results)
    except Exception as e:
        print(f"❌ Cannot read planner results: {e}")
        return 1
    try:
        data = load_data(args.data)
    except Exception as e:
        print(f"❌ Cannot read data.json: {e}")
        return 1
    try:
        policy = load_cooldown_policy(args.policy)
    except Exception as e:
        print(f"❌ Cannot read cooldown policy: {e}")
        return 1

    # If user passed 'primo' (UI mode), read the actual strategy from the planner file
    if args.strategy == "primo":
        inner = (results_data.get("strategy") or "").strip().lower()
        if inner in ("exclusivity", "newsjacking"):
            cooldown_strategy = inner
        else:
            cooldown_strategy = "exclusivity"

    email_idx = build_email_index(data)
    results = results_data.get("results", [])

    print(f"\n═══ Planner QA Gate ═══")
    print(f"  Results file : {args.results}")
    print(f"  Batch size   : {len(results)}")
    print(f"  Strategy     : {args.strategy} (cooldown rule: {cooldown_strategy})")
    print(f"  Topic scope  : {args.topic_scope}")
    print(f"  Data records : {len(email_idx)} journalists with email")

    if not results:
        print("\n⚠ Empty batch — nothing to validate.")
        return 2

    v_emails    = check_emails(results, email_idx)
    v_identity  = check_identity(results, email_idx)
    v_cooldown  = check_cooldown(results, email_idx, cooldown_strategy, policy)
    v_scope     = check_scope(results, email_idx, args.topic_scope)
    v_loyal     = check_loyal(results, email_idx, args.strategy)
    v_unique    = check_uniqueness(results, args.strategy)

    print_report("1. Email validation (hallucination check)", v_emails)
    print_report("2. Identity match (name ↔ email)",          v_identity)
    print_report(f"3. Cooldown ({cooldown_strategy})",          v_cooldown)
    print_report(f"4. Publisher scope ({args.topic_scope})",   v_scope)
    print_report("5. Loyal protection",                         v_loyal)
    print_report("6. Uniqueness (1 per publisher)",             v_unique)

    total = sum(len(x) for x in (v_emails, v_identity, v_cooldown, v_scope, v_loyal, v_unique))
    print(f"\n═══ Total violations: {total} ═══")
    if total == 0:
        print("✅ QA gate PASSED — batch is ready for release.")
        return 0
    print("❌ QA gate FAILED — fix violations before releasing this batch.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
