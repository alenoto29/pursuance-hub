"""Step 01c — prepara prompt DeepSeek per arricchimento alias fornitori.

Per ogni Fornitore (madre cluster), estrae sample body (madre + N sottopagine)
e scrive un prompt deterministico che chiede a DeepSeek: "lista TUTTI i modi in
cui questo fornitore viene scritto nel testo (acronimi, varianti, brand)".

NIENTE classificazione, NIENTE NER open-set: solo enumerazione varianti
ortografiche (task deterministico, basso rischio mislabel — vedi memory
feedback_llm_scraping_anti_pattern.md + CLAUDE.md entity §Model-routing).

Output: night-run folder con un .txt prompt per fornitore + manifest + launcher
script bash. Lanciare di notte con il launcher.

Input:
  data/fornitori_map_v2.json
  data/fornitori_aliases_overrides.yaml  (per skip fornitori già curati)
  export/export 14_5 - Sheet1.csv
Output:
  work/seo/operating-system/night-runs/YYYY-MM-DD/
    config.md
    prompts/<slug>.txt    × N fornitori
    run_all.sh            (launcher: itera + ollama run)
    raw/                  (creata vuota, riempita dal run)
"""
import csv
import datetime
import io
import pathlib
import sys

import yaml
from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
EXPORT_CSV = ENTITY_DIR / "export" / "export 14_5 - Sheet1.csv"
FORN_OVERRIDES = DATA_DIR / "fornitori_aliases_overrides.yaml"
NIGHTRUN_ROOT = ENTITY_DIR.parent.parent / "work" / "operating-system" / "night-runs"

OLLAMA_MODEL = "deepseek-v4-flash:cloud"  # tag Ollama cloud (verificato 2026-05-19)
SAMPLE_CHARS = 8000  # taglio body per non sforare context model
N_SOTTOPAGINE = 2  # quante sottopagine includere oltre madre

csv.field_size_limit(sys.maxsize)


def parse_records(csv_text):
    if csv_text.startswith("﻿"):
        csv_text = csv_text[1:]
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    header = [h.strip().lower() for h in rows[0]]
    col = {n: i for i, n in enumerate(header) if n}
    out = {}
    for row in rows[1:]:
        if len(row) <= max(col["id"], col["content"], col["permalink"]):
            continue
        out[row[col["id"]].strip()] = row[col["content"]]
    return out


def html_to_text(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


PROMPT_TEMPLATE = """Sei un assistente deterministico per task di ortografia.
NON devi classificare, NON devi inferire, NON devi inventare. Solo enumerare.

Task: data una pagina web italiana sul fornitore di energia "{display_name}"
(slug interno: "{slug}"), elenca TUTTI i modi in cui questo fornitore viene
scritto LETTERALMENTE nel testo qui sotto.

Includi:
- Nome completo (es. "{display_name}")
- Acronimi (es. "A2A", "ENI", "ENEL")
- Varianti commerciali (es. "{display_name} Energia", "{display_name} Luce e Gas")
- Brand alternativi se citati nel testo (es. "Plenitude" per Eni Plenitude)

NON includere:
- Nomi di altri fornitori
- Concetti generici ("mercato libero", "tariffa", ecc.)
- Varianti che NON compaiono letteralmente nel testo

Formato output: una variante per riga, niente bullet, niente quote, niente
spiegazioni. Solo le stringhe esatte trovate nel testo.

--- TESTO ---
{body_text}
--- FINE TESTO ---

Output (una variante per riga):
"""


def build_prompts(fornitori_map, body_by_id, overrides):
    prompts = []
    for f in fornitori_map["fornitori"]:
        slug = f["fornitore"]
        if slug in overrides:
            # già curato a mano: skip per non sprecare run
            continue
        madre_id = f["madre_id"]
        if not madre_id:
            continue
        madre_body = html_to_text(body_by_id.get(madre_id, ""))
        # Aggiungi sample N sottopagine
        sotto_ids = [
            n["id"] for n in fornitori_map["nodes"]
            if n["fornitore"] == slug and n["role"] == "sottopagina"
        ][:N_SOTTOPAGINE]
        sotto_bodies = [html_to_text(body_by_id.get(sid, "")) for sid in sotto_ids]
        combined = (madre_body + " ".join(sotto_bodies))[:SAMPLE_CHARS]
        if len(combined.strip()) < 100:
            continue  # body troppo piccolo, skip
        display_name = slug.replace("-", " ").title()
        prompts.append({
            "slug": slug,
            "display_name": display_name,
            "prompt": PROMPT_TEMPLATE.format(
                display_name=display_name, slug=slug, body_text=combined),
        })
    return prompts


def write_nightrun(prompts, run_date):
    folder = NIGHTRUN_ROOT / run_date.isoformat()
    (folder / "prompts").mkdir(parents=True, exist_ok=True)
    (folder / "raw").mkdir(parents=True, exist_ok=True)

    for p in prompts:
        (folder / "prompts" / f"{p['slug']}.txt").write_text(p["prompt"], encoding="utf-8")

    # Config doc
    config = f"""# Night-run {run_date.isoformat()} — entity alias enrichment

Task: arricchire `work/seo/entity/data/fornitori_aliases_overrides.yaml` con varianti
ortografiche dei fornitori (NER deterministico, no classification).

Trigger: ADR `vault/decisions/2026-05-19_entity-compara-cross-cluster-kg.md` D3.

Prompts: {len(prompts)} fornitori (skip {len(prompts)}+ già curati in overrides).
Model: {OLLAMA_MODEL}
Sample: madre body + {N_SOTTOPAGINE} sottopagine, max {SAMPLE_CHARS} char.

Launch:
```
cd {folder}
bash run_all.sh
```

Morning-after:
```
cd {ENTITY_DIR}
python3 scripts/01d_alias_merge.py {run_date.isoformat()}
python3 scripts/01b_knowledge_graph.py   # rebuild KG con alias arricchiti
python3 scripts/03_viz.py                # rebuild viz
```
"""
    (folder / "config.md").write_text(config, encoding="utf-8")

    # Launcher bash
    launcher = f"""#!/bin/bash
# Night-run launcher — itera prompts/ e salva output in raw/.
# Lanciare prima di dormire. Tempo stimato: ~{len(prompts) * 30}s ({len(prompts)} fornitori × ~30s).
set -e
cd "$(dirname "$0")"
for p in prompts/*.txt; do
    slug=$(basename "$p" .txt)
    out="raw/$slug.txt"
    if [ -f "$out" ]; then
        echo "[skip] $slug (output già esistente)"
        continue
    fi
    echo "[run] $slug"
    ollama run {OLLAMA_MODEL} < "$p" > "$out" 2>&1
done
echo "DONE — $(ls raw/ | wc -l) output in raw/"
"""
    launcher_path = folder / "run_all.sh"
    launcher_path.write_text(launcher, encoding="utf-8")
    launcher_path.chmod(0o755)

    return folder


def main():
    print("Step 01c — prepara night-run alias enrichment")
    if not EXPORT_CSV.exists() or not FORN_OVERRIDES.exists():
        print("ERRORE: input mancante.", file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(DATA_DIR / "fornitori_map_v2.json")
    overrides = yaml.safe_load(FORN_OVERRIDES.read_text(encoding="utf-8")) or {}
    body_by_id = parse_records(EXPORT_CSV.read_text(encoding="utf-8"))

    prompts = build_prompts(fornitori_map, body_by_id, overrides)
    run_date = datetime.date.today()
    folder = write_nightrun(prompts, run_date)

    print(f"  {len(prompts)} prompts (skip {len(overrides)} già curati)")
    print(f"  folder: {folder}")
    print(f"  launch: cd {folder} && bash run_all.sh")
    print(f"  morning: python3 scripts/01d_alias_merge.py {run_date.isoformat()}")


if __name__ == "__main__":
    main()
