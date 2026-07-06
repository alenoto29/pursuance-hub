---
source_agent: seo-scheda-offerta v1.1
prepared_for: frontend-scheda-offerta agent
date: 2026-04-13
seo_gate_score: pending (post-build)
scope: luce monorario + gas (NO bioraria, NO competitor comparison)
output_dir: work/scheda-offerta/acea fix/landing-page/
skill_required: frontend-design
---

# Frontend Design Handoff — Acea Energia Fix (papernest.it)

> **Per l'agente frontend**: leggi questo file dall'inizio alla fine prima di scrivere una sola
> riga di HTML. Tutto ciò che ti serve per costruire la landing page è qui: dati, copy, struttura,
> brand guidelines, JSON-LD, accessibility, responsive, checklist. Non devi cercare altro.
> **IMPORTANTE:** invoca la skill `frontend-design` PRIMA di generare qualsiasi output HTML.

---

## 1. Identità della Pagina

| Campo | Valore |
|-------|--------|
| **URL target** | `/luce-gas/fornitori-energia-elettrica/acea-energia/offerte/acea-energia-fix/` |
| **URL canonico assoluto** | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea-energia/offerte/acea-energia-fix/` |
| **Title tag (Variante A — raccomandato)** | `Acea Energia Fix: luce 0,181€/kWh e gas a prezzo fisso \| papernest` |
| **Meta description (Variante A — raccomandato)** | `Scopri Acea Energia Fix su papernest: luce 100% rinnovabile a 0,181 €/kWh e gas a 0,660 €/Smc, prezzi bloccati 12 mesi. Attiva online.` |
| **hreflang** | `it-IT` |
| **Robots** | `index, follow` |
| **Hub page (interna)** | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea-energia/offerte/` |

### Breadcrumb (visuale + JSON-LD)

```
Home → Luce e Gas → Fornitori energia elettrica → Acea Energia → Acea Energia Fix
```

---

## 2. Brand Guidelines Papernest (Orbit Glass Brutal)

### 2a. Palette Colori (CSS Custom Properties — NON modificare)

```css
:root {
  --pn-navy:     #1f2340;   /* testo principale, bordi, sfondi scuri */
  --pn-purple:   #5a51ff;   /* accent primario, CTA, shadow brutal */
  --pn-lime:     #d9f247;   /* accent secondario highlight, shadow brutal CTA */
  --pn-teal:     #00c5af;   /* accent terziario, chip "ok", shadow h2-block */
  --pn-offwhite: #fffdf7;   /* background pagina */
  --pn-lilac:    #eef0ff;   /* background card dati, hover state */
  --pn-text-soft: rgba(31, 35, 64, 0.72); /* testo secondario */
}
```

**Regola 75/25:**
- **75% brand** → usa SEMPRE le var sopra per: background pagina, testo, bordi, CTA, chip, card data, h2-block shadow
- **25% artistico** → puoi spaziare su: angoli decorativi, gradienti interni alle card, blob di sfondo, hover effects creativi — restando però nel range cromatico della palette (tint/shade delle var)

### 2b. Stile visual (Orbit Glass Brutal)

- **Glass card principale**: `backdrop-filter: blur(24px)`, `background: rgba(255,253,247,0.46)`, bordo `2px solid var(--pn-navy)`, `border-radius: 30px`, shadow brutale `14px 14px 0 var(--pn-purple)`
- **Orbital core**: cerchio navy centrale con bordi tratteggiati concentrici in purple
- **H2 blocks**: bordo `2px solid navy`, `border-radius: 18px`, shadow alternata `8px 8px 0 var(--pn-teal)` / `8px 8px 0 var(--pn-purple)`
- **CTA primary**: `background: navy`, `color: white`, `box-shadow: 6px 6px 0 var(--pn-lime)`, `border-radius: 999px`, hover → translate(2px, 2px) + shadow ridotta
- **CTA ghost**: `background: white`, `border: 2px solid navy`, hover → `background: lilac`
- **Chip**: `border-radius: 999px`, varianti `.main` (navy bg + lime text), `.alt` (lilac bg + purple text), `.ok` (verde chiaro + teal)
- **Data item card**: `background: var(--pn-lilac)`, `border: 1px solid #cfd3ff`, `border-radius: 12px`
- **Background blob**: 3 blob `position:fixed`, `filter:blur(90px)`, animazione `drift 18s ease-in-out infinite alternate`

---

## 3. Dati Ufficiali Offerta (UNICI DATI DA USARE — NO INVENZIONI)

Tutti i prezzi e le date provengono da `offer_config.json`. Non modificarli, non arrotondarli,
non inventarne altri. Fonte primaria: ARERA Portale Offerte snapshot 13/04/2026.

### 3a. Luce — Acea Energia Fix Monorario

| Campo | Valore | Note |
|-------|--------|------|
| **Prezzo F1 (unico)** | **0,181 €/kWh** | Componente energia + commercializzazione |
| **Quota fissa annua** | **96 €/anno** | CVV indipendente da consumi |
| Struttura | **Monorario** | Nessuna distinzione di fascia oraria |
| Energia | 100% rinnovabile | Garanzia d'Origine (Delibera ARG/elt/104/11) |
| Codice offerta ARERA | `000774ESFFL01XXRT4D4027510000000` | |
| Durata blocco | **12 mesi** | Dalla sottoscrizione |
| Validità offerta | **01/04/2026 → 30/04/2026** | Override utente (ARERA dichiara 04/05/2026) |
| Fonte | ARERA Portale Offerte | Snapshot: 13/04/2026 |

### 3b. Gas — Acea Energia Fix

| Campo | Valore | Note |
|-------|--------|------|
| **Prezzo gas (fisso unico)** | **0,660 €/Smc** | Componente energia + commercializzazione |
| **Quota fissa annua** | **96 €/anno** | Stesso CVV della luce |
| Struttura | **Monoraria** | Nessuna distinzione di fascia |
| Sostenibilità | Compensazione CO2 | Crediti di carbonio certificati |
| Codice offerta ARERA | `000774GSFML01XXRT4D4027510000000` | |
| Durata blocco | **12 mesi** | |
| Fonte | ARERA Portale Offerte | Snapshot: 13/04/2026 |

### 3c. Vincoli e modalità

- **Bolletta Web obbligatoria** (fattura solo in PDF via email)
- Attivazione 100% online (web + comparatori online come papernest)
- Pagamento: SDD, bollettino postale, carta di credito, Mybank
- Cooling-off: 14 giorni dalla firma
- Recesso: in qualsiasi momento, senza penali, preavviso 1 mese
- Copertura: 19 regioni italiane (quasi tutta Italia)
- Customer service Acea: **800 38 38 38**

> ⚠️ **DISCLAIMER PREZZI (da includere nella pagina):**
> "Prezzi indicativi soggetti a variazione. Componente energia + commercializzazione bloccata
> 12 mesi, oneri di sistema regolati ARERA non inclusi. Fonte: ARERA Portale Offerte —
> snapshot 13/04/2026. Verificare le condizioni aggiornate su ilportaleofferte.it."

---

## 4. Tipografia

| Ruolo | Font | Weight |
|-------|------|--------|
| H1, numeri grandi, prezzi | `Outfit` | 900 |
| H2, H3 intestazioni card | `Chakra Petch` | 500 / 700 |
| Body, UI, label, chip | `Plus Jakarta Sans` | 400 / 600 / 700 / 800 |

```html
<!-- Google Fonts import obbligatorio -->
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Chakra+Petch:wght@500;700&family=Outfit:wght@300;700;900&display=swap" rel="stylesheet">
```

**Regole H2 papernest:** font-weight `700` (mai 800 — vedi memoria `feedback_h2_font_weight`).

---

## 5. Architettura H-tag Obbligatoria

Non deviare. Niente bioraria, niente competitor comparison.

```
H1: Acea Energia Fix: offerta luce e gas a prezzo bloccato 12 mesi
│
├── H2: Cos'è l'offerta Acea Energia Fix?
│   ├── H3: Come funziona il prezzo fisso 12 mesi
│   └── H3: Luce 100% rinnovabile e gas con compensazione CO2
│
├── H2: Prezzi Acea Fix Luce e Gas: tariffe aggiornate
│   ├── H3: Tariffa luce monorario (F1 unico)
│   ├── H3: Tariffa gas a prezzo fisso unico
│   └── H3: Quota fissa annua e oneri di sistema
│
├── H2: Come attivare Acea Energia Fix su papernest
│   ├── H3: Documenti necessari (POD, PDR, codice fiscale)
│   └── H3: Tempi di attivazione e diritto di recesso
│
├── H2: Acea Fix Gas: prezzo fisso con compensazione CO2
│   ├── H3: Cosa significa compensazione CO2 tramite crediti certificati
│   └── H3: Quanto costa il gas con Acea Energia Fix
│
└── H2: Acea Energia Fix: domande frequenti
    ├── H3: Quanto costa la luce con Acea Energia Fix? [FAQ schema]
    ├── H3: Per quanto tempo è bloccato il prezzo? [FAQ schema]
    ├── H3: Acea Energia Fix è 100% rinnovabile? [FAQ schema]
    ├── H3: Come si attiva su papernest? [FAQ schema]
    ├── H3: Posso recedere prima dei 12 mesi? [FAQ schema]
    ├── H3: La luce è monoraria o bioraria? [FAQ schema]
    ├── H3: Quanto costa il gas? [FAQ schema]
    └── H3: Cosa significa compensazione CO2? [FAQ schema]
```

**Word count target: ≥ 1.500 parole** nel body.

---

## 6. FAQ List (8 domande — testo verbatim per FAQPage schema)

Le 8 FAQ devono essere identiche tra HTML visibile, JSON-LD e content brief. Testo completo
in `output/copy_suggestions_acea-energia-fix_20260413.md` sezione 5 e in `output/jsonld_schema_acea-energia-fix_20260413.json` nel nodo `FAQPage`.

1. Quanto costa la luce con Acea Energia Fix?
2. Per quanto tempo è bloccato il prezzo di Acea Fix?
3. Acea Energia Fix è 100% rinnovabile?
4. Come si attiva Acea Energia Fix su papernest?
5. Posso recedere da Acea Fix prima dei 12 mesi?
6. La luce di Acea Fix è monoraria o bioraria?
7. Quanto costa il gas con Acea Fix?
8. Cosa significa compensazione CO2 del gas Acea Fix?

---

## 7. Internal Linking

Inserire i 5 link interni con anchor text esatti nel body della pagina:

| Anchor text | Path | Posizione |
|-------------|------|-----------|
| `offerte luce a prezzo fisso` | `/offerte/luce/` | H2 "Cos'è" o intro |
| `fornitore Acea Energia` | `/fornitori/acea-energia/` | H2 "Cos'è", introduzione brand |
| `tariffa fissa vs variabile` | `/guide/tariffa-fissa-vs-variabile/` | H3 "Come funziona prezzo fisso" |
| `offerte gas 2026` | `/offerte/gas/` | H2 "Acea Fix Gas" |
| `mercato libero dell'energia` | `/guide/mercato-libero/` | H2 "Cos'è" o FAQ |

Regole: anchor esatti, no varianti, no duplicati, no nofollow (sono interni).

---

## 8. CTA Guidance (papernest activation)

| Posizione | Copy CTA | Stile |
|-----------|----------|-------|
| Above fold (subito dopo H1 + intro) | `Confronta e attiva Acea Energia Fix →` | Primary (navy + lime shadow) |
| Dopo tabella prezzi | `Calcola il tuo risparmio →` | Primary |
| Fine sezione gas | `Attiva luce e gas con papernest →` | Primary |
| Fine pagina (prima della FAQ) | `Passa ad Acea Energia Fix →` | Primary |
| Sezione contatti / footer info | `Chiama Acea Energia: 800 38 38 38` | Ghost (non è la CTA principale) |

**Regole copy CTA:**
- Mai "Clicca qui" — sempre orientato al beneficio
- La CTA primaria deve linkare al funnel papernest, non al sito Acea Energia
- Tono: invito, non comando aggressivo

---

## 9. JSON-LD Verbatim (da inserire nel `<head>`)

Copiare **esattamente** il contenuto di `output/jsonld_schema_acea-energia-fix_20260413.json`
all'interno di un tag `<script type="application/ld+json"></script>` nel `<head>` della pagina.

Il file contiene un singolo `@graph` con 7 nodi:
1. `WebPage` — `@id` = canonical URL
2. `Product` Luce — 1 Offer monorario, `price: "0.181"`, `priceValidUntil: "2026-04-30"`
3. `Product` Gas — 1 Offer prezzo unico, `price: "0.660"`, `priceValidUntil: "2026-04-30"`
4. `FAQPage` — 8 Question/Answer (testo completo, no placeholder)
5. `BreadcrumbList` — 5 livelli
6. `Organization` Acea Energia — `vatID: "07305361003"`, `telephone: "+39-800-38-38-38"`, parentOrganization Acea S.p.A.
7. `Organization` papernest — publisher e offeredBy

**Pre-deploy:**
- Validare su [validator.schema.org](https://validator.schema.org) — 0 errori, 0 warning critici
- Verificare che `priceValidUntil` sia `2026-04-30` (override utente, NON 2026-05-04)
- Verificare che NON ci sia bioraria/F91 in nessun nodo
- Verificare che le 8 FAQ siano testualmente identiche tra HTML visibile e JSON-LD

---

## 10. Accessibility (WCAG AA)

- **Contrasto testo/sfondo**: navy `#1f2340` su offwhite `#fffdf7` = ratio 14.7:1 (AAA OK)
- **Contrasto testo CTA**: white su navy = ratio 14.7:1 (AAA OK)
- **Contrasto chip lime**: navy text su lime `#d9f247` = ratio 9.5:1 (AAA OK)
- **Focus visible**: outline `3px solid var(--pn-purple)` su tutti gli elementi interattivi (CTA, link, input)
- **ARIA labels**: tutti i CTA hanno `aria-label` descrittivo (es. `aria-label="Confronta e attiva Acea Energia Fix su papernest"`)
- **Heading hierarchy**: 1 H1 → H2 (max 5) → H3 (max 3 per H2). Niente skip di livello
- **Alt text immagini**: ogni `<img>` ha alt descrittivo. Immagini decorative: `alt=""` + `role="presentation"`
- **Tabelle prezzi**: usare `<thead>` + `<tbody>` + `<th scope="col">` per screen reader
- **FAQ**: usare `<details>` + `<summary>` o struttura `<dl><dt><dd>` con ARIA `aria-expanded`
- **Lingua**: `<html lang="it">` obbligatorio
- **Skip link**: `<a href="#main">Salta al contenuto</a>` come primo elemento del `<body>`

---

## 11. Responsive Breakpoints

| Breakpoint | Range | Note |
|------------|-------|------|
| Mobile S | ≤ 360px | Tipografia minima, container `100% - 22px` |
| Mobile L | 361-480px | Default mobile, single column, CTA full-width |
| Tablet | 481-980px | Container `100% - 90px`, 2 colonne dove possibile |
| Desktop | > 980px | Container `min(980px, calc(100% - 30vw))`, 2-3 colonne, glass card centrale |

**Regole responsive:**
- Tabella prezzi: scroll orizzontale su mobile (`overflow-x: auto`)
- CTA primaria: full-width su mobile, inline-block su desktop
- H1: `clamp(2rem, 6vw, 3.5rem)` per scaling fluido
- Spacing sezioni: `clamp(36px, 6vw, 72px)` tra H2
- Background blob: nascondere su mobile (`@media (max-width: 480px) { display: none; }`) per performance

---

## 12. Deliverable Checklist per il Frontend Agent

Prima di consegnare l'HTML finale, verificare TUTTE le voci:

### Identità & SEO
- [ ] Title tag esatto in `<title>` e `<meta property="og:title">`
- [ ] Meta description esatta in `<meta name="description">` e `<meta property="og:description">`
- [ ] `<link rel="canonical" href="...">` con URL canonico assoluto
- [ ] `<html lang="it">`
- [ ] `<meta name="robots" content="index, follow">`
- [ ] hreflang `it-IT`

### Contenuto
- [ ] H1 unico con keyword `acea fix luce` (o variant brand)
- [ ] 5 H2 nella sequenza definita in sezione 5
- [ ] Word count body ≥ 1.500 parole
- [ ] 8 FAQ con testo identico a JSON-LD
- [ ] 5 internal link inseriti con anchor esatti (sezione 7)
- [ ] Disclaimer prezzi visibile in fondo alla sezione tariffe

### Dati
- [ ] Prezzo luce: `0,181 €/kWh` (mai `0.181`, usare virgola italiana)
- [ ] Prezzo gas: `0,660 €/Smc`
- [ ] Quote fisse: `96 €/anno` (entrambe)
- [ ] Validità: `01/04/2026 → 30/04/2026` o `valida fino al 30/04/2026`
- [ ] Durata blocco: `12 mesi`
- [ ] Customer service Acea: `800 38 38 38` presente almeno 1 volta
- [ ] PIVA Acea Energia: `07305361003` nel footer info o struttura legale
- [ ] Bolletta Web obbligatoria menzionata come vincolo trasparente

### Sostenibilità
- [ ] Luce: "100% Garanzia d'Origine" / "100% rinnovabile" + delibera ARG/elt/104/11
- [ ] Gas: "compensazione CO2" + "crediti di carbonio certificati"
- [ ] Distinzione chiara tra "luce verde" e "gas con offset" (no greenwashing)

### JSON-LD
- [ ] Tag `<script type="application/ld+json">` nel `<head>`
- [ ] Contenuto verbatim da `jsonld_schema_acea-energia-fix_20260413.json`
- [ ] Validato su validator.schema.org (0 errori)
- [ ] `priceValidUntil` = `2026-04-30` (NON 2026-05-04)
- [ ] Nessuna menzione bioraria/F91 in nessun nodo

### Design System
- [ ] Skill `frontend-design` invocata prima della scrittura HTML
- [ ] Solo CSS custom properties della palette (no colori hardcoded fuori palette)
- [ ] Glass card principale con backdrop-filter
- [ ] H2 blocks con shadow alternata teal/purple
- [ ] CTA primary con shadow brutale lime
- [ ] Font Outfit (H1/prezzi), Chakra Petch (H2/H3), Plus Jakarta Sans (body)
- [ ] H2 font-weight 700 (mai 800)

### Accessibility
- [ ] Heading hierarchy corretta (no skip)
- [ ] Contrasto AA su tutto il testo
- [ ] Focus visible su elementi interattivi
- [ ] ARIA labels su CTA
- [ ] Alt text su immagini
- [ ] Skip link
- [ ] Lingua HTML

### Responsive
- [ ] Mobile (≤480px): testato, single column, CTA full-width
- [ ] Tablet (481-980px): testato
- [ ] Desktop (>980px): testato, container centrato

### Validazione finale
- [ ] HTML validato su validator.w3.org (0 errori)
- [ ] JSON-LD validato su validator.schema.org (0 errori)
- [ ] Lighthouse: Performance ≥ 90, Accessibility ≥ 95, SEO 100
- [ ] Nessun inline style > 500 caratteri (regola QA)
- [ ] Nessun tag non chiuso

**Output finale:** `acea fix/landing-page/acea-energia-fix_v1.html`
