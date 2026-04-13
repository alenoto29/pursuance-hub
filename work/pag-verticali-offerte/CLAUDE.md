# CLAUDE.md — pag-verticali-offerte

Tool interattivi per pagine WordPress verticali Papernest (offerte luce/gas/fibra/mobile/acqua prezzo fisso o variabile).

## Struttura

```
pag-verticali-offerte/
├── CLAUDE.md                    ← questo file
└── generali/                    ← tool cross-commodity o riutilizzabili
    └── tool-storico/            ← simulatore risparmio storico (v1: solo luce)
        ├── SPEC.md              ← spec completa (Intent, formula, gotchas, test)
        ├── index.html           ← tool single-file, embeddabile in WP
        ├── data/
        │   └── luce_storico.json
        └── preview/
```

Convenzione sotto-cartelle future:
- `generali/` — tool cross-commodity (es. simulatore storico, widget fornitori comuni)
- `luce/`, `gas/`, `fibra/`, `mobile/` — tool commodity-specific se servono

## Vincoli trasversali

Tutti i tool qui dentro sono **embeddabili in campo `codice_testo` WordPress Flavor**:
- **Single-file HTML**: CSS + JS inline nello stesso file
- **No inline handlers** (`onclick`, `onchange`) — solo `addEventListener`
- **JS wrappato** in `setTimeout(function(){try{...}catch(e){}}, 300)` per WP compat
- **Classi CSS prefissate** per evitare collisioni con altri blocchi WP (es. `.tk-storico-*`)
- **Design system Papernest obbligatorio**: palette, typography, grid 8px da [work/landing-risparmio/design-system/design_tokens.css](../landing-risparmio/design-system/design_tokens.css)
- **No plugin, no dipendenze esterne, no fetch cross-origin** (fetch dati locale via `<script type="application/json">` embedded o file relativo)

## Riferimenti

- Vincoli WP dettagliati: [work/landing-risparmio/skills/wp-page-builder/SKILL.md](../landing-risparmio/skills/wp-page-builder/SKILL.md)
- Design tokens: [work/landing-risparmio/design-system/design_tokens.css](../landing-risparmio/design-system/design_tokens.css)
- Pattern slider: [work/tools-brainstorming/javascript/11-simulatore-costo-annuale.html](../tools-brainstorming/javascript/11-simulatore-costo-annuale.html)
- UX guidance globale: skill `personal/skills/ui-ux-pro-max/`
- Audit post-build: skill `work/audit/migliori gas/skills/ppn-ux-reviewer/`

## Workflow standard per nuovo tool

1. Leggere CLAUDE.md locale del tool
2. Definire SPEC.md (Intent, Inputs, Outputs, Formula, Gotchas, Test Prompt)
3. Generare dati (reali o fittizi) in `data/`
4. Invocare `ui-ux-pro-max` per guidance UX (domain `ux`/`landing`/`color`)
5. Build `index.html` usando design tokens Papernest
6. Audit con `ppn-ux-reviewer` su HTML finale
7. Smoke test locale (browser) + test input degeneri
