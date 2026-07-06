# CLAUDE.md — fornitori-vert audit

Audit decisionale: scelta delle pagine verticali da creare per ogni fornitore energia (es. A2A, Enel, Eni, Iren, Sorgenia, ecc.).

Obiettivo: incrociare dati SEO + GSC per decidere **3-4 pagine per fornitore** (soft cap) tra una rosa di 8 URL candidate. Output = report markdown con motivazioni concrete + kw target per ogni pagina scelta.

## Scope: Pipeline 1 (decision) — Pipeline 2 (template) viene dopo

```
Pipeline 1 (questo CLAUDE.md):
  Ahrefs + GSC export → score + anti-overlap → decision_report.md
                                                       ↓
                                               Human in the loop
                                                       ↓
Pipeline 2 (futuro): template HTML/CSS + brief contenuti per ogni pagina scelta
                                                       ↓
                                                  Final check
```

**Pipeline 1 NON usa business data.** Pagine non ancora create → no dato clicks-to-PPS. Business signal arriva post-go-live (Step 8 revamp: revamp FAQ + contenuti minimi + decisione su quali CTA mettere dove a seconda della pagina). LLM mentions = stessa fase post-go-live, ignorati ora.

## Folder structure

```
work/seo/audit/fornitori-vert/
├── CLAUDE.md                     ← questo file (entry point Pipeline 1)
├── {fornitore}/
│   ├── prompt.md                 ← brief originale Alessandro (opzionale)
│   ├── input/                    ← Alessandro droppa qui gli export
│   │   ├── ahrefs_main_kw.csv
│   │   ├── ahrefs_top2_competitors.csv
│   │   ├── ahrefs_content_gap.csv
│   │   ├── gsc_mother_page.csv          (queries pagina madre, es. /a2a/offerte/)
│   │   └── gsc_supplier_pattern.csv     (queries pattern {fornitore}+offerte/luce/gas/...)
│   └── output/
│       └── decision_report.md    ← output Pipeline 1
```

Nuovo fornitore = nuova cartella `{fornitore}/` con `input/` + `output/`. Naming cartella: lowercase, slug fornitore (`a2a`, `enel`, `eni`, `iren`, `sorgenia`, `octopus`, `plenitude`, ...).

## Input — file e formato

| File | Source | Contenuto |
|---|---|---|
| `ahrefs_main_kw.csv` | Ahrefs Organic Keywords (filtro: query con `{fornitore}`) | Keyword, Volume, KD, Position, URL |
| `ahrefs_top2_competitors.csv` | Ahrefs Competing Domains o SERP overview | Top 2 SERP per main kw → **fissi: segugio.it + facile.it** |
| `ahrefs_content_gap.csv` | Ahrefs Content Gap (input domini: papernest.it vs segugio.it + facile.it) | Keyword, Volume, KD, papernest rank, segugio rank, facile rank |
| `gsc_mother_page.csv` | GSC Performance → filter Page = `/{fornitore}/offerte/` (se esiste) | Query, Clicks, Impressions, CTR, Position |
| `gsc_supplier_pattern.csv` | GSC Performance → filter Query contains `{fornitore}` | Query, Clicks, Impressions, CTR, Position |

**Pagina madre `/{fornitore}/offerte/`:** alcuni fornitori non hanno mother page indicizzata. Se `gsc_mother_page.csv` manca o vuoto → segnalare in report, procedere solo con `gsc_supplier_pattern.csv`. Per **A2A**: solo `/a2a/offerte/` esiste già (resto da creare).

## Candidate URLs (rosa di 8)

```
1. /{fornitore}/offerte/luce/
2. /{fornitore}/offerte/luce/prezzo-fisso/
3. /{fornitore}/offerte/luce/prezzo-variabile/
4. /{fornitore}/offerte/gas/
5. /{fornitore}/offerte/gas/prezzo-fisso/
6. /{fornitore}/offerte/gas/prezzo-variabile/
7. /{fornitore}/offerte/prezzo-fisso/
8. /{fornitore}/offerte/prezzo-variabile/
```

**Extra-list opportunity:** se i dati indicano un'altra URL ad alto potenziale (es. `/{fornitore}/offerte/dual/`, `/{fornitore}/offerte/business/`), segnalarla in fondo al report come "opportunità fuori-lista" — non sostituisce le 3-4 in-list.

## Stop-list GSC (escludere queste query dal pattern matching)

Query con `{fornitore}` ma intent NON commerciale → escludere:
- `lavoro {fornitore}`, `posizioni aperte {fornitore}`
- `bolletta {fornitore}`, `pagamento {fornitore}`, `paga bolletta {fornitore}`
- `area clienti {fornitore}`, `accedi {fornitore}`, `login {fornitore}`
- `numero verde {fornitore}`, `contatti {fornitore}`, `assistenza {fornitore}`
- `disdetta {fornitore}`, `recesso {fornitore}`

Pattern di interesse (KEEP): query che contengono almeno uno di `offert|tariff|prezzo|luce|gas|dual|fisso|variabile|kwh|costo`.

## Logica decisionale

### Scoring formula (per ogni candidate URL)

Per ogni URL della rosa, raggrupiamo le kw rilevanti (main kw + content gap kw + GSC query) e calcoliamo:

```
score(URL) = sum_over_kw(
    opportunity(kw)
  + gsc_boost(kw)
  + intent_bonus(URL)
)

opportunity(kw)   = Volume * (100 - KD) / 100
gsc_boost(kw)     = Impressions / 10           (peso GSC = traffico già intercettato)
intent_bonus(URL):
  prezzo-fisso / prezzo-variabile (URL 2,3,5,6,7,8)  → +20% sul totale (intent transazionale forte)
  luce / gas    (URL 1, 4)                            → +10%
```

**Mappatura kw → URL** (regola di assegnazione):
- Query contiene `prezzo fisso` o `tariffa fissa` → URL prezzo-fisso (vincolo: scegliere se luce/gas presente nel matching, altrimenti generica)
- Query contiene `prezzo variabile` o `mercato libero variabile` → URL prezzo-variabile
- Query contiene `luce` (no fisso/variabile) → URL `/luce/`
- Query contiene `gas` (no fisso/variabile) → URL `/gas/`
- Query brand+offerte generica (`a2a offerte`) → mother page (no candidate)

### Anti-overlap rule (orizzontale)

**Definizione overlap orizzontale:** stessa categoria, granularità che si sovrappone.
- `/luce/` vs `/luce/prezzo-fisso/` = parent/child verticale (gestito sotto)
- `/luce/prezzo-fisso/` + `/prezzo-fisso/` = overlap orizzontale (entrambe coprono "prezzo fisso", una luce-specific, una cross-categoria) → **scegliere una sola**

**Regola:**
- Mai 2 candidate con kw set sovrapposto > 30% (Jaccard sulle kw target)
- Se overlap → tieni quella con score più alto, descarta l'altra
- Eccezione: se la più specifica (`/luce/prezzo-fisso/`) ha score < 70% della generica (`/prezzo-fisso/`), tieni la generica

### Anti-cannibalization (parent/child verticale)

`/luce/` parent di `/luce/prezzo-fisso/` + `/luce/prezzo-variabile/`. Sceglierle insieme rischia cannibalizzazione (memory: caso `/offerte-luce-prezzo-fisso/` vs `/offerte-luce/`).

**Regola di scelta:**
- Se `score(parent_luce) > score(child_fisso) + score(child_variabile)` → tieni **solo parent**
- Se `score(child_fisso) > 0.6 * score(parent_luce)` AND `score(child_variabile) > 0.6 * score(parent_luce)` → tieni **i 2 figli, no parent** (split su intent specifico)
- Altrimenti → tieni parent + figlio più forte (1 dei 2), no l'altro figlio
- Mai parent + entrambi i figli

Stessa regola per `/gas/` parent.

### Constraint pagine

- **Soft cap 3-4 pagine per fornitore.** Se solo 2 hanno score sopra soglia → ne suggerisci 2 spiegando perché le altre non valgono lo sforzo.
- **Pagina esistente:** se `/{fornitore}/offerte/` (mother) esiste già, NON conta nel cap (è la madre, non candidate).
- **Soglia minima score:** opportunity totale > 500 (somma kw assegnate × volume × KD-discount) — sotto soglia = "non ne vale la pena".

## Output format

File: `{fornitore}/output/decision_report.md`

Struttura:

```markdown
# Decision report — {fornitore}

**Data:** YYYY-MM-DD
**Fornitore:** {nome}
**Pagine consigliate:** N (di 8 candidate)

## TL;DR
- Pagina 1: `URL` — score X — perché in 1 riga
- Pagina 2: ...
- Pagina 3: ...

## Dati input
- Ahrefs: N kw analizzate (volume tot X, KD medio Y)
- GSC mother page: N query (clicks tot, impressions tot)
- GSC supplier pattern: N query
- Top 2 competitors: segugio.it, facile.it

## Scoring per candidate URL

| URL | Score | Volume tot kw | KD medio | GSC impressions | Verdict |
|---|---|---|---|---|---|
| /a2a/offerte/luce/ | 1240 | 8800 | 32 | 1200 | ✅ TIENI |
| /a2a/offerte/luce/prezzo-fisso/ | 980 | 4200 | 28 | 600 | ✅ TIENI |
| /a2a/offerte/luce/prezzo-variabile/ | 220 | 800 | 35 | 100 | ❌ SCARTA — sotto soglia |
| ... | ... | ... | ... | ... | ... |

## Pagine scelte (con motivazione)

### 1. `/a2a/offerte/luce/`
- **Score:** 1240
- **Main kw:** `a2a offerte luce` (vol 1900, KD 28)
- **Kw target secondarie:**
  - `tariffe luce a2a` (vol 480, KD 22)
  - `a2a energia offerte luce` (vol 320, KD 25)
- **Content gap vs segugio + facile:** N kw dove competitor rankano e papernest no
- **GSC opportunity:** N query con impressions > X e position > 10 (rankiamo già ma in pagina 2-3)
- **Intent:** transazionale, brand+categoria
- **Perché tieni:** [motivazione concreta in 2-3 righe]

### 2. ... (idem)

## Pagine scartate (con motivo)

- `/a2a/offerte/luce/prezzo-variabile/` — score 220 sotto soglia 500. Mercato variabile poco cercato per A2A (volume scarso). Non vale lo sforzo.
- `/a2a/offerte/gas/prezzo-fisso/` — overlap orizzontale > 30% con `/a2a/offerte/prezzo-fisso/` (kw `prezzo fisso a2a` shared). Scarta in favore della cross-categoria.
- ...

## Extra-list opportunity (se rilevata)

- `/{fornitore}/offerte/dual/` — vol X, KD Y. Da considerare per Pipeline 2 (fuori scope rosa di 8).

## Note Pipeline 2

- Per `/a2a/offerte/luce/` → focus template: tabella offerte + comparatore + FAQ "quanto costa luce A2A"
- ...
```

## Workflow esecuzione

Quando Alessandro dice "audit fornitore X":

1. Verifica `{fornitore}/input/` esista con i 5 CSV (chiedere se mancanti)
2. Carica + sanitizza CSV (input-sanitizer skill se untrusted)
3. Applica stop-list GSC
4. Mappa ogni kw → URL candidate (regola di assegnazione)
5. Calcola score per ogni URL
6. Applica anti-overlap orizzontale + anti-cannibalization parent/child
7. Filtra per soglia minima
8. Genera `output/decision_report.md`
9. Mostra TL;DR ad Alessandro per human-in-the-loop review

## Note future (Pipeline 2 — fuori scope ora)

- Template HTML/CSS per ogni tipologia URL (luce, gas, prezzo-fisso, ecc.)
- Brief contenuti (intro + sezioni H2 + FAQ)
- Decisione CTA: tipo (numero verde vs simulatore) + posizionamento → richiede dato clicks-to-PPS post-launch
- LLM mentions tracking via llm-query (solo dopo go-live + revamp)

## Convenzioni

- Date: `YYYY-MM-DD` assoluto (mai relativo)
- Output sempre in `output/` (mai in root del fornitore)
- Mai modificare CSV in `input/` (immutabili — Alessandro li aggiorna manualmente)
- Mai sforare il soft cap di 4 pagine senza motivazione esplicita
