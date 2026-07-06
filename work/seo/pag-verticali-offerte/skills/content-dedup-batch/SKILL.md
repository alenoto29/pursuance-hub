---
name: content-dedup-batch
description: "Audit + auto-fix duplicate content su batch (anche casuali) di pagine pag-verticali-offerte. Misura 4-gram Jaccard sui <p>, riscrive paragrafi nonsense in italiano corretto, diversifica boilerplate finche similarity <= 0.15 (diff >= 85%). Trigger: 'check duplicate', 'differenziazione batch', 'audit dedup', 'fixa contenuto duplicato'"
---

# Content Dedup Batch — audit + auto-fix duplicate content

Pipeline single-command: prendi N pagine (random o tutte) sotto `work/seo/pag-verticali-offerte/`, misura quanto si assomigliano sui `<p>` editoriali, riscrivi le frasi gibberish in italiano corretto, diversifica il boilerplate ripetuto cross-fornitore/cross-axis, rimisura. Stop quando ogni coppia ha `similarity <= 0.15` o quando il budget di iterazioni e esaurito.

## Intent

- **Obiettivo**: ogni coppia di pagine nel batch ha `<p>` content >= 85% diverso (4-gram Jaccard <= 0.15), senza toccare prezzi/ARERA/CTA/citazioni utente
- **Ottimizza per**: idempotenza (re-run sicuro), riproducibilita (hash deterministico per scelta varianti), zero rischio SEO (no shenanigans di rewriting che alterano fatti)
- **Sacrifica**: copertura semantica perfetta — la skill diversifica wording, non riscrive il piano editoriale della pagina
- **Successo**: report finale dichiara `PASS` su `<p>` metric per ogni coppia del batch; nessun residuo gibberish; nessun prezzo/CTA/quote utente modificato
- **Fallimento**: report `FAIL` con coppie >0.15 dopo iterazioni, oppure script che modifica `<strong>` con prezzo, `<a href="tel:">`, o paragrafi `class="pvo-carousel-text"`/`class="pvf-quote"`

## Gotchas

- **Mai parafrasare le citazioni utente**: paragrafi `class="pvo-carousel-text"`, `class="quote"`, `class="pvf-quote"` sono commenti Reddit/YouTube verbatim. Se causano matching, segnalare ma non riscrivere. Da skill della checker: "Citazioni/commenti reali possono restare identici se sono fonti utente; se causano match, segnalarlo invece di parafrasarle"
- **Mai modificare dati ARERA / prezzi**: `<p>` che contengono `<strong>` / `<b>` / `€` / `kWh` / `Smc` / `IVA` / codici offerta sono saltati di default. Verificare nello script che il filtro sia attivo prima di lanciare in produzione
- **`<li>` non sono `<p>`**: la user-spec parla di `<p>`, ma il page checker ufficiale misura tutto il visible text (incluso `<li>` e `<td>`). Se serve PASS anche sul checker ufficiale, includere `<li>` come tag di rewriting esplicitamente
- **Idempotenza via hash deterministico**: le varianti vengono scelte tramite `sha1(brand, axis, classe, idx_paragrafo, slot)`. Re-run produce lo stesso output. NON randomizzare con `random.random()` senza seed
- **Nonsense italiano leftover**: il generator originale produce frasi come "Edison gas analizza metano famiglia; Edison gas porta PDR; ...". Vanno detectate via regex specifiche (vedi `scripts/rewrite_nonsense_italian.py`) e riscritte in italiano corretto PRIMA della diversificazione lessicale
- **Subset per file**: senza subset random per (brand, axis), due brand allo stesso axis pescano da tutto il pool e collidono sul 60% delle varianti. Usare `random.Random(seed).sample(pool, k)` con `k = len(pool)//2`
- **page-checker e una skill diversa**: `work/seo/team-kit/skills/page-checker/` analizza pagine LIVE via URL fetch (audit qualita H1/H2 + fact-checking + italiano vs benchmark Paisa). Questa skill lavora su build HTML locali; sono complementari, non sostituibili

## Runtime Rules

1. **Leggi il batch input** (lista path o glob o `--random N`) e filtra solo `codice_intro.html` / `codice_testo.html` / `01_intro.html` / `*_testo.html`. Mai includere `.tmp/` o `WORKING`
2. **Step 1 — Baseline**: misura similarity 4-gram Jaccard sui `<p>` editoriali (escludi `pvo-carousel-text`/`pvf-quote`/`quote`). Salva top 30 pairs e contatore violazioni
3. **Step 2 — Nonsense fix**: lancia `scripts/rewrite_nonsense_italian.py` per riscrivere paragrafi templated gibberish in italiano corretto. Lo script preserva brand+axis+placeholders; sostituisce solo la cornice grammaticale
4. **Step 3 — Diversification**: lancia `scripts/rewrite_p_diversify.py` per riscrivere il boilerplate noto (disclaimer/conditions/non-partner/partner/meta/meta-foot/pvf-chart-*/pvo-intro-p/pvo-cluster-desc/sconto-narr) con composite grammar deterministica
5. **Step 4 — Re-measure**: rilancia il checker. Se `violations > 0`, log per analisi. Itera max 3 volte (lo script e idempotente — ulteriori iterazioni a parita di pool non aiutano)
6. **Step 5 — Report**: scrivi `reports/content-dedup-batch-YYYY-MM-DD.md` con baseline + delta + verdict per ogni coppia del batch
7. **Mai sovrascrivere senza backup git**: la skill richiede working tree pulito (`git status` vuoto) prima di partire. Se ci sono modifiche pendenti, STOP e chiedi commit/stash
8. **Tu coerente registro Papernest**: tutte le varianti italiane usano "tu" implicito o impersonale. Mai "Lei" o "Voi"

## Test Prompt

- "Esegui content-dedup-batch su tutto pag-verticali-offerte e dimmi quante coppie sono ancora sopra threshold"
- "Prendi 6 pagine a caso fra fornitori-vert e offerte-vert e fixale automaticamente"
- Edge: "Esegui su un batch dove tutte le pagine sono gia diverse (passano gia)" → skill non scrive niente, conferma PASS e produce report con "no-op"

## Input

**Obbligatorio:**
- modo selezione batch:
  - `--all` (default): tutti i `codice_testo.html` + `codice_intro.html` sotto scope
  - `--random N`: pesca N file a caso (deterministico via `--seed` opzionale)
  - `--files file1,file2,...`: lista esplicita

**Opzionale:**
- `--threshold 0.15` (default valore checker)
- `--max-iter 3` (default)
- `--dry-run` (misura + log, no write)
- `--skip-nonsense` (skip step 2)
- `--skip-diversify` (skip step 3)

**Errore se manca:** working tree non pulito → STOP, chiedi commit/stash

## Workflow

### Step 0 — Pre-check

1. Verifica `git status --porcelain` vuoto. Se no → STOP
2. Verifica esistenza scripts (`rewrite_nonsense_italian.py`, `rewrite_p_diversify.py`, `check_similarity.py` nella checker skill)
3. Risolvi il batch input → lista path assoluti

### Step 1 — Baseline

```bash
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/check_similarity.py \
  --root work/seo/pag-verticali-offerte --threshold 0.15 --json > /tmp/dedup-batch-baseline.json
```

Parse JSON: estrai `violations[]`, `max_similarity`. Salva baseline.

### Step 2 — Nonsense fix (italiano)

```bash
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/rewrite_nonsense_italian.py
```

Patterns gestiti (11 al momento):
- p1: "{Brand} {axis} VERB X; ... porta Y; ... legge Z; ... separa W."
- p2: "{Brand} {axis} usa POD/PDR come bussola; X racconta consumo; Y chiarisce rischio."
- p3: "Nel quadro {Brand} {axis}, X viene VERB; POD/PDR ordina la pratica; Y pesa sul giudizio."
- p4: "Se {Brand} {axis} blocca il valore, X compra calma; se segue indice, Y cambia passo."
- p5: "{Brand} {axis} non parte dallo slogan: [verb] X, poi Y, infine Z."
- p6: "{Brand} {axis} confronta poco ma bene: X, Y, Z; il resto fa rumore."
- p15: "Prima fattura {Brand} {axis}: appura X, letture, voce vendita; Y mostra lo scarto."
- p16: "Recensioni {Brand} {axis}: bolletta, app, risposta; X spiega piu del voto secco."
- p17: "Distributore e {Brand} {axis} hanno ruoli separati; POD identifica, X misura, decorrenza chiude."
- p18: "Firma {Brand} {axis}: conserva prova, data, riepilogo; X aiuta al primo controllo."
- p19: "{X} su {Brand} {axis}: prima esamina la durata, dopo [verb] il canale, infine [verb] la fattura."

### Step 3 — Diversification

```bash
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/rewrite_p_diversify.py
```

Diversifica classi note tramite composite grammar (4 slot lists × ~12 options × subset random per file).

### Step 4 — Re-measure

Re-lancia `check_similarity.py`. Se `violations > 0` E `iter < max_iter`, log e itera. Se violations stabili → STOP (i pool sono esauriti, serve enlarge manuale).

### Step 5 — Report

Scrivi `work/seo/pag-verticali-offerte/reports/content-dedup-batch-YYYY-MM-DD.md`:

```markdown
# Content Dedup Batch — YYYY-MM-DD

Batch: [N files, glob / lista]
Threshold: 0.15 (target diff >= 85%)

## Baseline
- intro: max sim X, violations Y
- testo: max sim X, violations Y

## Fixes applied
- nonsense paragrafi riscritti: N
- diversification swap: M

## Final
- intro: max sim X, violations 0 ✓
- testo: max sim X, violations 0 ✓

Verdict: PASS / FAIL
```

## Output

- File HTML modificati in-place (in batch)
- Report markdown in `reports/content-dedup-batch-YYYY-MM-DD.md`
- Exit code 0 se PASS, 1 se FAIL

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Working tree pulito a inizio | Required |
| 2 | Tutti gli script esistono | Required |
| 3 | Baseline misurata | Salvata in /tmp |
| 4 | Nonsense residuo == 0 dopo step 2 | Required |
| 5 | Similarity dopo step 3 <= threshold | Target |
| 6 | Carousel/quote intatti | grep `pvo-carousel-text` produce stesso conteggio prima/dopo |
| 7 | Prezzi intatti | grep `€/kWh\|€/Smc` produce stesso conteggio prima/dopo |
| 8 | Report scritto | File presente |

## Componenti pipeline

Script in altre cartelle, gia esistenti:
- `../content-differentiation-checker/scripts/check_similarity.py` — metrica
- `../content-differentiation-checker/scripts/rewrite_nonsense_italian.py` — fix italiano nonsense
- `../content-differentiation-checker/scripts/rewrite_p_diversify.py` — diversification

Script propri:
- `scripts/run_pipeline.py` — orchestratore end-to-end

## Vincoli

- Mai modificare prezzi, codici ARERA, nomi offerte, CTA, schema JSON-LD
- Mai parafrasare paragrafi in `pvo-carousel-text`/`pvf-quote`/`quote`
- Tu register coerente (no Lei/Voi)
- Italian standard Treccani: accenti corretti, concordanze, sintassi pulita
- Idempotenza obbligatoria

---

*v0.1 — prima versione, da stabilizzare dopo 3-5 run reali. Aggiornare Gotchas con quello che si rompe.*
