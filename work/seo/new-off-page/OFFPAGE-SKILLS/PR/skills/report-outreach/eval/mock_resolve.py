#!/usr/bin/env python3
"""mock_resolve.py — offline stand-in for tools/03_resolve_emails.py + 04_resolve_dr.py.

Benchmark only. ZERO network, no Hunter/Ahrefs quota. Deterministic:
  - dashboard rows           -> keep DB email (tier db).
  - discovery w/ scraped A   -> keep it (A-confirmed).
  - discovery otherwise      -> compose pattern {first}.{last}@domain (tier B-pattern,
                                method=pattern, verifier=valid, confirmed=false).
DR is left as set by mock_dr_gate (lookup or None). Email-tier accuracy is therefore
NOT meaningful in the benchmark (documented in PLAN.md). Production 03/04 untouched.

Input: .tmp/selected.json -> Output: .tmp/resolved.json
"""
import argparse
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from lib_common import load_config, update_run_log, normalize_domain  # noqa: E402
from importlib import import_module  # noqa: E402

emails_mod = import_module("03_resolve_emails")  # reuse compose_from_pattern + cascade_replace
cascade_replace = emails_mod.cascade_replace


def resolve_one(c: dict) -> dict:
    c = dict(c)
    if c.get("source") == "dashboard" and c.get("email"):
        c["email_method"] = "db"
        return c
    if c.get("email") and (c.get("email_tier") or "").startswith("A"):
        c["email_method"] = "scraped"
        c["email_confirmed"] = True
        return c
    domain = (c.get("domain") or "").lower()
    email = emails_mod.compose_from_pattern("{first}.{last}", c.get("first_name"), c.get("last_name"), domain)
    if not email:
        c["no_email"] = True
        return c
    c.update({"email": email, "email_tier": "B-pattern", "email_confirmed": False,
              "email_method": "pattern", "email_verifier_status": "valid"})
    return c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()

    cfg = load_config()
    tmp = Path(args.run_dir) / ".tmp"
    sel = json.loads((tmp / "selected.json").read_text(encoding="utf-8"))

    # mirror tools/03_resolve_emails.py main(): backfill no_email slots via cascade_replace
    # (same-source alternates, max_per_journal cap). Offline, deterministic.
    resolved_map = {}

    def resolve_cached(c):
        k = id(c)
        if k not in resolved_map:
            resolved_map[k] = resolve_one(c)
        return resolved_map[k]

    final = cascade_replace(sel["selected"], sel["alternates"],
                            lambda c: not resolve_cached(c).get("no_email"),
                            max_journal=cfg["selection"].get("max_per_journal"),
                            domain_of=lambda c: normalize_domain(c.get("domain")))
    final = [resolve_cached(c) for c in final]
    rows = [c for c in final if not c.get("no_email")]
    unresolved = [f"{c.get('first_name')} {c.get('last_name')}" for c in final if c.get("no_email")]
    replacements = [{"in": f"{c.get('first_name')} {c.get('last_name')}", "for": c["replaced"]}
                    for c in final if c.get("replaced")]

    out = {"weights_version": sel["weights_version"], "run_date": sel["run_date"],
           "rows": rows, "unresolved": unresolved}
    (tmp / "resolved.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    update_run_log(args.run_dir, "emails", {
        "mock": True, "hunter_searches_used": 0, "hunter_verifications_used": 0,
        "search_budget": 0, "replacements": replacements, "unresolved": unresolved, "budget_exhausted": False,
    })
    update_run_log(args.run_dir, "dr", {"mock": True, "api_hits": [], "misses": []})
    print(f"OK[mock] rows={len(rows)} unresolved={len(unresolved)}")


if __name__ == "__main__":
    main()
