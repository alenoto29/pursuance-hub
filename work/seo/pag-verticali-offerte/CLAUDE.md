# CLAUDE.md — pag-verticali-offerte

Pagine WordPress verticali Papernest. Due famiglie di pagine + tool shared.

## Struttura

```
pag-verticali-offerte/
├── CLAUDE.md                  ← questo file (root)
├── offerte-vert/              ← template 10-blocchi per 5 pagine verticali offerte
│   ├── CLAUDE.md              ← entry point (leggere PRIMA di lavorare qui)
│   ├── SPEC.md                ← contratto dei 10 blocchi
│   ├── components/            ← 10 file HTML (1 per blocco)
│   ├── data/                  ← JSON per commodity (luce, gas, fibra, mobile, acqua)
│   ├── pages/                 ← output assemblato (non editare a mano)
│   └── skills/assemble-page/  ← build skill (components + data → pages)
│
├── fornitori-vert/            ← pagine verticali fornitori-centric (TBD)
│
├── generali/                  ← tool cross-commodity shared
│   ├── tool-storico/          ← simulatore storico prezzi (v1: solo luce)
│   └── provider-carousel/     ← carousel logo fornitori (usato da offerte-vert blocco 9 + fornitori-vert)
│
└── INPUT/                     ← screenshot / brief / riferimenti visivi
```

## Routing — quale sotto-progetto

| Task | Dove lavorare | Entry point |
|---|---|---|
| Template 5 pagine offerte (luce/gas/fibra/mobile/acqua) | `offerte-vert/` | `offerte-vert/CLAUDE.md` |
| Pagine fornitori-centric | `fornitori-vert/` | TBD |
| Tool cross-commodity (simulatore, carousel shared) | `generali/` | guardare SPEC.md del singolo tool |

## Vincoli trasversali (valgono ovunque qui dentro)

Tutti gli output sono **embeddabili nei campi `codice_intro` / `codice_testo` WordPress Flavor**:

### Technical
- **Single-file HTML**: CSS + JS inline, no dipendenze esterne
- **No inline handlers** (`onclick`, `onchange`) — solo `addEventListener`
- **JS è permesso e spesso necessario** (accordion, slider, filtri, scroll carousel). Va sempre **wrappato** in `setTimeout(function(){try{...}catch(e){}}, 300)` per compatibilità WP. Non c'è un limite di quantità — preferire però approcci dichiarativi (CSS-only) quando fanno lo stesso lavoro con meno codice.
- **Classi CSS prefissate** per evitare collisioni (`.pvo-*` per offerte-vert, `.pvf-*` per fornitori-vert, `.tk-*` per tool generali)
- **No plugin, no fetch cross-origin** (dati via `<script type="application/json">` embedded o file relativo)

### Design System (gate obbligatorio)
Leggere `work/seo/design-system/CLAUDE.md` **prima** di scrivere qualsiasi HTML/CSS, e usare `work/seo/design-system/design_tokens.css` per i valori. Riferimenti rapidi:

- **Palette**: solo colori papernest — Primary `#5a52ff` (brand/CTA), Navy `#212430` (testo/header), Stone 200 `#e7e5e4` (border/divider), Stone 500 `#79716b` (text secondary), Success `#00bc7d`, Destructive `#ff2056`, Warning `#fd9a00`, Teal `#02c5ae`. Mai inventare varianti.
- **Typography**: Avenir (heading + body). Scala: HERO 36/48/60/72px, HEADING xl 20 / lg 18 / base 16 / sm 14, BODY lg 16 / base 14 / sm 12. Weight 800 per titoli principali, 500 per label/subtitle, 400 per body, 350 per body leggero. **H2 font-weight 700** (mai 800 — eccezione documentata, vedi memory `feedback_h2_font_weight`).
- **Spacing**: grid 8px. Scala `4 · 8 · 12 · 16 · 20 · 24 · 32 · 40 · 48 · 64 · 80 · 96 · 128`. **Non modificare padding/gap dei componenti** (regola design team, Gestalt).
- **Border radius**: scala `2 · 4 · 6 · 8 · 12 · 16 · 24 · 32 · 9999`. Card/container `8px`, input/tag `6px`, pill/button `9999`. Modifiche solo in intervalli di 5px. ppn-shape: 18px top-left + bottom-right (brand).
- **Shadow card**: `0 2px 12px 1px rgba(127,131,152,0.20)` (card elevata, offerte/deal).
- **Icone**: Lucide (outline only, no filled). Sizes 16/24/32/48.
- **Inline style**: mai > 500 char. Tutto via classi `.pvo-*` / `.pvf-*` e custom properties da `design_tokens.css`.

### Workflow — UX guidance
Prima di scrivere un componente nuovo, invocare la skill **`ui-ux-pro-max`** (`personal/skills/ui-ux-pro-max/`) per guidance UX: domain `ux` (layout/hierarchy), `color` (combinazioni palette), `landing` (pattern conversione). Serve come reference, non sostituisce il design system Papernest — i token restano vincolanti.

### Struttura pagina — read-before-edit (obbligatorio)
Prima di editare una pagina offerta/verticale: **leggere il file e riassumere la struttura reale** (sezioni, podio + n card, offerte per tipo, dual luce-gas vs solo-elettrico). NON assumere il layout per analogia con un'altra pagina. Confermare la struttura prima di modificare.
- **Dual luce-gas ≠ solo-luce**: layout, podio e numero card/offerte-per-tipo differiscono. Verificare nel file, non dedurre.
- **Ogni variante è distinta**: NON duplicare FAQ, H2 o testo editoriale tra pagine luce/gas/price-type. Vale anche (soprattutto) quando solo una variante è pubblicata — le altre devono restare diverse.

## Riferimenti

- Design tokens: `work/seo/design-system/` (gate obbligatorio)
- Pattern slider / carousel: `work/seo/tools-brainstorming/javascript/`
- UX guidance: skill `personal/skills/ui-ux-pro-max/`
- Audit post-build: skill `work/seo/audit/migliori gas/skills/ppn-ux-reviewer/`
- Sentiment data (usata da `offerte-vert` blocchi 6-7): `work/seo/sentiment-energia/insights/`

## Workflow standard per nuovo tool/componente

1. Leggere il CLAUDE.md locale del sotto-progetto (`offerte-vert/` o `fornitori-vert/`)
2. Leggere la SPEC.md per il contratto del blocco/tool
3. Leggere `work/seo/design-system/CLAUDE.md` + controllare i token in `design_tokens.css`
4. Invocare `ui-ux-pro-max` per guidance UX (domain `ux`/`landing`/`color`) — reference, non sostituisce i token papernest
5. Build del componente: HTML + CSS (classi prefissate) + JS minimo wrappato dove serve
6. Audit con `ppn-ux-reviewer`
7. Smoke test locale (browser) + test input degeneri (dati vuoti, mobile <768px, commodity diverse)
