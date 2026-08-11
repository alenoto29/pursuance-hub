#!/usr/bin/env python3
"""Keyword-first SERP landscape collector.

Reads a keyword set from keywords/<set>.txt, joins it with an Ahrefs Keywords
Explorer export from data/volumes/<set>__ahrefs-<date>.csv, queries every
keyword via Serper.dev (gl/hl from config.json) and writes an immutable dated
snapshot to data/runs/<today>__<set>.json.

No domain is privileged: this maps who owns the market, not where we rank.

Usage:  python3 run.py [--set es-alarmas] [--volumes PATH] [--dry-run]
Key:    put SERPER_API_KEY in serper.env (see serper.env.example).
"""
import argparse
import csv
import datetime
import glob
import io
import json
import os
import re
import sys
import time
from urllib.parse import urlparse

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(HERE, "config.json")
ENV_FILE = os.path.join(HERE, "serper.env")
KEYWORDS_DIR = os.path.join(HERE, "keywords")
VOLUMES_DIR = os.path.join(HERE, "data", "volumes")
RUNS_DIR = os.path.join(HERE, "data", "runs")

SERPER_URL = "https://google.serper.dev/search"
PER_PAGE = 10                       # Serper returns ~10 organic per page (1 credit)
COST_PER_CREDIT = 0.0003            # ~$0.30/1k credits
RETRIES = 3
RETRY_STATUS = {402, 429, 500, 502, 503, 504}

# Columns consumed from the Ahrefs Keywords Explorer overview export.
AHREFS_COLUMNS = {
    "keyword": "Keyword",
    "volume": "Volume",
    "cpc": "CPC",
    "difficulty": "Difficulty",
    "parent_keyword": "Parent Keyword",
    "traffic_potential": "Traffic potential",
    "intents": "Intents",
    "serp_features": "SERP Features",
}


# --------------------------------------------------------------------------- config

def load_config():
    if not os.path.exists(CONFIG_FILE):
        sys.exit(f"ERROR: {CONFIG_FILE} not found. It must define gl and hl.")
    with open(CONFIG_FILE, encoding="utf-8") as f:
        cfg = json.load(f)
    missing = [k for k in ("gl", "hl") if not cfg.get(k)]
    if missing:
        sys.exit(f"ERROR: {CONFIG_FILE} is missing required key(s): {', '.join(missing)}.")
    cfg.setdefault("pages", 2)
    cfg.setdefault("top_n", 20)
    cfg.setdefault("brand_terms", [])
    return cfg


def load_api_key():
    if not os.path.exists(ENV_FILE):
        sys.exit(
            f"ERROR: {ENV_FILE} not found. Copy serper.env.example to serper.env "
            "and set SERPER_API_KEY (get one at https://serper.dev)."
        )
    key = None
    with open(ENV_FILE, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("SERPER_API_KEY="):
                key = s.split("=", 1)[1].strip()
    if not key or key == "your_key_here":
        sys.exit(f"ERROR: SERPER_API_KEY missing/placeholder in {ENV_FILE}.")
    return key


# --------------------------------------------------------------------------- inputs

def resolve_set(name):
    """Return (set_name, keywords_path). With no name, use the only set present."""
    if name:
        path = os.path.join(KEYWORDS_DIR, f"{name}.txt")
        if not os.path.exists(path):
            sys.exit(f"ERROR: keyword set not found: {path}")
        return name, path
    files = sorted(glob.glob(os.path.join(KEYWORDS_DIR, "*.txt")))
    if not files:
        sys.exit(f"ERROR: no keyword set in {KEYWORDS_DIR}/. Add <set>.txt, one keyword per line.")
    if len(files) > 1:
        names = ", ".join(os.path.splitext(os.path.basename(f))[0] for f in files)
        sys.exit(f"ERROR: multiple keyword sets ({names}). Pick one with --set.")
    return os.path.splitext(os.path.basename(files[0]))[0], files[0]


def load_keywords(path):
    kws = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s and not s.startswith("#"):
                kws.append(s)
    if not kws:
        sys.exit(f"ERROR: {path} has no usable keywords. Nothing to do.")
    return kws


def resolve_volumes(set_name, explicit):
    """Return (path, date-from-filename). Newest matching export wins."""
    if explicit:
        if not os.path.exists(explicit):
            sys.exit(f"ERROR: volumes file not found: {explicit}")
        path = explicit
    else:
        pattern = os.path.join(VOLUMES_DIR, f"{set_name}__ahrefs-*.csv")
        found = sorted(glob.glob(pattern))
        if not found:
            sys.exit(
                f"ERROR: no volumes export matching {pattern}.\n"
                "Export the keyword set from Ahrefs Keywords Explorer (overview) "
                f"and save it as {set_name}__ahrefs-<YYYY-MM-DD>.csv."
            )
        path = found[-1]
    m = re.search(r"ahrefs-(\d{4}-\d{2}-\d{2})", os.path.basename(path))
    return path, (m.group(1) if m else None)


def _num(raw):
    """Ahrefs exports blanks and dashes for missing metrics; both mean 0."""
    s = (raw or "").strip().replace(",", "")
    if not s or s == "-":
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def _list(raw):
    return [p.strip() for p in (raw or "").split(",") if p.strip()]


def load_volumes(path):
    """Parse the Ahrefs export. It is UTF-16 LE, tab-separated, fields quoted --
    reading it as UTF-8 does not raise, it silently yields mojibake."""
    try:
        with io.open(path, encoding="utf-16", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
    except UnicodeError as e:
        sys.exit(
            f"ERROR: {path} is not UTF-16 ({e}).\n"
            "Ahrefs Keywords Explorer exports UTF-16; do not re-encode the file."
        )
    if not rows:
        sys.exit(f"ERROR: {path} has no rows.")
    missing = [c for c in AHREFS_COLUMNS.values() if c not in rows[0]]
    if missing:
        sys.exit(
            f"ERROR: {path} is missing column(s): {', '.join(missing)}. "
            "Expected an Ahrefs Keywords Explorer overview export (UTF-16, tab-separated)."
        )
    out = {}
    for r in rows:
        kw = (r[AHREFS_COLUMNS["keyword"]] or "").strip()
        if not kw:
            continue
        out[kw] = {
            "volume": int(_num(r[AHREFS_COLUMNS["volume"]])),
            "cpc": _num(r[AHREFS_COLUMNS["cpc"]]),
            "difficulty": int(_num(r[AHREFS_COLUMNS["difficulty"]])),
            "parent_keyword": (r[AHREFS_COLUMNS["parent_keyword"]] or "").strip() or kw,
            "traffic_potential": int(_num(r[AHREFS_COLUMNS["traffic_potential"]])),
            "intents": _list(r[AHREFS_COLUMNS["intents"]]),
            "serp_features": _list(r[AHREFS_COLUMNS["serp_features"]]),
        }
    return out


def validate_join(keywords, volumes, kw_path, vol_path):
    """A keyword without volume would weigh 0 and vanish from the aggregate
    without a sound. Symmetric difference is fatal, never a warning."""
    in_set, in_csv = set(keywords), set(volumes)
    only_set, only_csv = sorted(in_set - in_csv), sorted(in_csv - in_set)
    if only_set or only_csv:
        msg = [
            "ERROR: keyword set and volumes export do not match. Nothing was fetched.",
            f"  keywords: {kw_path} ({len(in_set)})",
            f"  volumes:  {vol_path} ({len(in_csv)})",
        ]
        if only_set:
            msg.append(f"  missing from the export ({len(only_set)}):")
            msg += [f"    - {k}" for k in only_set]
        if only_csv:
            msg.append(f"  missing from the keyword set ({len(only_csv)}):")
            msg += [f"    - {k}" for k in only_csv]
        sys.exit("\n".join(msg))


def is_brand_bearing(keyword, brand_terms):
    low = keyword.lower()
    return any(t.lower() in low for t in brand_terms)


# --------------------------------------------------------------------------- serp

def domain_of(url):
    try:
        host = urlparse(url).netloc.lower()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


def fetch_page(keyword, key, page, cfg):
    """Fetch one SERP page. Returns the organic list. Raises on persistent failure."""
    headers = {"X-API-KEY": key, "Content-Type": "application/json"}
    payload = {"q": keyword, "gl": cfg["gl"], "hl": cfg["hl"], "page": page}
    last_err = None
    for attempt in range(RETRIES):
        try:
            r = requests.post(SERPER_URL, headers=headers, json=payload, timeout=30)
            if r.status_code == 200:
                return r.json().get("organic", [])
            last_err = f"HTTP {r.status_code}"
            if r.status_code not in RETRY_STATUS:
                raise RuntimeError(last_err)
        except requests.RequestException as e:
            last_err = str(e)
        time.sleep(2 ** attempt)
    raise RuntimeError(last_err or "unknown error")


def collect_keyword(keyword, key, cfg):
    """Fetch cfg['pages'] SERP pages, keep organics up to cfg['top_n'].
    Serper resets `position` per page, so absolute rank = (page-1)*10 + position."""
    results, credits = [], 0
    for page in range(1, cfg["pages"] + 1):
        items = fetch_page(keyword, key, page, cfg)
        credits += 1
        for item in items:
            local = item.get("position")
            if local is None:
                continue
            pos = (page - 1) * PER_PAGE + local
            if pos > cfg["top_n"]:
                continue
            url = item.get("link", "")
            results.append({
                "pos": pos,
                "domain": domain_of(url),
                "url": url,
                "title": item.get("title", ""),
            })
    results.sort(key=lambda r: r["pos"])
    return results, credits


# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Collect a keyword-first SERP landscape snapshot.")
    ap.add_argument("--set", dest="set_name", help="keyword set name (file in keywords/)")
    ap.add_argument("--volumes", help="path to the Ahrefs export (default: newest for the set)")
    ap.add_argument("--dry-run", action="store_true", help="validate inputs, fetch nothing")
    args = ap.parse_args()

    cfg = load_config()
    set_name, kw_path = resolve_set(args.set_name)
    keywords = load_keywords(kw_path)
    vol_path, vol_date = resolve_volumes(set_name, args.volumes)
    volumes = load_volumes(vol_path)
    validate_join(keywords, volumes, kw_path, vol_path)
    key = load_api_key()

    total_volume = sum(volumes[k]["volume"] for k in keywords)
    est_credits = len(keywords) * cfg["pages"]
    print(f"set        : {set_name} ({len(keywords)} keywords)")
    print(f"geo/lang   : gl={cfg['gl']} hl={cfg['hl']}")
    print(f"volumes    : {os.path.basename(vol_path)} (date {vol_date or 'unknown'})")
    print(f"set volume : {total_volume:,}/month")
    print(f"estimate   : {est_credits} credits (~${est_credits * COST_PER_CREDIT:.2f})")

    if args.dry_run:
        print("\ndry run: inputs valid, nothing fetched.")
        return

    rows, credits_used, errors = [], 0, 0
    for i, kw in enumerate(keywords, 1):
        row = dict(volumes[kw])
        row["keyword"] = kw
        row["brand_bearing"] = is_brand_bearing(kw, cfg["brand_terms"])
        try:
            results, credits = collect_keyword(kw, key, cfg)
            row["results"] = results
            row["credits"] = credits
            credits_used += credits
            print(f"[{i}/{len(keywords)}] {kw} -> {len(results)} results")
        except Exception as e:
            row["results"] = []
            row["credits"] = 0
            row["error"] = str(e)
            errors += 1
            print(f"[{i}/{len(keywords)}] {kw} -> ERROR: {e}")
        rows.append(row)

    today = datetime.date.today().isoformat()
    snapshot = {
        "set": set_name,
        "date": today,
        "gl": cfg["gl"],
        "hl": cfg["hl"],
        "pages": cfg["pages"],
        "top_n": cfg["top_n"],
        "volumes_file": os.path.basename(vol_path),
        "volumes_date": vol_date,
        "total_volume": total_volume,
        "credits": credits_used,
        "errors": errors,
        "keywords": rows,
    }
    os.makedirs(RUNS_DIR, exist_ok=True)
    out = os.path.join(RUNS_DIR, f"{today}__{set_name}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)

    print(f"\nwrote {out}")
    print(f"credits used: {credits_used} (~${credits_used * COST_PER_CREDIT:.2f})")
    if errors:
        print(f"keywords with errors: {errors} (snapshot is partial but valid)")
    print(f"next: python3 analyze.py --snapshot {os.path.basename(out)}")


if __name__ == "__main__":
    main()
