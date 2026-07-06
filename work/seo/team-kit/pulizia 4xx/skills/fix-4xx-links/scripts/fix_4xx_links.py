#!/usr/bin/env python3
"""
fix_4xx_links.py — Trova URL 4xx in wyswyg, content e faq dei contenuti HTML esportati
da WordPress e le sostituisce con il permalink corretto.

Matching multi-strategia (in ordine di priorita'):
  override > exact > sibling_slug > suffix_exact > global_slug > global_tokens > parent_walk

Usage:
    py fix_4xx_links.py --export export.csv --broken 4xx.csv --output output/
    py fix_4xx_links.py --export export.csv --broken 4xx.csv --output output/ --dry-run
    py fix_4xx_links.py --export export.csv --broken 4xx.csv --output output/ --overrides overrides.csv
    py fix_4xx_links.py --export export.csv --broken 4xx.csv --output output/ --only-404
"""

import csv
import os
import re
import argparse
from difflib import SequenceMatcher
from urllib.parse import urlparse, unquote

csv.field_size_limit(10 * 1024 * 1024)

SKIP_PATTERNS = [
    "_next/image",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
    ".ico", ".css", ".js", ".woff", ".woff2", ".ttf", ".eot",
]

# Segmenti URL equivalenti: alias -> forma canonica
SEGMENT_ALIASES: dict[str, str] = {
    "eni": "eni-plenitude",
    "eni-plenitude": "eni",
    "enel-energia": "enel",
    "enel": "enel-energia",
    "a2a-energia": "a2a",
    "a2a": "a2a-energia",
}

SEGMENT_CANONICAL: dict[str, str] = {
    "eni": "eni-plenitude",
    "enel-energia": "enel",
    "a2a-energia": "a2a",
}

# Campi HTML su cui cercare e sostituire
HTML_FIELDS = ["wysiwyg-intro", "content", "papernest-faq-answers"]


# ---------------------------------------------------------------------------
# Utilita' URL
# ---------------------------------------------------------------------------

def is_asset_url(url: str) -> bool:
    u = url.lower()
    return any(p in u for p in SKIP_PATTERNS)


def clean_url(raw: str) -> str:
    return raw.replace("\r", "").replace("\n", "").strip()


def normalize_path(url: str) -> str:
    try:
        path = urlparse(url).path
        path = unquote(path).lower().strip()
        if not path.endswith("/"):
            path += "/"
        return path
    except Exception:
        return url.lower()


def path_segments(url: str) -> list[str]:
    return [s for s in normalize_path(url).strip("/").split("/") if s]


def normalize_segment(seg: str) -> str:
    return SEGMENT_CANONICAL.get(seg, SEGMENT_CANONICAL.get(SEGMENT_ALIASES.get(seg, seg), seg))


def normalize_parts(parts: list[str]) -> list[str]:
    return [normalize_segment(p) for p in parts]


def slug_tokens(slug: str) -> set[str]:
    return {t for t in slug.split("-") if len(t) >= 2}


# ---------------------------------------------------------------------------
# Logica di matching multi-strategia
# ---------------------------------------------------------------------------

def score_candidate(wrong_url: str, candidate: str) -> tuple[float, str]:
    wrong_norm = normalize_path(wrong_url)
    cand_norm = normalize_path(candidate)

    if wrong_norm == cand_norm:
        return 1.0, "exact"

    wrong_parts = path_segments(wrong_url)
    cand_parts = path_segments(candidate)

    if not wrong_parts or not cand_parts:
        return 0.0, "no_match"

    wrong_n = normalize_parts(wrong_parts)
    cand_n = normalize_parts(cand_parts)
    same_parent = wrong_n[:-1] == cand_n[:-1]

    if same_parent:
        # sibling_slug: SequenceMatcher sull'ultimo segmento
        slug_sim = SequenceMatcher(None, wrong_parts[-1], cand_parts[-1]).ratio()
        if slug_sim >= 0.70:
            return round(0.50 + slug_sim * 0.48, 4), "sibling_slug"
        # sibling_tokens: overlap token ultimo segmento
        wt = slug_tokens(wrong_parts[-1])
        ct = slug_tokens(cand_parts[-1])
        if wt and ct:
            overlap = len(wt & ct) / max(len(wt), len(ct))
            if overlap >= 0.50:
                return round(0.40 + overlap * 0.30, 4), "sibling_tokens"

    # suffix_exact: slug finale identico + parent candidato e' sottosequenza del path sbagliato
    if wrong_n[-1] == cand_n[-1] and len(cand_n) < len(wrong_n):
        it = iter(wrong_n[:-1])
        if all(seg in it for seg in cand_n[:-1]):
            depth_diff = len(wrong_parts) - len(cand_parts)
            return round(max(0.92 - depth_diff * 0.04, 0.72), 4), "suffix_exact"

    # global_slug: SequenceMatcher sul path completo
    path_sim = SequenceMatcher(None, wrong_norm, cand_norm).ratio()
    if path_sim >= 0.80:
        return round(path_sim * 0.72, 4), "global_slug"

    # global_tokens: overlap token su tutto il path
    wrong_all = slug_tokens("-".join(wrong_parts))
    cand_all = slug_tokens("-".join(cand_parts))
    if wrong_all and cand_all:
        overlap = len(wrong_all & cand_all) / max(len(wrong_all), len(cand_all))
        if overlap >= 0.60:
            return round(overlap * 0.55, 4), "global_tokens"

    # parent_walk: il candidato e' un prefisso esatto della URL sbagliata
    for cutoff in range(len(wrong_n) - 1, 0, -1):
        prefix = "/" + "/".join(wrong_n[:cutoff]) + "/"
        if cand_norm == prefix:
            return 0.28, "parent_walk"

    return 0.0, "no_match"


def find_best_permalink(
    bad_url: str,
    permalinks: list[str],
    overrides: dict[str, str],
) -> tuple[str | None, float, str]:
    norm_bad = normalize_path(bad_url)

    for orig, corretta in overrides.items():
        if normalize_path(orig) == norm_bad:
            return corretta, 1.0, "override"

    best_url = None
    best_score = 0.0
    best_strategy = "no_match"

    for p in permalinks:
        score, strategy = score_candidate(bad_url, p)
        if score > best_score:
            best_score = score
            best_url = p
            best_strategy = strategy

    if best_score < 0.28:
        return None, 0.0, "no_match"

    return best_url, best_score, best_strategy


# ---------------------------------------------------------------------------
# Estrazione anchor text
# ---------------------------------------------------------------------------

def extract_anchor_text(html: str, url: str) -> str:
    escaped = re.escape(url)
    m = re.search(
        rf'<a\b[^>]*\bhref=["\'](?:{escaped})["\'][^>]*>(.*?)</a>',
        html, re.IGNORECASE | re.DOTALL,
    )
    if m:
        text = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if text:
            return text
    m = re.search(rf'([\w][\w-]*)\s*=\s*["\'](?:{escaped})["\']', html, re.IGNORECASE)
    if m:
        attr_name = m.group(1)
        for suffix in ("-text", "-label", "-title"):
            text_attr = re.sub(r"[-_](?:href|url|link)$", suffix, attr_name, flags=re.IGNORECASE)
            tm = re.search(rf'\b{re.escape(text_attr)}\s*=\s*["\']([^"\']+)["\']', html, re.IGNORECASE)
            if tm:
                return tm.group(1).strip()
        return f"[attr: {attr_name}]"
    return ""


# ---------------------------------------------------------------------------
# Caricamento file
# ---------------------------------------------------------------------------

def load_broken_urls(path: str, only_404: bool) -> list[str]:
    urls = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if not row:
                continue
            raw_url = clean_url(row[0])
            if not raw_url or not raw_url.startswith("http"):
                continue
            if is_asset_url(raw_url):
                continue
            if only_404 and len(row) > 1 and row[1].strip() != "404":
                continue
            urls.append(raw_url)
    return list(dict.fromkeys(urls))


def load_export(path: str) -> list[dict]:
    """
    Colonne attese (case-insensitive): ID, Permalink, wysiwyg-intro, Content, papernest-faq-answers
    """
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = {k.lower().strip(): k for k in (reader.fieldnames or [])}

        def col(row, *names):
            for name in names:
                orig = headers.get(name)
                if orig is not None:
                    return row.get(orig, "")
            return ""

        for row in reader:
            row_id = col(row, "id").strip()
            permalink = col(row, "permalink").strip()
            if not row_id or not permalink:
                continue
            rows.append({
                "id": row_id,
                "permalink": permalink,
                "wysiwyg-intro": col(row, "wysiwyg-intro"),
                "content": col(row, "content"),
                "papernest-faq-answers": col(row, "papernest-faq-answers"),
            })
    return rows


def load_overrides(path: str) -> dict[str, str]:
    overrides = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2 and row[0].strip() and row[1].strip():
                overrides[row[0].strip()] = row[1].strip()
    return overrides


# ---------------------------------------------------------------------------
# Runner principale
# ---------------------------------------------------------------------------

def run(export_path, broken_path, output_dir, only_404, dry_run, overrides_path=None):
    os.makedirs(output_dir, exist_ok=True)

    overrides = {}
    if overrides_path and os.path.exists(overrides_path):
        overrides = load_overrides(overrides_path)
        print(f"Override manuali caricati: {len(overrides)}")

    print(f"[1/4] Carico URL rotte da: {broken_path}")
    broken_urls = load_broken_urls(broken_path, only_404)
    print(f"      -> {len(broken_urls)} URL (escluse asset/immagini)")

    print(f"\n[2/4] Carico export da: {export_path}")
    export_rows = load_export(export_path)
    all_permalinks = [r["permalink"] for r in export_rows]
    print(f"      -> {len(export_rows)} pagine, {len(all_permalinks)} permalink")

    # Soglia auto-approvazione: non richiede verifica umana
    AUTO_APPROVE = {("override", None), ("exact", None)}
    def is_auto(strategy, score):
        if strategy in ("override", "exact"):
            return True
        if strategy == "sibling_slug" and score >= 0.88:
            return True
        if strategy == "suffix_exact" and score >= 0.84:
            return True
        return False

    print(f"\n[3/4] Matching URL rotte -> permalink corretto...")
    permalink_map: dict[str, tuple[str | None, float, str]] = {}
    needs_review_count = 0
    for bad_url in broken_urls:
        best, score, strategy = find_best_permalink(bad_url, all_permalinks, overrides)
        permalink_map[bad_url] = (best, score, strategy)
        if not is_auto(strategy, score):
            needs_review_count += 1
            status = f"[{strategy.upper()}  {score:.2f}]" if best else "[NON TROVATO]"
            print(f"  {status}  {bad_url}")
            if best:
                print(f"      -> {best}")
    auto_count = len(broken_urls) - needs_review_count
    print(f"  --- {auto_count} auto-approvati | {needs_review_count} da verificare ---")

    print(f"\n[4/4] Cerco URL rotte in wyswyg / content / faq...")

    log_rows = []
    import_rows = []

    for page in export_rows:
        row_id = page["id"]
        permalink = page["permalink"]
        updated = {f: page[f] for f in HTML_FIELDS}
        found_any = False

        for bad_url in broken_urls:
            variants = [bad_url]
            decoded = clean_url(unquote(bad_url))
            if decoded != bad_url:
                variants.append(decoded)

            best_permalink, score, strategy = permalink_map[bad_url]

            for field in HTML_FIELDS:
                found_variant = next((v for v in variants if v in updated[field]), None)
                if not found_variant:
                    continue

                anchor = extract_anchor_text(updated[field], found_variant)
                found_any = True

                log_rows.append({
                    "ID": row_id,
                    "Campo": field,
                    "URL in 4xx": bad_url,
                    "URL corretta": best_permalink or "",
                    "Score": f"{score:.2f}" if best_permalink else "",
                    "Strategia": strategy,
                    "Anchor text": anchor,
                    "URL pagina": permalink,
                    "Esito": "rimpiazzato" if best_permalink else "non trovato permalink",
                })

                if best_permalink and not dry_run:
                    for v in variants:
                        updated[field] = updated[field].replace(v, best_permalink)

        if found_any and not dry_run:
            import_rows.append({
                "ID": row_id,
                "wysiwyg-intro": updated["wysiwyg-intro"],
                "Content": updated["content"],
                "papernest-faq-answers": updated["papernest-faq-answers"],
            })

    total = len(log_rows)
    rimpiazzati = sum(1 for r in log_rows if r["Esito"] == "rimpiazzato")
    print(f"\n--- Risultato ---")
    print(f"  Occorrenze trovate : {total}")
    print(f"  Rimpiazzate        : {rimpiazzati}")
    print(f"  Non trovato        : {total - rimpiazzati}")
    print(f"  Pagine modificate  : {len(import_rows)}")

    if dry_run:
        print("\n[DRY RUN] Nessun file scritto.")
        return

    log_fields = ["ID", "Campo", "URL in 4xx", "URL corretta", "Score", "Strategia", "Anchor text", "URL pagina", "Esito"]

    log_path = os.path.join(output_dir, "output_fix_4xx_log.csv")
    with open(log_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=log_fields)
        w.writeheader()
        w.writerows(log_rows)
    print(f"\nFile log    : {log_path} ({total} righe)")

    # File review: solo le righe che richiedono verifica umana
    review_rows = [
        r for r in log_rows
        if not is_auto(r["Strategia"], float(r["Score"]) if r["Score"] else 0.0)
    ]
    review_path = os.path.join(output_dir, "output_fix_4xx_review.csv")
    with open(review_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=log_fields)
        w.writeheader()
        w.writerows(review_rows)
    print(f"File review : {review_path} ({len(review_rows)} righe da verificare)")

    import_path = os.path.join(output_dir, "output_fix_4xx_import.csv")
    with open(import_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["ID", "wysiwyg-intro", "Content", "papernest-faq-answers"])
        writer.writeheader()
        writer.writerows(import_rows)
    print(f"File import : {import_path} ({len(import_rows)} pagine modificate)")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Trova e rimpiazza URL 4xx in wyswyg/content/faq esportati da WP"
    )
    parser.add_argument("--export", required=True, help="CSV export WP (ID, Permalink, Wyswyg, Content, FAQ)")
    parser.add_argument("--broken", required=True, help="CSV Screaming Frog 4xx (Address, Status Code)")
    parser.add_argument("--output", required=True, help="Cartella di output")
    parser.add_argument("--only-404", action="store_true", help="Solo status 404, ignora 400")
    parser.add_argument("--dry-run", action="store_true", help="Stampa match senza scrivere file")
    parser.add_argument("--overrides", help="CSV mapping manuali: URL_4xx, URL_corretta")
    args = parser.parse_args()

    run(
        export_path=args.export,
        broken_path=args.broken,
        output_dir=args.output,
        only_404=args.only_404,
        dry_run=args.dry_run,
        overrides_path=args.overrides,
    )


if __name__ == "__main__":
    main()
