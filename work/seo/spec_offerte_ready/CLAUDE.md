# CLAUDE.md — spec_offerte_ready

Pipeline production-ready per generare landing page schede offerta energia su papernest.it.
Ogni pagina ha due file HTML output: `codice_intro.html` + `codice_testo.html`.

**Design System obbligatorio**: prima di generare HTML, leggere `personal/skills/ppn-design-system/SKILL.md` e consultare `work/seo/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md` per colori, font, spacing, componenti.

---

## Pipeline obbligatoria (Pattern: Gate)

```
skill_pre_analisi.md → Differentiation Report → [approvazione umana] → skill_offerta.md → HTML
```

**Non saltare la pre-analisi.** Senza Differentiation Report, heading, FAQ e link interni convergono tra le pagine e si cannibalizzano.

**Output Contract**: il Differentiation Report ha 9 sezioni obbligatorie (vedi `skill_pre_analisi.md § Output Contract`). `skill_offerta.md` le valida PRIMA di partire — se manca una sezione, STOP.

---

## Le due skill

### 1. `skill_pre_analisi.md` — Pre-analisi keyword + differenziazione
- **Trigger**: nuova pagina offerta da generare
- **Input dall'utente**: nome offerta + 5 keyword target con volume
- **Output**: Differentiation Report (9 sezioni: cannibalizzazione, H2/H3/FAQ directives, link interni, content angle, competitor table, self-evaluation)
- **Pipeline interna**: 5 fasi (keyword validation → GSC check → pattern extraction → SERP analysis → report generation)
- **Gate finale**: report mostrato all'utente per approvazione prima di procedere

### 2. `skill_offerta.md` — Offer Page Generator (Level 4)
- **Trigger**: dopo approvazione del Differentiation Report
- **Input**: nome offerta (+ report dalla pre-analisi come contesto)
- **Output**: `codice_intro.html` + `codice_testo.html` + 7 FAQ + documentazione Yoast
- **Pipeline interna**: 5 fasi (raccolta dati → validazione → changeset → generazione → reflection)
- **Changeset obbligatorio**: mostrare all'utente ogni sostituzione prima di generare (principio Grigorev)

---

## Struttura file

```
data/
  gsc/
    Queries.csv          # Query GSC cluster fornitori (check cannibalizzazione)
    Pages.csv            # Pagine GSC cluster fornitori
  template/*/           # Pagine HTML già generate (una cartella per offerta)
  page_registry.md      # Registro cross-pagina: H2, H3, FAQ, link, angoli per ogni pagina
  PO_Offerte_E_MLIBERO_*.xml  # Export ARERA prezzi luce mercato libero
  PO_Offerte_G_MLIBERO_*.xml  # Export ARERA prezzi gas mercato libero

references/
  codice_intro_reference.html   # Template gold standard (Fixa Time Plenitude) — sezione intro
  codice_testo_reference.html   # Template gold standard (Fixa Time Plenitude) — sezione testo
  (link_pool.md rimosso — usare work/seo/internal-linking-database.md, 664 URL aggiornati al 17/04/2026)

Agentic_Design_Patterns_Riassunto_IT 2.pdf  # Libro di riferimento (Antonio Gulli) sui pattern applicati
contesto_iniziale.md            # Contesto su Alessandro e ruolo in Papernest
```

---

## Guardrails assoluti (skill_offerta)

- **MAI inventare prezzi, date o condizioni** — zero creatività sui dati fattuali
- **MAI modificare struttura HTML/CSS** del template — solo sostituzione dati
- **MAI sovrascrivere file esistenti** senza conferma esplicita
- **MAI includere Schema JSON-LD** (rimosso per decisione del manager)
- **MAI usare `<ppn-cta>`** nelle card (usare `<a class="pn-btn-cta">`)
- **MAI riusare H2 identici o quasi-identici a pagine già generate** — ogni pagina deve avere H2 con wording originale per evitare effetto copia-incolla; consultare sempre `data/page_registry.md` e il Pattern Registry prima di scegliere. L'ottimizzazione keyword e SEO va mantenuta, ma con formulazioni diverse.
- **MAI H2 spammy o troppo lunghi** (direttiva manager 2026-04-24) — gli H2 del template Fixa Time ("X: tutte le informazioni sull'offerta", "Condizioni contrattuali e garanzie della [Fornitore] [Nome]", "[Nome] vs migliori offerte luce a prezzo fisso [Anno]") sono da evitare. Regole: max 60 caratteri, max 1 keyword + brand/nome offerta, no colon-stuffing ("X: guida/informazioni/tutto"), no catene "migliori + prezzo + [anno]"
- **MAI includere `<link>` Google Fonts**
- Se dato obbligatorio manca: STOP immediato con lista dei mancanti

---

## Agentic Design Patterns implementati

Entrambe le skill implementano 6 pattern dal libro di Gulli: **Prompt Chaining, Reflection, Tool Use, Parallelization, Evaluation, Human-in-the-Loop**. Vedere le skill per dettaglio applicazione per fase.

---

## Aggiornare il page_registry

Dopo ogni generazione HTML approvata, aggiornare `data/page_registry.md` con:
- Nome offerta + fornitore
- H2/H3 assegnati per sezione
- FAQ usate
- Link interni inclusi
- Content angle scelto

Questo file è la fonte di verità per la differenziazione cross-pagina. Tenerlo aggiornato è obbligatorio.
