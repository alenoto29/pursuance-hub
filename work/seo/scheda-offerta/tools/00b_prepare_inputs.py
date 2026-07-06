#!/usr/bin/env python3
"""
Tool 00b: Input Normalizer
Legge i file raw da Downloads e li normalizza in input/ con colonne standard.

Gestisce:
- UTF-16 LE encoding dei file Ahrefs (tab-separated)
- UTF-8 encoding dei file GSC (comma-separated)
- Merge dei 3 Ahrefs matching-terms con deduplicazione (max Volume)
- Estrazione colonne competitor dal content gap CSV

Eseguire da: work/seo/scheda-offerta/ (root repo)
Comando: python3 tools/00b_prepare_inputs.py
"""

import csv
import glob
import io
import os
import sys
from datetime import datetime
from pathlib import Path

DOWNLOADS_DIR = str(Path.home() / "Downloads")
INPUT_DIR = "input"


def read_utf16_tab(path):
    """Read a UTF-16 tab-separated CSV file. Returns (headers_list, data_rows_list)."""
    with open(path, encoding="utf-16") as f:
        content = f.read()
    reader = csv.reader(io.StringIO(content), delimiter="\t")
    rows = list(reader)
    if not rows:
        return [], []
    return rows[0], rows[1:]


def write_csv_out(path, headers, rows):
    """Write rows as comma-separated UTF-8 CSV."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def find_file(pattern):
    """Find a single file matching a glob pattern in DOWNLOADS_DIR. Returns most recent."""
    matches = glob.glob(os.path.join(DOWNLOADS_DIR, pattern))
    return sorted(matches)[-1] if matches else None


def find_subdir_file(subdir_pattern, filename):
    """Find a file inside a subdirectory matching a pattern."""
    dirs = glob.glob(os.path.join(DOWNLOADS_DIR, subdir_pattern))
    for d in sorted(dirs, reverse=True):
        p = os.path.join(d, filename)
        if os.path.exists(p):
            return p
    return None


def col_index(headers, *keywords):
    """Find the first column index whose lowercased name contains all given keywords."""
    for i, h in enumerate(headers):
        h_low = h.lower().strip()
        if all(kw in h_low for kw in keywords):
            return i
    return None


# ---------------------------------------------------------------------------
# 1. GSC Queries
# ---------------------------------------------------------------------------

def normalize_gsc():
    """Read GSC Queries.csv, rename 'Top queries' → 'Query', write to input/gsc_export.csv."""
    path = find_subdir_file("https___www.papernest.it_*", "Queries.csv")

    if not path:
        print("  ATTENZIONE: GSC Queries.csv non trovato in Downloads.")
        write_csv_out(
            os.path.join(INPUT_DIR, "gsc_export.csv"),
            ["Query", "Clicks", "Impressions", "CTR", "Position"],
            [],
        )
        return 0

    rows_out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []

        query_col = next(
            (h for h in headers if "queri" in h.lower() or "keyword" in h.lower()), None
        )
        if not query_col:
            print(f"  ERRORE: Colonna query non trovata. Headers: {headers}")
            return 0

        for row in reader:
            q = (row.get(query_col) or "").strip()
            if not q:
                continue
            rows_out.append([
                q,
                row.get("Clicks", "0") or "0",
                row.get("Impressions", "0") or "0",
                row.get("CTR", "0%") or "0%",
                row.get("Position", "99") or "99",
            ])

    write_csv_out(
        os.path.join(INPUT_DIR, "gsc_export.csv"),
        ["Query", "Clicks", "Impressions", "CTR", "Position"],
        rows_out,
    )
    return len(rows_out)


# ---------------------------------------------------------------------------
# 2. Ahrefs Keywords — merge 3 matching-terms files
# ---------------------------------------------------------------------------

def normalize_ahrefs_keywords():
    """
    Merge 3 Ahrefs matching-terms CSVs (UTF-16, tab-sep).
    Rename Difficulty → KD. Deduplicate by keyword keeping max Volume.
    Write to input/ahrefs_keywords.csv
    """
    patterns = [
        "google_it_fixa-time_matching-terms_*.csv",
        "google_it_fixa-time-plenitude_matching-terms_*.csv",
        "google_it_plenitude-fixa-time_matching-terms_*.csv",
    ]

    merged = {}  # keyword_lower → {volume, kd, cpc}

    for pattern in patterns:
        path = find_file(pattern)
        if not path:
            print(f"  ATTENZIONE: File non trovato: {pattern}")
            continue

        headers, data_rows = read_utf16_tab(path)
        h_low = [h.lower().strip() for h in headers]

        # Find column indices
        idx_kw = col_index(h_low, "keyword")
        # Skip '#' column which also might match
        if idx_kw is not None and h_low[idx_kw] in ("#", ""):
            idx_kw = None
        # Try again skipping # column
        for i, h in enumerate(h_low):
            if "keyword" in h and h != "#":
                idx_kw = i
                break

        idx_vol = col_index(h_low, "volume")
        idx_diff = next(
            (i for i, h in enumerate(h_low) if "difficulty" in h or h == "kd"), None
        )
        idx_cpc = next((i for i, h in enumerate(h_low) if h == "cpc"), None)

        if idx_kw is None:
            print(f"  ERRORE: Colonna Keyword non trovata in {os.path.basename(path)}")
            continue

        loaded = 0
        for row in data_rows:
            if not row:
                continue
            safe_len = len(row)

            kw = (row[idx_kw] if idx_kw < safe_len else "").strip().lower()
            if not kw:
                continue

            try:
                vol = int(float(row[idx_vol])) if idx_vol is not None and idx_vol < safe_len and row[idx_vol] else 0
            except (ValueError, TypeError):
                vol = 0
            try:
                kd = float(row[idx_diff]) if idx_diff is not None and idx_diff < safe_len and row[idx_diff] else 50.0
            except (ValueError, TypeError):
                kd = 50.0
            try:
                cpc = float(str(row[idx_cpc]).replace(",", ".")) if idx_cpc is not None and idx_cpc < safe_len and row[idx_cpc] else 0.0
            except (ValueError, TypeError):
                cpc = 0.0

            if kw not in merged or vol > merged[kw]["volume"]:
                merged[kw] = {"volume": vol, "kd": kd, "cpc": cpc}
            loaded += 1

        print(f"    {os.path.basename(path)}: {loaded} righe lette")

    rows_out = [
        [kw, d["volume"], d["kd"], d["cpc"]]
        for kw, d in sorted(merged.items(), key=lambda x: -x[1]["volume"])
    ]

    write_csv_out(
        os.path.join(INPUT_DIR, "ahrefs_keywords.csv"),
        ["Keyword", "Volume", "KD", "CPC"],
        rows_out,
    )
    return len(rows_out)


# ---------------------------------------------------------------------------
# 3. Content Gap
# ---------------------------------------------------------------------------

def normalize_content_gap():
    """
    Read Ahrefs content gap CSV (UTF-16, tab-sep).
    Extract Keyword, Volume, KD, CPC + competitor organic positions.
    Write to input/ahrefs_content_gap.csv
    """
    path = find_file("papernest.it-content-gap-subdomains-it_*.csv")
    if not path:
        print("  ATTENZIONE: Content gap CSV non trovato. Creo file vuoto.")
        write_csv_out(
            os.path.join(INPUT_DIR, "ahrefs_content_gap.csv"),
            ["Keyword", "Volume", "KD", "CPC"],
            [],
        )
        return 0

    headers, data_rows = read_utf16_tab(path)

    idx_kw = col_index([h.lower() for h in headers], "keyword")
    idx_vol = col_index([h.lower() for h in headers], "volume")
    idx_kd = col_index([h.lower() for h in headers], "kd")
    idx_cpc = col_index([h.lower() for h in headers], "cpc")
    # Competitor organic positions (qualified column names)
    idx_selectra = col_index(headers, "selectra.net/", "organic position")
    idx_segugio = col_index(headers, "segugio.it/", "organic position")
    idx_luce_gas = col_index(headers, "luce-gas.it/", "organic position")

    if idx_kw is None:
        print("  ERRORE: Colonna Keyword non trovata nel content gap CSV.")
        return 0

    out_headers = ["Keyword", "Volume", "KD", "CPC", "selectra_pos", "segugio_pos", "luce_gas_pos"]
    rows_out = []

    for row in data_rows:
        if not row:
            continue
        safe_len = len(row)

        kw = (row[idx_kw] if idx_kw < safe_len else "").strip().lower()
        if not kw:
            continue

        vol = row[idx_vol].strip() if idx_vol is not None and idx_vol < safe_len else ""
        kd = row[idx_kd].strip() if idx_kd is not None and idx_kd < safe_len else ""
        cpc = row[idx_cpc].strip() if idx_cpc is not None and idx_cpc < safe_len else ""
        sel = row[idx_selectra].strip() if idx_selectra is not None and idx_selectra < safe_len else ""
        seg = row[idx_segugio].strip() if idx_segugio is not None and idx_segugio < safe_len else ""
        lg = row[idx_luce_gas].strip() if idx_luce_gas is not None and idx_luce_gas < safe_len else ""

        rows_out.append([kw, vol, kd, cpc, sel, seg, lg])

    write_csv_out(os.path.join(INPUT_DIR, "ahrefs_content_gap.csv"), out_headers, rows_out)
    return len(rows_out)


# ---------------------------------------------------------------------------
# 4. Papernest Organic (Fixa Time filtered)
# ---------------------------------------------------------------------------

def normalize_papernest_organic():
    """
    Read papernest organic keywords (14-40-09 file = Fixa Time filtered).
    Write to input/papernest_organic.csv
    """
    path = find_file("papernest.it-organic-keywords-subdomains-al_2026-03-11_14-40-09.csv")
    if not path:
        # Fallback to more general pattern
        path = find_file("papernest.it-organic-keywords-subdomains-al_*14-40-09.csv")
    if not path:
        print("  ATTENZIONE: papernest organic CSV (14-40-09) non trovato. Skipping.")
        return 0

    headers, data_rows = read_utf16_tab(path)
    h_low = [h.lower().strip() for h in headers]

    idx_kw = col_index(h_low, "keyword")
    idx_vol = col_index(h_low, "volume")
    idx_kd = col_index(h_low, "kd")
    idx_cpc = col_index(h_low, "cpc")
    idx_pos = col_index(h_low, "current position")
    idx_url = next(
        (i for i, h in enumerate(h_low) if "current url" in h and "inside" not in h), None
    )

    if idx_kw is None:
        print("  ERRORE: Colonna Keyword non trovata in papernest organic CSV.")
        return 0

    out_headers = ["Keyword", "Volume", "KD", "CPC", "Current position", "Current URL"]
    rows_out = []

    for row in data_rows:
        if not row:
            continue
        safe_len = len(row)

        kw = (row[idx_kw] if idx_kw < safe_len else "").strip().lower()
        if not kw:
            continue

        vol = row[idx_vol].strip() if idx_vol is not None and idx_vol < safe_len else ""
        kd = row[idx_kd].strip() if idx_kd is not None and idx_kd < safe_len else ""
        cpc = row[idx_cpc].strip() if idx_cpc is not None and idx_cpc < safe_len else ""
        pos = row[idx_pos].strip() if idx_pos is not None and idx_pos < safe_len else ""
        url = row[idx_url].strip() if idx_url is not None and idx_url < safe_len else ""

        rows_out.append([kw, vol, kd, cpc, pos, url])

    write_csv_out(os.path.join(INPUT_DIR, "papernest_organic.csv"), out_headers, rows_out)
    return len(rows_out)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run():
    os.makedirs(INPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    print("=" * 55)
    print("Tool 00b: Input Normalizer")
    print(f"Eseguito: {stamp}")
    print(f"Downloads: {DOWNLOADS_DIR}")
    print(f"Output:    {os.path.abspath(INPUT_DIR)}")
    print("=" * 55)

    print("\n[1/4] GSC Queries...")
    n_gsc = normalize_gsc()
    print(f"      OK: {n_gsc} query → input/gsc_export.csv")

    print("\n[2/4] Ahrefs Keywords (3 file merge)...")
    n_kw = normalize_ahrefs_keywords()
    print(f"      OK: {n_kw} keyword uniche → input/ahrefs_keywords.csv")

    print("\n[3/4] Ahrefs Content Gap...")
    n_gap = normalize_content_gap()
    print(f"      OK: {n_gap} keyword → input/ahrefs_content_gap.csv")

    print("\n[4/4] Papernest Organic (Fixa Time)...")
    n_org = normalize_papernest_organic()
    print(f"      OK: {n_org} keyword → input/papernest_organic.csv")

    print("\n" + "-" * 55)
    print("Riepilogo file in input/:")
    total_ok = 0
    for fn in ["gsc_export.csv", "ahrefs_keywords.csv", "ahrefs_content_gap.csv", "papernest_organic.csv"]:
        fpath = os.path.join(INPUT_DIR, fn)
        if os.path.exists(fpath):
            size = os.path.getsize(fpath)
            # Count rows
            with open(fpath, encoding="utf-8") as f:
                nrows = sum(1 for _ in f) - 1  # subtract header
            print(f"  ✓ {fn}: {nrows} righe ({size} bytes)")
            total_ok += 1
        else:
            print(f"  ✗ {fn}: MANCANTE")

    print("\n" + "=" * 55)
    if total_ok >= 3:
        print(f"OK: {total_ok}/4 file pronti. Esegui ora:")
        print("  python3 tools/03_keyword_merger.py")
    else:
        print(f"ATTENZIONE: Solo {total_ok}/4 file pronti. Controlla i file in Downloads.")
    print("=" * 55)


if __name__ == "__main__":
    run()
