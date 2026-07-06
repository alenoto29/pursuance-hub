#!/usr/bin/env python3
"""
filter_link_pool.py — pre-filtro del link pool per la skill creazione_articoli_da_brief.

PERCHE': link_pool.json (fonte unica di page-checker) ha ~674 entry / ~240 KB.
Caricarlo intero in contesto costa ~60k token per usarne ~10. Questo script lo legge
SEMPRE dal file canonico (mai copia locale, Rule 6), calcola l'overlap fingerprint tra
i termini dell'articolo e ogni entry, e restituisce solo i top-N candidati (~2 KB).

L'overlap diventa COSI' calcolato (deterministico), non stimato a occhio dal modello:
il gate interlinking della Rule 6 (overlap >= 0.60) diventa piu' affidabile, non meno.

USO:
  python filter_link_pool.py --terms "numero verde,assistenza,bolletta,voltura,reclamo" [--top 35] [--pool PATH]
  python filter_link_pool.py --terms-file termini.txt          # un termine/frase per riga

OUTPUT (stdout): tabella markdown dei candidati. L'agente sceglie ~10 e scrive gli anchor,
verificando per-link l'overlap >= 0.60 (definizione L2 di internal-linking-rules.md).
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# Pool canonico di page-checker (fonte unica condivisa). Path relativo a questo script.
DEFAULT_POOL = Path(__file__).resolve().parents[2] / "page-checker" / "references" / "link_pool.json"

# Stopword italiane minime: tolgono rumore senza svuotare le fingerprint corte.
STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "da", "in", "con",
    "su", "per", "tra", "fra", "del", "dello", "della", "dei", "degli", "delle",
    "al", "allo", "alla", "ai", "agli", "alle", "dal", "dalla", "nel", "nella",
    "che", "chi", "cui", "non", "come", "dove", "quando", "piu", "meno", "anche",
    "se", "ma", "o", "e", "ed", "a", "ho", "ha", "hai", "sono", "essere", "fare",
    "tuo", "tua", "tuoi", "mio", "questo", "questa", "quello", "ogni", "tutti",
}


def normalize(text):
    """lowercase, rimuove accenti, splitta in token alfanumerici len>=3, no stopword."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    tokens = re.findall(r"[a-z0-9]+", text)
    return {t for t in tokens if len(t) >= 3 and t not in STOPWORDS}


def main():
    ap = argparse.ArgumentParser(description="Pre-filtro link pool per overlap fingerprint.")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--terms", help="Termini/frasi separati da virgola (heading + KW dell'articolo).")
    src.add_argument("--terms-file", help="File con un termine/frase per riga.")
    ap.add_argument("--top", type=int, default=35, help="Numero di candidati da restituire (default 35).")
    ap.add_argument("--pool", default=str(DEFAULT_POOL), help="Path al link_pool.json canonico.")
    ap.add_argument("--min-overlap", type=float, default=0.30,
                    help="Overlap minimo per comparire tra i candidati (default 0.30; il gate finale resta 0.60 sull'anchor).")
    args = ap.parse_args()

    pool_path = Path(args.pool)
    if not pool_path.exists():
        sys.exit(f"ERRORE: link pool non trovato: {pool_path}\n"
                 f"Rigeneralo da page-checker (scripts/preprocess_link_pool.py) prima di procedere.")

    # Warning pool stale (>30gg) come da Input/dipendenze della SKILL.
    import time
    age_days = (time.time() - pool_path.stat().st_mtime) / 86400
    if age_days > 30:
        print(f"<!-- WARNING: link pool vecchio di {age_days:.0f} giorni (>30). "
              f"Rigeneralo da page-checker per non perdere permalink nuovi. -->", file=sys.stderr)

    data = json.loads(pool_path.read_text(encoding="utf-8"))
    entries = data.get("entries", data if isinstance(data, list) else [])

    if args.terms_file:
        raw = Path(args.terms_file).read_text(encoding="utf-8").splitlines()
    else:
        raw = args.terms.split(",")
    query_terms = set()
    for line in raw:
        query_terms |= normalize(line)
    if not query_terms:
        sys.exit("ERRORE: nessun termine valido in input.")

    ranked = []
    for e in entries:
        fp = {normalize_token(t) for t in e.get("fingerprint", [])}
        fp = {t for t in fp if t}
        if not fp:
            continue
        inter = fp & query_terms
        # overlap = quanta parte della fingerprint dell'entry e' coperta dai termini articolo
        overlap = len(inter) / len(fp)
        if overlap >= args.min_overlap:
            ranked.append((overlap, len(inter), e, sorted(inter)))

    ranked.sort(key=lambda r: (r[0], r[1]), reverse=True)
    ranked = ranked[: args.top]

    if not ranked:
        print("Nessun candidato sopra la soglia. Abbassa --min-overlap o rivedi i termini.")
        return

    print(f"# Candidati interlinking ({len(ranked)} su {len(entries)} entry del pool)\n")
    print("| Overlap | Permalink | Title | Match |")
    print("|---|---|---|---|")
    for overlap, _, e, inter in ranked:
        title = e.get("title", "").replace("|", "\\|")
        print(f"| {overlap:.2f} | {e.get('permalink','')} | {title} | {', '.join(inter)} |")
    print(f"\n<!-- Scegli ~10 link, anchor con overlap >= 0.60 sul testo dell'anchor (L2). "
          f"Niente anchor generici. -->")


def normalize_token(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]", "", t)
    return t if len(t) >= 3 and t not in STOPWORDS else ""


if __name__ == "__main__":
    main()
