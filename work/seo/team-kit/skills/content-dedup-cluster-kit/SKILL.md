---
name: content-dedup-cluster-kit
description: "Macro skill team-kit per auditare e orchestrare cluster di differenziazione contenuti: pag-verticali-offerte, X-or-Y e sito/all-pages. Quantifica duplicazione su testo, heading, grassetti e anchor; richiama checker locali e produce report batch per cluster."
---

# Content Dedup Cluster Kit

Macro skill unica per i controlli di duplicazione/differenziazione contenuti. Usala quando serve auditare un cluster, sotto-cluster o tutte le pagine del sito per capire quanto gli articoli, schede e offerte sono simili tra loro.

Ogni script esegue anche un controllo finale `Italian Proofreader QA` sull'output generato, caricando le reference interne del kit (`references/clusters.md` e `references/italian-proofreader.md`). Il QA segnala accenti/registro senza modificare contenuti sorgente, prezzi, CTA, fonti o citazioni.

Il macro runner chiude sempre con `Page Checker Gate`, basato su `references/page-checker.md`. Se vengono passati URL live con `--page-check-url`, il gate fetch-a le pagine e controlla heading, rischio fact-check e qualità italiano. Se non ci sono URL, il report deve dichiarare `MANUAL_REQUIRED` prima della consegna editoriale.

## Cluster inclusi

| Cluster | Scope default | Checker |
|---|---|---|
| `pvo` | `work/seo/pag-verticali-offerte` | `scripts/check_pvo_similarity.py` |
| `xy` | `work/seo/x or Y` | `scripts/check_xy_similarity.py` |
| `site` | `work` | `scripts/check_site_similarity.py` |
| `all` | tutti i precedenti | `scripts/run_content_dedup_cluster.py` |

Script condiviso:

| File | Scopo |
|---|---|
| `scripts/proofread_output.py` | QA italiano finale per report, stdout/stderr e payload JSON |
| `scripts/page_checker_gate.py` | Ultimo gate page-checker su report e URL live opzionali |

## Regole manager integrate

- Una macro per progetto/cluster, richiamabile anche in batch.
- Misurare non solo paragrafi, ma anche **grassetti, parole usate, link e anchor text** dove il parser li supporta.
- I primi **2/3 H2** possono restare invariati se servono per search intent e UX.
- Dal terzo H2 in poi ruotare ordine, taglio, esempi, casi d'uso e profondità.
- Il focus resta sulla scrittura: ritmo, lessico, frasi, transizioni, bold e anchor.

## Comandi

Audit di tutti i cluster:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster all
```

Solo X-or-Y:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster xy --mode text
```

Solo pag-verticali-offerte:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py --cluster pvo
```

Solo sito o cartella custom:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster site \
  --root work/seo/pag-verticali-offerte \
  --include-dirs fornitori-vert,offerte-vert,pages,output
```

Con page-checker su URL live:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster site \
  --root work/seo/export-sito \
  --page-check-url https://www.example.com/pagina/
```

## Output

- Report markdown in `skills/content-dedup-cluster-kit/reports/`.
- Exit code `1` se almeno un cluster fallisce.
- JSON interno prodotto dai checker e sintetizzato dal macro runner.
- Sezione finale `Italian Proofreader QA` nei report markdown.
- Campo `italian_proofreader` nei JSON dei checker, salvo `--skip-proofread-output`.
- Ultima sezione `Page Checker Gate` nei report del macro runner.

## Quando richiamare cosa

- Usa `--cluster pvo` per verticali offerte/fornitori energia.
- Usa `--cluster xy` per pagine comparative `X o Y`.
- Usa `--cluster site` per audit trasversali su export, articoli, schede e offerte.
- Usa `--cluster all` quando vuoi una fotografia completa, accettando tempi e output maggiori.

## QA Gates

| Check | Target |
|---|---|
| Text 4-gram Jaccard | `<= 0.15` |
| Difference | `>= 0.85` |
| Heading sequence | `<= 0.55` dove disponibile |
| Bold similarity | `<= 0.35` dove disponibile |
| Anchor similarity | `<= 0.35` dove disponibile |
| Italian Proofreader QA | PASS o finding espliciti nel report |
| Page Checker Gate | Ultimo blocco: PASS/WARN/FAIL o MANUAL_REQUIRED se manca URL live |
