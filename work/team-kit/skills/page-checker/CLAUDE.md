# CLAUDE.md — Page Checker v2

Istruzioni operative per agenti AI (Claude Code, Antigravity, Codex).

## Cosa fa questa skill

Audit rigoroso di pagine papernest.it su **5 pilastri**:

1. **Heading Quality** — H1/H2 con scoring quantitativo AI (0-100) + Spam (0-100), rewrite scored per YELLOW/RED
2. **Fact-Checking** — verifica online di prezzi, numeri verdi, orari, claim fattuali. Classificazione ✓/⚠/✗/⏰
3. **Qualita Italiano (deep)** — grammatica, sintassi, analisi periodo, ortografia, coerenza, Gulpease, benchmark Paisa. Pass separati per grammatica/sintassi/ortografia
4. **Internal Linking** — audit `<a>` interni vs `data/link_pool.json` (674 pagine papernest WP), anchor fingerprint match, missed opportunities. **Target minimo 10 link in-body con anchor pertinente**: count < 10 = finding Medio + obbligo di proporre link mancanti con posizione esatta (sotto quale H2, paragrafo, frase)
5. **CTA Consistency** — allineamento CTA con intent H1, verifica live phone/hours contro contact page

**Regola non negoziabile**: no "tutto bene". Ogni pilastro con 0 finding al pass 1 deve avere pass 2 documentato con soglie abbassate.

Output: report markdown con score numerici, finding azionabili, rewrite proposte, verdetto finale motivato.

## Come usare

**Input**: URL di pagina papernest.it

**Comando**: "Controlla questa pagina: [URL]" / "Check page [URL]" / "Audit [URL]"

L'agente:
1. Verifica `data/link_pool.json` (se manca → run `scripts/preprocess_link_pool.py`)
2. Fetcha la pagina
3. Legge i 5 file in `references/`
4. Esegue i 5 pilastri + pass 2 dove serve
5. Usa gli script in `scripts/` per scoring numerico (headings, Gulpease)
6. Produce report markdown in `output/[slug-pagina].md`

## File nella cartella

```
page-checker/
|-- CLAUDE.md                         <- Questo file
|-- SKILL.md                          <- Spec completa v2 (5 pilastri)
|-- data/
|   |-- link_pool.json                <- 674 pagine papernest (preprocessato da CSV WP)
|-- output/                           <- Report generati
|-- references/
|   |-- spam-ai-detection.md          <- Scoring H1/H2 quantitativo + anti-complacency
|   |-- italian-patterns.md           <- Grammar/sintassi/ortografia deep + Paisa benchmark
|   |-- italian-exemplars.md          <- 200 paragrafi gold standard Paisa
|   |-- internal-linking-rules.md     <- Audit link + anchor fingerprint matching
|   |-- cta-consistency-rules.md      <- Intent H1 -> CTA coherence checks
|   |-- gulpease-index.md             <- Readability italiana (Lucisano-Piemontese)
|-- scripts/
    |-- preprocess_link_pool.py       <- CSV WP -> JSON compatto (eseguire se link_pool.json manca)
    |-- compute_gulpease.py           <- Gulpease index su stdin o argv
    |-- score_headings.py             <- AI/Spam scoring H1+H2s (input JSON stdin)
```

## Regole non negoziabili

1. **Leggere SKILL.md prima** — workflow 5 pilastri + output format
2. **Leggere i 6 file references/ durante analisi** — criteri di valutazione
3. **Tutti i 5 pilastri OBBLIGATORI** — mai saltarne uno, anche se pagina "sembra perfetta"
4. **Anti-complacency rule**: pilastro con 0 finding pass 1 → pass 2 obbligatorio documentato
5. **Mai inventare fatti**: dato non verificabile → "DA VERIFICARE", mai ✓ senza fonte
6. **Finding specifici**: problema + posizione + severita + fix concreto. "Il testo potrebbe migliorare" VIETATO
7. **Rewrite scored**: ogni H2 YELLOW/RED ha rewrite con score before/after
8. **Link pool verificato**: check data `link_pool.json` prima di pillar 4. Se > 30 giorni, flag rischio stale
9. **Orari papernest**: sempre verificare live su https://www.papernest.it/contact/

## Severita dei finding

| Livello | Significato | Esempio |
|---|---|---|
| **Critico** | Blocca pubblicazione | Prezzo sbagliato, link rotto, numero verde errato, claim tecnicamente falso (offerta inesistente) |
| **Medio** | Da correggere prima di pubblicare | H2 YELLOW, errore grammaticale, anchor generico, orari sbagliati, prezzo senza data |
| **Basso** | Miglioramento consigliato | Gulpease fuori range minore, wording alternativo, punteggiatura migliorabile |

## Verdetto finale

| Verdetto | Criterio |
|---|---|
| **Pubblicabile** ✓ | 0 critici + <= 2 medi + score IT >= 4/5 + Gulpease in range + page_avg_ai < 20 + page_avg_spam < 20 + pass 2 eseguiti |
| **Fix necessari** ⚠ | 0 critici ma > 2 medi, oppure 1 critico risolvibile |
| **Da revisionare** ✗ | 2+ critici, oppure score IT <= 2/5, oppure page_verdict = RED |

## Script pronti

```bash
# Preprocess link pool (da eseguire UNA volta o quando CSV aggiornato)
python3 work/team-kit/skills/page-checker/scripts/preprocess_link_pool.py

# Gulpease su testo
echo "Testo da analizzare." | python3 work/team-kit/skills/page-checker/scripts/compute_gulpease.py

# Scoring heading (input JSON stdin)
echo '{"h1":"...","h2s":["..."],"primary_keyword":"offerte luce"}' \
  | python3 work/team-kit/skills/page-checker/scripts/score_headings.py
```

## Contesto: mercato energia italiano

Fonti affidabili per fact-checking:
- Siti ufficiali fornitori (enel.it, eniplenitude.com, sorgenia.it, edisonenergia.it, ecc.)
- ARERA (arera.it)
- Portale Offerte ARERA (ilportaleofferte.it)
- GSE (gse.it), GME (gme.mercatoelettrico.org)
- papernest.it/contact/ per numeri e orari

Non sono fonti affidabili: Google generici, forum/blog terzi, comparatori non istituzionali come fonte unica (accettabili come seconda conferma).

## Feedback loop

Dopo ogni uso, aggiornare Gotchas in SKILL.md se:
- Falsi positivi ricorrenti
- Falsi negativi trovati manualmente
- Nuove filler phrase AI osservate (aggiungere a `AI_PHRASES` in `score_headings.py` + `spam-ai-detection.md`)

*v2 — 2026-04-17. Upgrade da v0.1 dopo feedback: scoring quantitativo, 5 pilastri, anti-complacency, link pool + Gulpease + CTA consistency.*
