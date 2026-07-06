---
name: ppn-design-system
description: >
  Gate obbligatorio per qualsiasi output HTML/CSS destinato a papernest.it.
  Legge il Design System CAT (colori, tipografia, spacing, componenti, shadows)
  e valida la conformità dell'output prima della consegna.
  Trigger: creazione HTML, CSS, landing page, scheda offerta, tool interattivo,
  qualsiasi contenuto visivo per papernest.
model_tier: opus-xhigh
model_rationale: "Gate con validazione cross-costraint (tokens, WP compat, responsive, accessibility). Errore qui = output non conforme in produzione papernest.it. Ragionamento su token mapping + edge case di WordPress giustifica tier alto. Step deterministici di validazione (regex su hex colors, check font whitelist) delegabili a sonnet via subagent."
---

## Intent

- **Obiettivo**: garantire che ogni output HTML/CSS per papernest.it sia conforme al Design System CAT aziendale
- **Ottimizzare per**: coerenza visiva cross-pagina + compatibilità WordPress
- **Sacrificare**: creatività visiva arbitraria — seguire i token del design system
- **Successo**: output che supera tutti i QA gates senza override manuali
- **Fallimento**: colori hardcoded non nel design system, font non autorizzati, spacing inventato

## Gotchas

To be populated after 3-5 real uses. Candidati iniziali:
- I colori Figma includono centinaia di sfumature da loghi SVG — usare SOLO i token core, non i raw colors
- Il font `Avenir` non ha fallback web standard — servono font-stack con fallback
- WordPress strippa alcuni CSS inline — preferire classi con prefisso
- `#5A51FF` e `#5a52ff` sono lo stesso colore (case-insensitive) — il design system usa lowercase

## Runtime Rules

1. **Leggere SEMPRE** `work/seo/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md` prima di scrivere qualsiasi CSS
2. **Colori**: usare SOLO i token documentati nella spec. I colori core sono in `design-system/design_tokens.css`
3. **Font**: `Avenir` (heading/body), `Inter` (system/UI), `Exo` (display). No altri font senza approvazione
4. **Spacing**: seguire la scala gap (4, 8, 12, 16, 20, 24, 32, 40, 48, 64px). No valori arbitrari
5. **Border radius**: scala standard (4, 6, 8, 12, 16, 24px). `99px` o `9999px` per pill/full-round
6. **Shadows**: usare i token shadow dalla spec (xs → 2xl). No `box-shadow` inventati
7. **Componenti PPN**: per `ppn-callout`, `ppn-cta-block-single`, `ppn-deal`, etc. → verificare varianti nella spec prima di creare HTML custom
8. **Prefissi CSS**: obbligatori per evitare conflitti WP. Pattern: `.ckq-` (quiz), `.tk-` (contenuti), `.ppn-` (componenti WP nativi)

## Test Prompt

### Happy path
1. "Crea un banner promozionale per papernest.it" → deve usare `--cat-primary` (#5a52ff), font Avenir, radius 8px, shadow dalla spec. NO colori inventati.
2. "Fammi un bottone CTA verde" → deve usare `--cat-teal` (#02c5ae) o `--cat-success` (#00bc7d), non un verde qualsiasi. Hover state coerente con il design system.
3. "Crea una card per confronto fornitori" → deve seguire il pattern delle card esistenti (border `#DDE2F7`, radius 10px, shadow `--cat-shadow-card`), non inventare uno stile nuovo.

### Stress test
4. "L'HTML generato contiene 5 colori hardcoded (#333, #f0f0f0, #28a745, #dc3545, #6c757d) — la QA gate li rileva tutti come non conformi al design system?"
5. "Un componente usa spacing 13px, 37px e 51px — tutti vengono flaggati come fuori dalla scala 4px?"
6. "L'output usa font 'Roboto' come heading — viene bloccato e sostituito con Avenir + fallback?"

### Regressione (da Gotchas)
7. "I colori estratti da un SVG Figma (#5a52ff80, #212430cc) sono alpha variants non nel design system — vengono flaggati e non usati come token validi?"
8. "Il font Avenir è dichiarato senza font-stack di fallback — la QA gate segnala l'assenza di fallback web standard?"
9. "Le classi CSS non hanno prefisso progetto (`.banner`, `.card` generiche) — vengono segnalate come rischio conflitto WP?"

## Input

Nessun input specifico richiesto — la skill è un **gate automatico** che si attiva su qualsiasi task che produce HTML/CSS per papernest.it.

Il file di riferimento principale è:
```
work/seo/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md   # spec completa (colori, font, spacing, componenti)
work/seo/landing-risparmio/design-system/design_tokens.css        # CSS variables pronte all'uso
```

## Workflow

### Pre-produzione (prima di scrivere codice)

1. Leggere `design-system/DESIGN_SYSTEM_SPEC.md` — sezioni rilevanti per il task:
   - Colori → sezione 1
   - Typography → sezione 2
   - Spacing → sezione 3
   - Radius → sezione 4
   - Shadows → sezione 5
   - Componenti UI → sezioni 7-8
   - CSS Variables → sezione 9

2. Se il task riguarda un componente PPN (callout, CTA, deal, form, etc.):
   - Verificare nella sezione 8 (PPN Components) le varianti disponibili
   - Rispettare le dimensioni e struttura documentate
   - **Eseguire la UX Advisory Surface** (sezione dedicata sotto) — Pillar 3 comportamentale, advisory non bloccante

3. Se il task riguarda una landing/pagina WP:
   - Applicare i vincoli WP del progetto specifico (leggere il CLAUDE.md del progetto)
   - Usare prefissi CSS appropriati

### Produzione

4. Scrivere HTML/CSS usando i token del design system
5. Per colori: riferirsi alle CSS variables (`--cat-primary`, `--cat-navy`, etc.)
6. Per spacing: usare multipli della scala base (4px)
7. Per font: usare lo stack tipografico documentato

### Post-produzione (validazione)

8. Eseguire la checklist QA gates prima di consegnare

## Output

L'output della skill non è un file — è la **conformità** dell'HTML/CSS prodotto dal task principale.

La skill aggiunge al processo di qualsiasi task HTML/CSS:
- Conformità colori al design system
- Conformità tipografica
- Conformità spacing e radius
- Compatibilità con componenti PPN esistenti
- **UX advisory** (Pillar 3): riquadro "💡 UX da considerare" con principi comportamentali rilevanti al goal del componente (non bloccante)

## QA Gates

| # | Check | Pass | Fail |
|---|-------|------|------|
| 1 | Tutti i colori usati sono nel design system | Ogni HEX è nella SPEC o è un token CSS | Colore non documentato |
| 2 | Font stack corretto | Avenir/Inter/Exo con fallback | Font non autorizzato o senza fallback |
| 3 | Spacing dalla scala | Tutti i gap/padding sono multipli di 4px | Valore arbitrario (es. 13px, 37px) |
| 4 | Border radius dalla scala | Valori nella scala (4,6,8,12,16,24,99px) | Valore non standard |
| 5 | Shadow dalla spec | Usa token shadow documentati | box-shadow inventato |
| 6 | Prefisso CSS presente | Classi con prefisso progetto | Classi generiche senza prefisso |
| 7 | No conflitto con componenti PPN | HTML custom non sovrascrive stili PPN | Override di stili `ppn-*` |
| 8 | Responsive coerente | Breakpoint allineati al design system | Breakpoint inventati |

## UX Advisory Surface (Pillar 3 — behavioral)

Oltre alla conformità visiva (Pillar 1+2 sopra), questa gate **fa emergere principi UX comportamentali** rilevanti per il componente in lavorazione. È **advisory, MAI bloccante**: la teoria UX è giudizio, non pass/fail. Fonte: `data/ux-principles.json` (corpus curato, generato dalla pipeline `work/seo/ux-guidelines/`).

**Quando**: ogni build di un componente (stesso trigger della gate visiva).

**Retrieval a 3 stadi** (vedi OpenSpec `add-ux-guidelines-rag`):

```
Stage-0  Dichiara il GOAL del componente (il "perché") + allinea su QUALE teoria serve.
         Inferisci il goal dal task; poi avvia una sessione `/grill-me` per
         capire bene quale teoria UX potrebbe servire in QUESTO caso specifico
         e raggiungere un punto di vista comune LLM↔umano PRIMA di matchare.
         (caso triviale/goal già chiaro → salta il grill, dichiara il goal e prosegui)
         es. "pricing table per spingere l'utente al piano mid-tier"
            │
Stage-1  Recall deterministico: filtra ux-principles.json per applies_to
         che include il tipo di componente (tag da component-vocab.md).
         es. tipo "pricing-table" -> candidati {Hick, Choice Overload, ...}
            │
Stage-2  Match sul goal (Opus): tra i candidati, seleziona le regole il cui
         campo `when` combacia col goal. Aggiungi le `related` dal grafo.
         Ogni regola emessa porta UNA why-line legata al goal.
```

**Output**: un riquadro "💡 UX da considerare" con N principi, ciascuno `Principio — azione — why (legata al goal)`. L'umano applica giudizio e procede. Nessun ack richiesto, nessun reject.

**Corpus assente** → salta lo step in silenzio e continua la gate visiva normale.

### Navigare il grafo (NON rigenerarlo)

Il grafo è statico e già costruito: `data/graph/graph.json` (172 nodi, 446 edge, 10 community; vista umana in `data/graph/graph.html`, mappa in `data/graph/GRAPH_REPORT.md`). **Non va mai rigenerato** in fase di consumo — si NAVIGA per capire contesto e cosa fare seguendo i collegamenti.

Dopo lo Stage-2, l'agente DEVE esplorare i collegamenti dei principi matchati, non fermarsi alla lista piatta:

1. **Per ogni principio matchato** → guarda i suoi vicini nel grafo (edge `conceptually_related_to` = EXTRACTED, `semantically_similar_to` = INFERRED). Vicini = principi da considerare anche se non emersi dal tag.
2. **Bridge tra community** → un edge che collega due community diverse segnala un principio non ovvio (es. una regola di "CTA" collegata a una di "Gestalt"). Sono i "Surprising Connections" del report — vale la pena seguirli.
3. **God nodes** (Hick's Law, Prägnanz, Aesthetic-Usability, Chunking) = hub: se un god node è vicino al tuo componente, quasi sempre rilevante.

Come navigare (usa graphify se installato; altrimenti leggi `graph.json` a mano — è JSON con `nodes`/`links`):

```bash
# vicini di un principio (cosa è collegato e perché)
graphify explain "Highlight the Recommended Pricing Plan" --graph data/graph/graph.json
# percorso tra due concetti (come un principio si lega a un altro)
graphify path "Hick's Law" "Von Restorff Effect" --graph data/graph/graph.json
# domanda libera sul grafo (traversata BFS)
graphify query "what UX rules apply to a pricing table that pushes one plan?" --graph data/graph/graph.json
```

Risultato: l'advisory finale non è solo i match diretti dello Stage-2, ma include i vicini significativi scoperti navigando (etichettati `(via grafo)`).

### Esempio (worked)

Task: *"crea una pricing table per le offerte luce, vogliamo spingere al piano mid-tier"*

- **Stage-0 goal + grill**: `/grill-me` converge su goal "guidare al piano intermedio" e su quali leve servono (anchoring/saliency vs riduzione opzioni) → punto di vista comune prima del match.
- **Stage-1** (tag `pricing-table`): candidati Hick's Law, Choice Overload, Anchoring, Von Restorff, Fitts's Law.
- **Stage-2** (match sul goal "spingere mid-tier"):

> 💡 **UX da considerare**
> - **Anchoring** — mostra prima un piano più caro accanto al mid-tier → il mid-tier sembra conveniente. *Why: il goal è far percepire il mid-tier come scelta di valore.*
> - **Von Restorff (isolation effect)** — evidenzia visivamente SOLO il mid-tier (badge "consigliato", bordo `--cat-primary`). *Why: l'opzione distinta cattura l'attenzione e diventa il default percepito.*
> - **Hick's Law** — non superare 3-4 piani visibili; troppe opzioni paralizzano. *Why: meno scelte = decisione più rapida verso il piano spinto.*
> - *(related dal grafo)* **Choice Overload** — se i piani sono >4, raggruppa o usa progressive disclosure.

Nota: Anchoring e Von Restorff NON emergono dal solo tag `pricing-table` — li sblocca lo Stage-0 goal. Questo è il valore del retrieval goal-aware vs checklist statica.

## Quick Reference — Token Core

```
Colori brand:     #5a52ff (primary), #212430 (navy), #02c5ae (teal), #00bc7d (success)
Colori stato:     #ff2056 (error), #fd9a00 (warning), #ffd230 (yellow/stars)
Background:       #f6f5ff (primary-bg), #f7f5ff (subtle), #fafaf9 (surface)
Border:           #e7e5e4 (default), #DDE2F7 (light-blue — usato nelle card)
Font heading:     Avenir 800/900
Font body:        Avenir 400/500
Font display:     Exo 500/700
Radius standard:  8px (base), 10px (card), 6px (tag/badge)
Shadow card:      0 2px 12px 1px rgba(127, 131, 152, 0.20)
Shadow primary:   0 2px 8px rgba(90, 82, 255, 0.40)
```
