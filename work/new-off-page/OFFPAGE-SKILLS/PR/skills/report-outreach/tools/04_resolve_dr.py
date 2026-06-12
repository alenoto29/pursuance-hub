#!/usr/bin/env python3
"""04_resolve_dr.py — DR per i domini finali (D6).

Chain: PR/data/dr_lookup.json (cache) -> miss -> endpoint pubblico Ahrefs GRATUITO
(no API key, verificato live 2026-06-12):
  GET https://api.ahrefs.com/v3/public/domain-rating-free?target=<dominio>&output=json
Risultato scritto nel lookup (auto-crescente, committato). Throttle 1 req/s.
Failure totale -> DR vuoto, riga valida. MAI inventare. DR = solo tie-breaker.

Input : .tmp/resolved.json  ->  Output: .tmp/resolved.json (aggiornato in place)
"""
import argparse
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from lib_common import DR_LOOKUP_PATH, load_config, update_run_log

AHREFS_FREE = "https://api.ahrefs.com/v3/public/domain-rating-free"


def fetch_dr_free(domain: str):
    url = f"{AHREFS_FREE}?{urllib.parse.urlencode({'target': domain, 'output': 'json'})}"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        dr = data.get("domain_rating", {}).get("domain_rating")
        return round(dr) if dr is not None else None
    except Exception:
        return None


def resolve_dr(domain: str, lookup: dict, fetcher) -> tuple:
    """-> (dr|None, from_api: bool). Funzione pura se fetcher è iniettato."""
    domain = (domain or "").lower().strip()
    if not domain:
        return None, False
    if domain in lookup:
        return lookup[domain], False
    dr = fetcher(domain)
    if dr is not None:
        lookup[domain] = dr
        return dr, True
    return None, False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()

    cfg = load_config()
    throttle = cfg["dr"]["throttle_seconds"]
    tmp = Path(args.run_dir) / ".tmp"
    data = json.loads((tmp / "resolved.json").read_text(encoding="utf-8"))
    lookup = json.loads(DR_LOOKUP_PATH.read_text(encoding="utf-8")) if DR_LOOKUP_PATH.exists() else {}

    api_hits, misses = [], []
    last_call = 0.0
    for row in data["rows"]:
        if row.get("dr") is not None:
            continue

        def throttled(domain):
            nonlocal last_call
            w = throttle - (time.monotonic() - last_call)
            if w > 0:
                time.sleep(w)
            last_call = time.monotonic()
            return fetch_dr_free(domain)

        dr, from_api = resolve_dr(row.get("domain"), lookup, throttled)
        row["dr"] = dr
        if from_api:
            api_hits.append({"domain": row["domain"], "dr": dr})
        elif dr is None:
            misses.append(row.get("domain"))

    if api_hits:
        DR_LOOKUP_PATH.write_text(
            json.dumps(dict(sorted(lookup.items())), ensure_ascii=False, indent=2), encoding="utf-8")

    (tmp / "resolved.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    update_run_log(args.run_dir, "dr", {"api_hits": api_hits, "misses": misses})
    print(f"OK api_hits={len(api_hits)} misses={len(misses)} lookup_size={len(lookup)}")


if __name__ == "__main__":
    main()
