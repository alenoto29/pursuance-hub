# SPEC: Revamp Strutturale Offerte Gas

Documento orchestratore per la modifica strutturale della pagina offerte-gas su WordPress Papernest. Alessandro fornisce istruzioni di modifica una alla volta, l'agente le esegue usando la pagina offerte-luce come riferimento visivo/strutturale.

## Contesto

- **Pagina da modificare**: offerte-gas (WP Papernest)
- **Pagina di riferimento**: offerte-luce (struttura e stile da cui prendere spunto)
- **Codice sorgente gas**: `work/audit/migliori gas/output/codice_intro.html` (intro) + `work/audit/migliori gas/output/codice_testo.html` (testo)
- **Codice sorgente luce**: fornito da Alessandro come HTML pulito (salvato nella conversazione)
- **Deploy**: 2 blocchi separati da incollare su WP → campo "intro" e campo "testo"

## Architettura delle Skill

```
offerte-gas-revamp.md  ← Questo file (orchestratore)
    │
    ├── wp-page-modifier/SKILL.md   ← Skill principale: esegue le modifiche HTML
    ├── ppn-ux-reviewer/SKILL.md    ← Sub-skill: valida UX delle modifiche
    └── ppn-fe-validator/SKILL.md   ← Sub-skill: valida compatibilità tecnica WP
```

## Workflow Orchestrato

### Step 1 — Ricezione istruzione
Alessandro fornisce un'istruzione di modifica strutturale. Esempi:
- "Aggiungi il badge aggiornamento nella intro gas"
- "Sostituisci i button della nav con pill-button come luce"
- "Sposta la expert review card dopo le FAQ"
- "Aggiungi la tabella pro/contro dopo il top 3 fisso"

**Regola**: una istruzione alla volta. Se Alessandro ne dà multiple, chiedere di prioritizzare o eseguirle in sequenza confermando ciascuna.

### Step 2 — Analisi e piano (wp-page-modifier)
L'agente:
1. Identifica quale file toccare (intro, testo, o entrambi)
2. Localizza il punto esatto nel codice gas da modificare
3. Se l'istruzione richiede un elemento che esiste su luce, localizza il blocco corrispondente nel codice luce
4. Presenta un piano conciso:
   - **Cosa cambia**: descrizione in 1-2 righe
   - **Dove**: sezione e riga approssimativa
   - **Da dove viene**: riferimento luce (se applicabile)
   - **Rischio WP**: basso/medio/alto

### Step 3 — Approvazione Alessandro
Alessandro approva il piano o chiede modifiche. Non procedere senza OK.

### Step 4 — Esecuzione (wp-page-modifier)
L'agente produce l'HTML modificato. Output:
- Blocco HTML completo della sezione modificata (non l'intero file, solo la parte toccata + contesto sufficiente per capire dove incollarla)
- Commenti `<!-- MODIFIED: descrizione -->` sopra ogni blocco cambiato
- Se tocca intro → output etichettato `INTRO`
- Se tocca testo → output etichettato `TESTO`

### Step 5 — Review UX (ppn-ux-reviewer)
Dopo l'esecuzione, l'agente applica automaticamente il check UX:
- Gerarchia visiva: l'elemento aggiunto rispetta il flusso di lettura?
- Mobile: l'elemento funziona su mobile (card, tabelle, CTA)?
- CTA placement: le CTA restano visibili e ben posizionate?
- Trust signals: badge, review, accordion di metodologia sono coerenti?
- Carico cognitivo: non stiamo aggiungendo troppi elementi consecutivi dello stesso tipo?

Output: OK oppure lista di warning con suggerimento di fix.

### Step 6 — Validazione FE (ppn-fe-validator)
Check tecnico automatico:
- Componenti `ppn-*` con attributi validi e completi
- Pattern desktop-card/mobile-card consistente (se presente)
- Media query coerenti con il CSS esistente nella pagina
- Nessun `<script>` o JS inline non necessario
- Stili inline coerenti con il design system Papernest (#5A51FF, #6c75f4, #00c5af, #f5f5ff)
- Nessun tag non chiuso o nesting HTML rotto

Output: PASS oppure lista di errori bloccanti + warning.

### Step 7 — Consegna
Se Step 5 e 6 sono OK → consegna HTML finale ad Alessandro, etichettato come INTRO o TESTO.
Se ci sono warning → mostrare e chiedere se procedere o fixare.
Se ci sono errori bloccanti → fixare automaticamente e ri-validare.

## Regole Non Negoziabili

1. **MAI modificare senza approvazione** — ogni cambio passa per Alessandro
2. **MAI toccare blocchi marcati `KEEP AS-IS`** nel codice gas — sono componenti WP che funzionano e non vanno alterati
3. **Preservare tutti i placeholder `$IT_*$` e `$italy_*$`** — sono variabili dinamiche WP, modificarli rompe la pagina
4. **Ogni card offerta ha versione desktop + mobile** — se modifichi una, modifica anche l'altra
5. **Output sempre in 2 blocchi separati** — intro e testo, mai mischiati
6. **Stile Papernest** — colori, font-size, border-radius, box-shadow devono essere coerenti con il design system esistente
7. **Zero JavaScript aggiunto** — se un'interazione richiede JS, usare solo CSS (:has, :hover, media query) o componenti `ppn-*` nativi
8. **Riferimento luce = ispirazione, non copia cieca** — adattare al contesto gas (Smc vs kWh, PSV vs PUN, 80 Smc vs 270 kWh)

## Mappa Differenze Strutturali Luce vs Gas

Riferimento per capire cosa luce ha e gas no (potenziali istruzioni future di Alessandro):

| Elemento | Luce | Gas | Note |
|---|---|---|---|
| Badge "Aggiornato GME/ARERA" | ✅ Pill con dot + data | ❌ | Adattare testo per gas |
| Accordion "Come scegliamo" | ✅ ppn-accordion 5 criteri | ❌ | Stessi criteri, testo gas |
| ppn-podium | ✅ 2 (fisso + variabile) | ❌ | Adattare offerte gas |
| Navigation pills | ✅ CSS class `a.ppn-pill-button` | ⚠️ Inline `<button>` onmouseover | Allineare a luce |
| Tabelle pro/contro | ✅ Dopo ogni top 3 | ❌ | Creare per gas |
| Tabella "Altre 10 offerte" | ✅ Dopo top 3 fisso | ❌ | Gas ha classifica filtrabile |
| Expert review card | ❌ | ✅ Iren + Daniele Pjetri | Elemento unico gas |
| Tabella filtrabile 15 offerte | ❌ | ✅ CSS :has() filters | Elemento unico gas |
| ppn-highlight box | ❌ | ✅ Prima di fisso e variabile | Elemento unico gas |
| Sezione "Quanto costa gas/Smc" | ❌ | ✅ H2 con spiegazione PSV | Elemento unico gas |
| Sezione "Come scegliere fornitore" | ❌ | ✅ H2 con guida completa | Elemento unico gas |
| FAQ | ✅ ppn-accordion | ✅ H3 semplici | Formato diverso |
| Cross-link buttons finali | ✅ | ✅ | Stile diverso |

## Componenti WP Papernest Disponibili

Componenti custom utilizzabili nelle pagine:
- `<ppn-intro>` — paragrafo introduttivo con stile Papernest
- `<ppn-cta>` — call-to-action singola (telefono, link, callback)
- `<ppn-cta-block-double>` — blocco CTA doppio (call opened/closed)
- `<ppn-cta-fullwidth>` — CTA a larghezza piena
- `<ppn-podium>` — podio 3 offerte con logo, prezzo, rating, CTA
- `<ppn-accordion>` — sezione espandibile
- `<ppn-highlight>` — box evidenziato
- `<ppn-callout>` — box informativo con titolo e tipo (info, warning)
- `<ppn-deal>` — card offerta nativa (non usata in queste pagine)

## Design System Papernest (colori e stili)

```
Primary:        #5A51FF / #5a52ff (viola Papernest)
Secondary:      #6c75f4 (viola chiaro, bordi e header tabelle)
CTA Green:      #00c5af
Background:     #f5f5ff (card vantaggi), #f0f3ff (badge), #f1f3ff (sub-header tabelle)
Border:         #e0e7ff (badge), #d8dcff (tabelle), #5A51FF (card offerta)
Text:           #1e1e1e (primary), #555 (secondary), #333 (tertiary)
Badge Fisso:    bg #eef7ee, text #16a34a
Badge Variabile: bg #fff4e6, text #d97706
Border radius:  8px (card), 6px (vantaggi box), 5px (button), 50px (pill badge)
Box shadow:     0 0 15px rgba(0,0,0,0.1) (card), 0 2px 4px rgba(0,0,0,0.05) (button)
Font:           Arial, sans-serif (card), inherit (tabelle)
```

---

*Questa spec è v0.1 — si stabilizza dopo 3-5 modifiche reali sulla pagina gas.*
