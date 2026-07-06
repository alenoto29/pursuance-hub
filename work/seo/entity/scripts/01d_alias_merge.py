"""Step 01d — morning-after: parsa output DeepSeek + merge in overrides yaml.

Legge `work/seo/operating-system/night-runs/<date>/raw/*.txt`, estrae alias proposti,
filtra (no nomi altri fornitori, no concetti generici, no duplicati), e fa
PROPOSTA di merge in `fornitori_aliases_overrides.yaml`. NON sovrascrive auto:
scrive un diff in `<folder>/proposed_overrides.yaml` + report `merge_report.md`.

Workflow: Alessandro legge proposta → cancella alias errati → conferma → script
fa merge effettivo con `--apply`.

Usage:
  python3 scripts/01d_alias_merge.py <YYYY-MM-DD>          # dry-run, produce proposta
  python3 scripts/01d_alias_merge.py <YYYY-MM-DD> --apply  # merge effettivo
"""
import pathlib
import re
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
FORN_OVERRIDES = DATA_DIR / "fornitori_aliases_overrides.yaml"
NIGHTRUN_ROOT = ENTITY_DIR.parent.parent / "work" / "operating-system" / "night-runs"

# Stop-list: parole comuni che DeepSeek a volte include per errore.
STOPLIST = {
    "energia", "gas", "luce", "fornitore", "fornitori", "tariffa", "tariffe",
    "offerta", "offerte", "mercato", "libero", "tutelato", "fisso", "variabile",
    "casa", "famiglia", "azienda", "business", "italia", "italiana", "italiano",
    "spa", "s.p.a.", "srl", "s.r.l.", "scrl", "scarl",
}

# Sub-string keyword che indicano frase NON-brand (contatti, recensioni, store, ecc.)
NOISE_KEYWORDS = {
    "contatti", "contatto", "reclami", "reclamo", "disdetta", "area clienti",
    "recensioni", "opinioni", "store", "negozio", "punto vendita", "punti vendita",
    "flagship", "numero verde", "assistenza", "indirizzo", "telefono",
    "attenzione", "occorrenze", "occorrenza", "appears", "various contexts",
    "capital", "accent", "appears many", "two times", "many times", "una volta",
    "diverse", "section with",
}

# Pattern garbage (regex) — skippa se match
GARBAGE_PATTERNS = [
    re.compile(r"\$IT_.+_\$|\$IT_.+\$"),         # WP placeholder $IT_xxx_$
    re.compile(r"[@]"),                            # @handle / email
    re.compile(r"\."),                             # contiene punto (URL/dominio/email)
    re.compile(r"\""),                             # virgolette interne (output sporco)
    re.compile(r"\?"),                             # domande/interrogativi
    re.compile(r"\("),                             # parentesi (commenti)
]

# Pattern troppo corti / numeri only sono garbage
MIN_ALIAS_LEN = 2
MAX_ALIAS_LEN = 60


_ANSI_RE = re.compile(r"\x1b\[[\?0-9;]*[a-zA-Z]|\x1b\[K|\x1b\][^\x07]*\x07")
_THINK_END = re.compile(r"\.\.\.\s*done thinking\.?", re.IGNORECASE)


def _clean_streaming(raw_text):
    """Strip ANSI escape codes + ricostruisce chunks streaming spezzati.

    Output DeepSeek-via-ollama-run contiene spinner ANSI + chunk streaming token
    a token. Es: 'Energ\x1b[?25l\x1b[?25hia' → 'Energia'.
    Inoltre il modello stampa chain-of-thought prima della risposta, terminato
    da '...done thinking.'. Tagliamo lì.
    """
    text = _ANSI_RE.sub("", raw_text)
    # Cursor backtrack: \x1b[NN^[K patterns già rimossi sopra; resta solo testo
    m = _THINK_END.search(text)
    if m:
        text = text[m.end():]
    return text


def parse_output(raw_text):
    """Estrae alias candidati dall'output DeepSeek. Tollerante: una variante per riga,
    strippa bullet/quote/numeri di lista se presenti."""
    aliases = []
    text = _clean_streaming(raw_text)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Strip bullet/number-list prefix. Richiede separatore (.|)|space) per
        # evitare di strippare cifre iniziali del nome (es. "4G Energia").
        line = re.sub(r"^([-*•]\s+|\d+[\.\)]\s+)", "", line)
        line = line.strip("\"'`")
        if not line:
            continue
        if len(line) < MIN_ALIAS_LEN or len(line) > MAX_ALIAS_LEN:
            continue
        # Skip frasi (presumibilmente spiegazioni)
        if line.count(" ") > 4:
            continue
        # Skip se contiene caratteri sospetti (link, html, ecc.)
        if any(c in line for c in "<>{}[]|\\"):
            continue
        # Skip righe che sembrano frasi italiane di spiegazione (es. "Ecco i risultati:")
        if line.endswith(":") or line.endswith("."):
            continue
        aliases.append(line)
    return aliases


def filter_aliases(aliases, slug, all_slugs):
    """Filtra: stop-list, noise keyword, garbage pattern, alias di altri fornitori, dedup."""
    seen = set()
    out = []
    other_slugs_words = set()
    for s in all_slugs:
        if s != slug:
            for w in s.split("-"):
                other_slugs_words.add(w.lower())
    for a in aliases:
        key = a.lower()
        if key in seen:
            continue
        seen.add(key)
        if key in STOPLIST:
            continue
        # Skip se è esattamente una parola di altro slug (es. "enel" quando processi "edison")
        if key in other_slugs_words and key not in slug.split("-"):
            continue
        # Noise keyword (sub-string)
        if any(nw in key for nw in NOISE_KEYWORDS):
            continue
        # Garbage pattern regex
        if any(p.search(a) for p in GARBAGE_PATTERNS):
            continue
        # Skip se inizia con minuscola E non è acronimo conosciuto (es. "axpoitalia", "metenergiaitalia")
        # → probabili token URL/slug interni, non brand display name
        if a[0].islower() and not re.match(r"^[a-z]\d", a):
            continue
        out.append(a)
    # Ordina longest-first per match priority
    out.sort(key=lambda a: -len(a))
    return out


def build_proposal(folder, overrides, all_slugs):
    raw_dir = folder / "raw"
    if not raw_dir.exists():
        print(f"ERRORE: {raw_dir} mancante — lanciato run_all.sh?", file=sys.stderr)
        sys.exit(1)

    proposal = {}
    skipped = []
    for raw_path in sorted(raw_dir.glob("*.txt")):
        slug = raw_path.stem
        raw = raw_path.read_text(encoding="utf-8")
        candidates = parse_output(raw)
        filtered = filter_aliases(candidates, slug, all_slugs)
        existing = set(a.lower() for a in overrides.get(slug, []))
        new_aliases = [a for a in filtered if a.lower() not in existing]
        if not new_aliases:
            skipped.append(slug)
            continue
        merged = (overrides.get(slug, []) or []) + new_aliases
        # Dedup preservando ordine
        seen_l = set()
        deduped = []
        for a in merged:
            if a.lower() not in seen_l:
                seen_l.add(a.lower())
                deduped.append(a)
        # Sort longest-first
        deduped.sort(key=lambda a: -len(a))
        proposal[slug] = deduped
    return proposal, skipped


def write_proposal(folder, proposal, skipped):
    out_yaml = folder / "proposed_overrides.yaml"
    out_yaml.write_text(yaml.safe_dump(proposal, allow_unicode=True, sort_keys=True),
                        encoding="utf-8")
    report = [
        f"# Alias enrichment report — {folder.name}",
        "",
        f"- Fornitori con nuovi alias: **{len(proposal)}**",
        f"- Skip (no nuovi alias / output vuoto): {len(skipped)}",
        "",
        "## Review",
        "",
        f"Apri `{out_yaml.name}`, cancella alias errati riga per riga, salva.",
        "Poi:",
        "",
        "```",
        f"python3 work/seo/entity/scripts/01d_alias_merge.py {folder.name} --apply",
        "```",
        "",
        "## Diff sintetico",
        "",
    ]
    for slug, aliases in sorted(proposal.items()):
        report.append(f"- **{slug}**: {len(aliases)} alias totali → `{', '.join(aliases[:8])}{'...' if len(aliases) > 8 else ''}`")
    (folder / "merge_report.md").write_text("\n".join(report), encoding="utf-8")
    return out_yaml


def apply_merge(folder, overrides):
    proposed_path = folder / "proposed_overrides.yaml"
    if not proposed_path.exists():
        print(f"ERRORE: {proposed_path} mancante — esegui prima dry-run.", file=sys.stderr)
        sys.exit(1)
    proposed = yaml.safe_load(proposed_path.read_text(encoding="utf-8")) or {}
    merged = dict(overrides)
    for slug, aliases in proposed.items():
        merged[slug] = aliases
    # Backup
    backup = FORN_OVERRIDES.with_suffix(".yaml.bak")
    backup.write_text(FORN_OVERRIDES.read_text(encoding="utf-8"), encoding="utf-8")
    # Write merged
    header = FORN_OVERRIDES.read_text(encoding="utf-8").split("\n\n", 1)[0] + "\n\n"
    body = yaml.safe_dump(merged, allow_unicode=True, sort_keys=True)
    FORN_OVERRIDES.write_text(header + body, encoding="utf-8")
    print(f"  merged: {len(proposed)} fornitori aggiornati")
    print(f"  backup: {backup}")
    print(f"  riesegui: python3 scripts/01b_knowledge_graph.py && python3 scripts/03_viz.py")


def main():
    if len(sys.argv) < 2:
        print("usage: 01d_alias_merge.py <YYYY-MM-DD> [--apply]", file=sys.stderr)
        sys.exit(2)
    date_str = sys.argv[1]
    apply = "--apply" in sys.argv

    folder = NIGHTRUN_ROOT / date_str
    if not folder.exists():
        print(f"ERRORE: folder {folder} non esiste.", file=sys.stderr)
        sys.exit(1)

    overrides = yaml.safe_load(FORN_OVERRIDES.read_text(encoding="utf-8")) or {}

    if apply:
        apply_merge(folder, overrides)
        return

    # Dry-run: build proposal
    fornitori_map_path = DATA_DIR / "fornitori_map_v2.json"
    import json
    fornitori_map = json.loads(fornitori_map_path.read_text(encoding="utf-8"))
    all_slugs = {f["fornitore"] for f in fornitori_map["fornitori"]}

    proposal, skipped = build_proposal(folder, overrides, all_slugs)
    out_yaml = write_proposal(folder, proposal, skipped)
    print(f"Step 01d — proposta merge alias ({date_str})")
    print(f"  fornitori con nuovi alias: {len(proposal)}")
    print(f"  skip (no nuovi alias): {len(skipped)}")
    print(f"  -> {out_yaml}")
    print(f"  -> {folder / 'merge_report.md'}")
    print(f"  review + apply: python3 scripts/01d_alias_merge.py {date_str} --apply")


if __name__ == "__main__":
    main()
