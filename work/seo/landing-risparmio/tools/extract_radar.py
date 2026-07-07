"""One-shot extraction of ppn-radar-compare scores from work/seo/x or Y/*/{INTRO,TESTO}.html.

Task 1.3 (add-verivox-comparator): estrae punteggi radar dalle pagine xoy esistenti.
Non tutte le pagine hanno l'aria-label completa (bug editoriale su alcune varianti),
quindi il parsing principale legge i 5 valori numerici dal blocco <text> generato
subito dopo il poligono colorato (ordine fisso: notorieta, servizio_clienti,
prof_luce, prof_gas, ranking - stesso ordine delle etichette assi, verificato contro
le pagine che HANNO l'aria-label completa).

Se un fornitore ha valori discordanti tra pagine diverse, si tiene il valore
di maggioranza e si logga lo scarto (nessun numero inventato: sono tutti letti
dalle pagine sorgente).

Output: curated/radar_scores.json
"""
from __future__ import annotations

import glob
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XOY_DIR = ROOT.parent / "x or Y"
OUT_PATH = ROOT / "curated" / "radar_scores.json"

AXES = ["notorieta", "servizio_clienti", "prof_luce", "prof_gas", "ranking"]

NAME_CANON = {
    "eni plenitude": "Eni Plenitude",
}

CARD_RE = re.compile(
    r'<h3[^>]*ppn-radar-compare__name[^>]*>([^<]+)</h3>.*?<svg[^>]*aria-label="([^"]*)"(.*?)</svg>',
    re.S,
)
VALUE_GROUP_RE = re.compile(r'<g[^>]*font-size="15"[^>]*>(.*?)</g>', re.S)
NUM_TEXT_RE = re.compile(r'<text[^>]*>(\d+)</text>')
ARIA_STATS_RE = re.compile(
    r'NOTORIET[ÀA] BRAND (\d+)%, SERVIZIO CLIENTI (\d+)%, '
    r'PROFONDIT[ÀA] OFFERTE LUCE (\d+)%, PROFONDIT[ÀA] OFFERTE GAS (\d+)%, '
    r'RANKING FORNITORE (\d+)%'
)


def canon(name: str) -> str:
    n = name.strip()
    return NAME_CANON.get(n.lower(), n)


def extract_from_file(path: Path) -> list[tuple[str, tuple[int, ...]]]:
    txt = path.read_text(encoding="utf-8", errors="ignore")
    out = []
    for m in CARD_RE.finditer(txt):
        name = canon(m.group(1))
        aria = m.group(2)
        svg_body = m.group(3)
        stats_m = ARIA_STATS_RE.search(aria)
        if stats_m:
            vals = tuple(int(g) for g in stats_m.groups())
        else:
            group_m = VALUE_GROUP_RE.search(svg_body)
            if not group_m:
                continue
            nums = NUM_TEXT_RE.findall(group_m.group(1))
            if len(nums) < 5:
                continue
            vals = tuple(int(n) for n in nums[:5])
        out.append((name, vals))
    return out


def main() -> None:
    files = sorted(
        glob.glob(str(XOY_DIR / "*" / "INTRO.html")) + glob.glob(str(XOY_DIR / "*" / "TESTO.html"))
    )
    per_provider: dict[str, list[tuple[tuple[int, ...], str]]] = defaultdict(list)
    for f in files:
        for name, vals in extract_from_file(Path(f)):
            per_provider[name].append((vals, f))

    result = {}
    log = []
    for name, occurrences in sorted(per_provider.items()):
        counts = Counter(v for v, _ in occurrences)
        majority_vals, majority_n = counts.most_common(1)[0]
        if len(counts) > 1:
            log.append(
                f"{name}: {len(counts)} valori discordanti su {len(occurrences)} pagine, "
                f"tenuto maggioranza {majority_vals} ({majority_n}/{len(occurrences)})"
            )
        result[name] = dict(zip(AXES, majority_vals))

    out = {
        "_comment": "Punteggi 0-100, source=xoy per tutti (letti da work/seo/x or Y/*/INTRO.html|TESTO.html via tools/extract_radar.py). Fornitori mancanti = nessuna pagina xoy trovata, da derivare in build_comparator_data.py.",
        "collected_at": date.today().isoformat(),
        "source": "xoy",
        "discrepancy_log": log,
        "providers": result,
    }
    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Estratti {len(result)} fornitori -> {OUT_PATH}")
    for line in log:
        print("WARN:", line)


if __name__ == "__main__":
    main()
