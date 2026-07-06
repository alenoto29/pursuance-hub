# Build del grafo per pursuance-hub — trigger "crea il grafo"

Quando Alessandro dice **"crea il grafo"** / "build the graph" / simile (riferito a pursuance-hub), eseguire questa pipeline **senza ri-discutere lo scope** — è già stato deciso il 2026-04-13.

**Scope: backbone strutturale** (non l'intero repo). Solo documenti di navigazione e specifiche skill, non dati operativi.

**Include:**
- Root: `CLAUDE.md`, `contesto_iniziale.md`
- `personal/` (intera — skills, docs, 29/, come-funziona-il-mio-sistema.md)
- Tutti i `**/CLAUDE.md`, `**/SKILL.md`, `**/SPEC.md`, `**/README.md`, `**/PIANO.md` nested
- `personal/skills/ROUTING.md`
- `work/seo/skills/` (skill condivise, contract-checks, input-sanitizer, seo-audit, ecc.)

**Exclude:**
- `work/seo/transcript/` (dati grezzi)
- `graphify-out/` (output, non input)
- `.tmp/`, `__pycache__/`, `.claude/`, `.obsidian/`
- Dati operativi: CSV, XML, PDF generati, output pipeline in `work/seo/*/output/` e simili

**Steps:**

1. Verificare graphify installato: `python3 -c "import graphify"`. Se manca: `pip install graphifyy` (aggiungere `--break-system-packages` su Python di sistema macOS se necessario).
2. Eseguire detect + filtraggio esplicito della file list (non affidarsi solo a detect che scansiona tutto). Chunkare per plugin/progetto e dispatchare subagent `general-purpose` in parallelo — tipicamente 5-8 subagent per questo scope.
3. Usare flag **`--wiki`** per generare `graphify-out/wiki/index.md` (referenziato dalla regola Context Navigation in CLAUDE.md root).
4. Se Alessandro chiede anche Obsidian, usare `--obsidian` e poi normalizzare la canvas:
   ```bash
   python3 personal/tools/fix_obsidian_canvas.py
   ```
   Questo corregge i path file relativi al vault `graphify-out/obsidian`, allarga le card e rimuove le label invasive dagli edge.
5. Dopo il build, committare solo gli output persistenti e syncabili:
   ```bash
   git add graphify-out/graph.json graphify-out/graph.html graphify-out/GRAPH_REPORT.md graphify-out/wiki/
   git commit -m "add: pursuance-hub knowledge graph (backbone)"
   ```
   File per-macchina (`.graphify_python`, `cache/`, `cost.json`, `manifest.json`) sono in `.gitignore` — non verranno aggiunti.

**Estendere lo scope dopo**: se serve anche il contenuto di un progetto specifico, lanciare successivamente `/graphify work/seo/<progetto> --update --wiki` per fare un merge incrementale senza ricostruire da zero.
