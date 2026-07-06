---
source_agent: seo-scheda-offerta (multi-offer mode)
prepared_for: frontend-scheda-offerta agent
offer: Octopus Fissa 12M
date: 2026-04-13
seo_gate_score: pending (target ≥ 90/100)
scope: luce monorario + gas (entrambi prezzo fisso 12 mesi, 100% rinnovabili GSE)
output_dir: octopus 12 m/landing-page/
skill_required: frontend-design
---

# Frontend Design Handoff — Octopus Fissa 12M (papernest.it)

> **Per l'agente frontend**: leggi questo file dall'inizio alla fine prima di scrivere una sola
> riga di HTML. Tutto ciò che ti serve per costruire la landing page Octopus Fissa 12M è qui:
> dati, copy, struttura, brand guidelines, JSON-LD verbatim. Non devi cercare altro.
> Dopo aver letto, **aspetta il prompt utente** che ti descriverà il layout specifico.
> **IMPORTANTE:** invocare la skill `frontend-design` PRIMA di generare qualsiasi HTML.

---

## 1. Identità della Pagina

| Campo | Valore |
|-------|--------|
| **Brand offerta** | Octopus Energy (Octopus Energy Italia S.r.l.) |
| **Nome offerta** | Octopus Fissa 12M |
| **URL target (path)** | `/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/` |
| **URL canonico assoluto** | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/` |
| **Title tag (Variante A raccomandata)** | `Octopus Fissa 12M: luce 0,132 €/kWh + gas \| papernest` |
| **Meta description (Variante A)** | `Scopri Octopus Fissa 12M su papernest: luce a 0,132 €/kWh 100% rinnovabile + gas a 0,540 €/Smc, prezzi bloccati 12 mesi. Attiva online.` |
| **hreflang** | `it-IT` |
| **Robots** | `index, follow` |
| **Hub page (linking)** | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/` |

### Breadcrumb (visuale + JSON-LD)
```
Home → Luce e Gas → Fornitori energia elettrica → Octopus Energy → Octopus Fissa 12M
```

---

## 2. Brand Guidelines — Orbit Glass Brutal con accent Octopus

### 2a. Palette CSS (base papernest, **CON accent magenta Octopus**)

Il sistema visivo resta **Orbit Glass Brutal** (bordi navy 2px, shadow brutale, glass card,
blob bg). Il vero brand Octopus usa dark navy + magenta/pink + verde lime: per coerenza
brand-aware si introduce un **accent magenta** in sostituzione parziale del purple sui CTA e
sulle shadow card del prodotto Octopus. Le altre var papernest restano invariate.

```css
:root {
  --pn-navy:     #1f2340;   /* testo principale, bordi, sfondi scuri */
  --pn-purple:   #5a51ff;   /* accent base papernest (alt sui blob bg) */
  --pn-lime:     #d9f247;   /* accent secondario shadow CTA */
  --pn-teal:     #00c5af;   /* accent terziario, chip "ok" green energy */
  --pn-offwhite: #fffdf7;   /* background pagina */
  --pn-lilac:    #eef0ff;   /* card data, hover state */
  --pn-text-soft: rgba(31, 35, 64, 0.72);

  /* === ACCENT OCTOPUS (uso limitato 25% artistico) === */
  --octo-magenta: #ff3576;  /* shadow brutale card prodotto + chip Octopus */
  --octo-deep:    #100030;  /* alt navy più profondo per pannelli prodotto */
}
```

**Regola applicata 75/25:**
- **75% papernest** → background pagina, testo, body H2 blocks, CTA primaria → palette base.
- **25% Octopus accent** → shadow brutale della glass card principale può essere
  `14px 14px 0 var(--octo-magenta)` (invece del purple), chip prodotto `.chip.brand` con
  background magenta + testo offwhite, badge "100% green" in `--pn-teal` (rimanda alle
  rinnovabili).

### 2b. Tipografia (invariata da papernest)

| Ruolo | Font | Weight |
|-------|------|--------|
| H1, numeri grandi, prezzi | `Outfit` | 900 |
| H2, H3 intestazioni card | `Chakra Petch` | 500 / 700 |
| Body, UI, label, chip | `Plus Jakarta Sans` | 400 / 600 / 700 / 800 |

```html
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Chakra+Petch:wght@500;700&family=Outfit:wght@300;700;900&display=swap" rel="stylesheet">
```

### 2c. Stile Visual

- **Glass card principale**: `backdrop-filter: blur(24px)`, `background: rgba(255,253,247,0.46)`,
  bordo `2px solid var(--pn-navy)`, `border-radius: 30px`, shadow brutale
  `14px 14px 0 var(--octo-magenta)` (accent Octopus).
- **Orbital core**: cerchio navy centrale con bordi tratteggiati concentrici, contenente il
  prezzo principale `0,132 €/kWh` in Outfit 900 lime.
- **H2 blocks**: bordo `2px solid navy`, `border-radius: 18px`, shadow alternata teal/purple
  (oppure teal/magenta per richiamare l'accent Octopus sulle sezioni prodotto).
- **CTA primary**: `background: navy`, `color: white`, `box-shadow: 6px 6px 0 var(--pn-lime)`,
  `border-radius: 999px`, hover translate(2px, 2px).
- **CTA ghost**: `background: white`, `border: 2px solid navy`, hover `background: lilac`.
- **Chip Octopus brand**: `background: var(--octo-magenta)`, `color: var(--pn-offwhite)`,
  `border-radius: 999px` — usata per "Octopus Energy" header.
- **Chip green energy**: `background: var(--pn-teal)`, `color: var(--pn-navy)` — per
  "100% rinnovabile GSE".
- **Background blob**: 3 blob `position: fixed`, `filter: blur(90px)`, animazione
  `drift 18s ease-in-out infinite alternate`. Per Octopus si suggerisce 1 blob magenta + 1 teal
  + 1 lime (al posto del purple) per riprendere la palette brand.

### 2d. Spacing & Layout

- Container width: `min(980px, calc(100% - 30vw))` desktop, `100% - 90px` tablet, `100% - 22px` mobile
- Gap tra sezioni principali: `18px` (grid), `36px` (sezione below)
- Padding card principale: `34px` desktop, `20px` mobile
- `line-height: 1.35` body, `0.95` H1 display

---

## 3. Dati Ufficiali Offerta (UNICI DATI DA USARE — NO INVENZIONI)

Tutti i prezzi e parametri sono estratti da `octopus 12 m/offer_config.json`,
fonte primaria ARERA Portale Offerte XML aggiornamento 2026-04-13.

### 3a. Luce — Octopus Fissa 12M (monorario)

| Campo | Valore | Note |
|-------|--------|------|
| **Prezzo energia (F1, monorario)** | **0,132 €/kWh** | Prezzo unico tutto il giorno |
| **Quota fissa annua** | **72 €/anno** | Indipendente dai consumi |
| **Quota fissa mensile** | **6 €/mese** | Equivalente mensile |
| Struttura | Monorario | Nessuna distinzione di fascia |
| Energia | 100% rinnovabile certificata GSE | Garanzie d'Origine |
| Consumo massimo | 10.000 kWh/anno | |
| Potenza massima | 10 kW | |
| Cauzione | 16 €/kW di potenza impegnata | Es. 48 € per 3 kW |
| Codice offerta ARERA | `000129ESFML38` | XML 2026-04-13 |
| Inizio validità | 10/04/2026 | |
| **Fine validità** | **30/04/2026** | Override utente; ARERA dichiara 15/04/2026 |
| Fonte | ARERA Portale Offerte | Aggiornamento 13/04/2026 |

### 3b. Gas — Octopus Fissa 12M

| Campo | Valore | Note |
|-------|--------|------|
| **Prezzo gas (fisso)** | **0,540 €/Smc** | Prezzo unico monorario |
| **Quota fissa annua** | **84 €/anno** | Indipendente dai consumi |
| **Quota fissa mensile** | **7 €/mese** | Equivalente mensile |
| Struttura | Monorario | |
| Consumo massimo | 10.000 Smc/anno | |
| Cauzione | Scalata 30 €→300 € per fascia consumo | (vedi tabella sotto) |
| Codice offerta ARERA | `000129GSFML58` | XML 2026-04-13 |
| Fonte | ARERA Portale Offerte | Aggiornamento 13/04/2026 |

**Cauzione gas progressiva:**
- Fino a 500 Smc/anno → 30 €
- Fino a 1.500 Smc/anno → 90 €
- Fino a 2.500 Smc/anno → 150 €
- Fino a 5.000 Smc/anno → 300 €
- Oltre 5.000 Smc/anno → una mensilità di consumo medio

### 3c. Modalità contrattuali

- **Attivazione:** solo online
- **Pagamento:** SDD (addebito diretto) oppure bonifico bancario
- **Diritto di ripensamento:** 14 giorni dalla firma del contratto
- **Preavviso di recesso:** 1 mese, senza penali
- **Modifiche unilaterali:** preavviso 3 mesi + diritto di recesso senza oneri
- **Customer service:** 02 3858 2776 / ciao@octopusenergy.it

> ⚠️ **DISCLAIMER PREZZI (da includere visibile in pagina):**
> "Prezzi indicativi soggetti a variazione. Fonte: ARERA Portale Offerte — 13/04/2026.
> Validità offerta: 10/04/2026 → 30/04/2026. Verificare le condizioni aggiornate su
> octopusenergy.it e su ilportaleofferte.it prima dell'attivazione."

---

## 4. Tipografia e Hierarchy

Riferimento sezione 2b. Casi d'uso per font weight:

| Elemento | Font | Weight | Esempio |
|----------|------|--------|---------|
| H1 display | Outfit | 900 | "Octopus Fissa 12M" |
| Numeri prezzo grandi | Outfit | 900 | "0,132 €/kWh" |
| H2 sezione | Chakra Petch | 700 | "Cos'è Octopus Fissa 12M?" |
| H3 sottosezione | Chakra Petch | 500 | "Documenti necessari" |
| Body principale | Plus Jakarta Sans | 400 | testo paragrafi |
| Body bold inline | Plus Jakarta Sans | 700 | `<strong>` keyword |
| UI label / chip | Plus Jakarta Sans | 600 / 800 | "100% rinnovabile" |
| Disclaimer / small | Plus Jakarta Sans | 400 | "Fonte: ARERA..." |

---

## 5. Architettura H-tag Obbligatoria

```
H1: Octopus Fissa 12M: luce e gas a prezzo fisso per 12 mesi, 100% rinnovabili
│
├── H2: Cos'è Octopus Fissa 12M?
│   ├── H3: Octopus Energy in Italia: chi è il fornitore
│   └── H3: Il Manifesto della trasparenza radicale
│
├── H2: Prezzi Octopus Fissa 12M luce e gas: tariffe trasparenti
│   ├── H3: Tabella prezzi luce monorario
│   ├── H3: Tabella prezzi gas
│   └── H3: Esempio di bolletta mensile
│
├── H2: 100% rinnovabile: cosa significa la certificazione GSE
│   └── H3: Come funziona la Garanzia d'Origine
│
├── H2: Come attivare Octopus Fissa 12M su papernest
│   ├── H3: Documenti necessari
│   └── H3: Tempi di attivazione e diritto di recesso (14 giorni)
│
├── H2: Octopus Fissa 12M Gas: prezzo bloccato e condizioni
│   ├── H3: Quanto costa il gas con Octopus Fissa 12M
│   └── H3: Cauzione gas e modalità di pagamento
│
└── H2: Octopus Fissa 12M: domande frequenti
    [10 H3 in formato Q + A — vedi Sezione 6]
```

**Word count target: ≥ 1.500 parole**. Massimo 1 H1.

---

## 6. FAQ List (10 Q&A complete)

Le 10 FAQ sono pronte all'uso (Q + risposta full text) nel file
`octopus 12 m/output/copy_suggestions_octopus-fissa-12m_20260413.md` sezione 4.

Riepilogo domande (per architettura H3 + FAQPage schema):

1. Quanto costa la luce con Octopus Fissa 12M?
2. Per quanto tempo è bloccato il prezzo di Octopus Fissa 12M?
3. L'energia di Octopus Fissa 12M è davvero 100% rinnovabile?
4. Come si attiva Octopus Fissa 12M su papernest?
5. Posso recedere da Octopus Fissa 12M prima dei 12 mesi?
6. Octopus Fissa 12M è monoraria o bioraria?
7. Quanto costa il gas con Octopus Fissa 12M?
8. Quali sono i limiti di consumo di Octopus Fissa 12M?
9. È richiesto un deposito cauzionale con Octopus?
10. Cos'è il Manifesto di Octopus Energy?

> Ogni FAQ va resa con: `<details>` + `<summary>` accordion CSS-only, contenuto ARIA-compliant,
> e markup `FAQPage` nella JSON-LD (sezione 9 di questo handoff).

---

## 7. Internal Linking

Link interni obbligatori (anchor + path):

| Anchor | Path | Posizione consigliata |
|--------|------|----------------------|
| `offerte luce a prezzo fisso` | `/offerte/luce/` | H2 "Cos'è" |
| `fornitore Octopus Energy` | `/fornitori/octopus-energy/` | breadcrumb / intro |
| `tariffa fissa vs variabile` | `/guide/tariffa-fissa-vs-variabile/` | H2 "Prezzi" |
| `offerte gas 2026` | `/offerte/gas/` | H2 "Gas" |
| `energia 100% rinnovabile` | `/guide/energia-rinnovabile/` | H2 "100% rinnovabile" |

**Link esterni autorevoli (max 3, `rel="external"`):**
- [octopusenergy.it/manifesto](https://octopusenergy.it/manifesto) — sezione brand
- [ilportaleofferte.it](https://www.ilportaleofferte.it/) — disclaimer prezzi
- [GSE](https://www.gse.it/) — sezione 100% rinnovabile

---

## 8. Mappa CTA (papernest activation funnel)

| Posizione | CTA copy | Stile | Note |
|-----------|----------|-------|------|
| **Above fold** (dopo intro + tabella prezzi) | "Attiva Octopus Fissa 12M →" | `.cta.primary` | CTA primaria — massima visibilità |
| **Dopo H2 "Prezzi"** | "Calcola la tua bolletta →" | `.cta.primary` | CTA intermedia |
| **Dopo H2 "100% rinnovabile"** | "Scopri se conviene a te →" | `.cta.ghost` | Educational |
| **Prima delle FAQ** | "Passa a Octopus su papernest →" | `.cta.primary` | CTA finale |

**Tono CTA:**
- Mai generico ("Clicca qui", "Scopri di più").
- Mai aggressivo o urgenza fittizia ("Solo per oggi!", "Risparmia subito!") — incoerente
  col Manifesto Octopus.
- Sempre orientato al beneficio o all'azione concreta.
- Tutte le CTA puntano al funnel di attivazione papernest, non al sito Octopus diretto.

---

## 9. JSON-LD Schema.org (verbatim — copia esatta nel `<head>`)

Inserire il blocco seguente verbatim nel `<head>` della pagina come
`<script type="application/ld+json">`. Validare su https://validator.schema.org prima del deploy.
Aggiornare `priceValidUntil` (`2026-04-30`) ad ogni nuovo aggiornamento ARERA.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/",
      "name": "Octopus Fissa 12M: luce e gas a prezzo fisso 100% green | papernest",
      "description": "Scopri Octopus Fissa 12M su papernest: luce a 0,132 €/kWh 100% rinnovabile + gas a 0,540 €/Smc, prezzi bloccati 12 mesi. Attivazione online.",
      "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/",
      "inLanguage": "it-IT",
      "publisher": { "@type": "Organization", "@id": "https://www.papernest.it/#organization" },
      "breadcrumb": { "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#breadcrumb" },
      "dateModified": "2026-04-13",
      "about": [
        { "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#product-luce" },
        { "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#product-gas" }
      ],
      "mentions": [{ "@type": "Organization", "@id": "https://octopusenergy.it/#organization" }]
    },
    {
      "@type": "Product",
      "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#product-luce",
      "name": "Octopus Fissa 12M Luce",
      "alternateName": ["Octopus Fissa 12M", "Octopus Energy Fissa 12M Luce"],
      "description": "Tariffa luce a prezzo fisso di Octopus Energy Italia. Monorario 0,132 €/kWh + 72 €/anno. 100% rinnovabile certificata GSE. Bloccato 12 mesi. Fonte ARERA 13/04/2026.",
      "brand": { "@type": "Brand", "name": "Octopus Energy", "@id": "https://octopusenergy.it/#organization" },
      "category": "Offerta energia elettrica mercato libero",
      "offers": {
        "@type": "Offer",
        "name": "Octopus Fissa 12M Luce — Monorario",
        "url": "https://octopusenergy.it/le-nostre-tariffe",
        "priceCurrency": "EUR", "price": "0.132",
        "priceSpecification": [
          { "@type": "UnitPriceSpecification", "name": "Prezzo energia (monorario, F1 unico)", "price": "0.132", "priceCurrency": "EUR", "unitText": "kWh" },
          { "@type": "UnitPriceSpecification", "name": "Quota fissa annua", "price": "72", "priceCurrency": "EUR", "unitText": "anno" }
        ],
        "availability": "https://schema.org/InStock",
        "validFrom": "2026-04-10",
        "priceValidUntil": "2026-04-30",
        "seller": { "@type": "Organization", "@id": "https://octopusenergy.it/#organization", "name": "Octopus Energy Italia S.r.l." },
        "offeredBy": { "@type": "Organization", "@id": "https://www.papernest.it/#organization", "name": "papernest Italia" }
      }
    },
    {
      "@type": "Product",
      "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#product-gas",
      "name": "Octopus Fissa 12M Gas",
      "description": "Tariffa gas prezzo fisso monorario 0,540 €/Smc + 84 €/anno. Bloccato 12 mesi. Fonte ARERA 13/04/2026.",
      "brand": { "@type": "Brand", "name": "Octopus Energy", "@id": "https://octopusenergy.it/#organization" },
      "category": "Offerta gas naturale mercato libero",
      "offers": {
        "@type": "Offer",
        "name": "Octopus Fissa 12M Gas — Prezzo Fisso",
        "url": "https://octopusenergy.it/le-nostre-tariffe",
        "priceCurrency": "EUR", "price": "0.540",
        "priceSpecification": [
          { "@type": "UnitPriceSpecification", "name": "Prezzo gas (fisso monorario)", "price": "0.540", "priceCurrency": "EUR", "unitText": "Smc" },
          { "@type": "UnitPriceSpecification", "name": "Quota fissa annua", "price": "84", "priceCurrency": "EUR", "unitText": "anno" }
        ],
        "availability": "https://schema.org/InStock",
        "validFrom": "2026-04-10",
        "priceValidUntil": "2026-04-30",
        "seller": { "@type": "Organization", "@id": "https://octopusenergy.it/#organization", "name": "Octopus Energy Italia S.r.l." },
        "offeredBy": { "@type": "Organization", "@id": "https://www.papernest.it/#organization", "name": "papernest Italia" }
      }
    },
    {
      "@type": "FAQPage",
      "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#faq",
      "mainEntity": [
        { "@type": "Question", "name": "Quanto costa la luce con Octopus Fissa 12M?", "acceptedAnswer": { "@type": "Answer", "text": "Il prezzo dell'energia elettrica è di 0,132 €/kWh, struttura monoraria. Si aggiunge una quota fissa di 72 €/anno (6 €/mese). Fonte ARERA 13/04/2026." } },
        { "@type": "Question", "name": "Per quanto tempo è bloccato il prezzo di Octopus Fissa 12M?", "acceptedAnswer": { "@type": "Answer", "text": "Il prezzo (luce e gas) resta fisso per 12 mesi dalla data di attivazione. Modifiche unilaterali possibili solo con preavviso 3 mesi e diritto di recesso senza oneri." } },
        { "@type": "Question", "name": "L'energia di Octopus Fissa 12M è davvero 100% rinnovabile?", "acceptedAnswer": { "@type": "Answer", "text": "Sì, certificata 100% da fonti rinnovabili tramite Garanzie d'Origine GSE in conformità alla direttiva CE 2009/28/CE. La certificazione è esplicitata nel contratto." } },
        { "@type": "Question", "name": "Come si attiva Octopus Fissa 12M su papernest?", "acceptedAnswer": { "@type": "Answer", "text": "Attivazione solo online. Servono codice POD/PDR, codice fiscale, IBAN. Tempi 30–60 giorni lavorativi. 14 giorni di diritto di ripensamento dalla firma." } },
        { "@type": "Question", "name": "Posso recedere da Octopus Fissa 12M prima dei 12 mesi?", "acceptedAnswer": { "@type": "Answer", "text": "Sì, con preavviso di 1 mese, senza penali. Il blocco prezzo dura 12 mesi ma non è vincolante per la durata." } },
        { "@type": "Question", "name": "Octopus Fissa 12M è monoraria o bioraria?", "acceptedAnswer": { "@type": "Answer", "text": "Monoraria. Unico prezzo 0,132 €/kWh valido tutto il giorno. Octopus ha scelto il monorario per coerenza col Manifesto di trasparenza." } },
        { "@type": "Question", "name": "Quanto costa il gas con Octopus Fissa 12M?", "acceptedAnswer": { "@type": "Answer", "text": "0,540 €/Smc (struttura monoraria) + quota fissa 84 €/anno (7 €/mese). Fonte ARERA 13/04/2026." } },
        { "@type": "Question", "name": "Quali sono i limiti di consumo di Octopus Fissa 12M?", "acceptedAnswer": { "@type": "Answer", "text": "Luce: fino a 10.000 kWh/anno, potenza massima 10 kW. Gas: fino a 10.000 Smc/anno. Per utenze domestiche bassa tensione." } },
        { "@type": "Question", "name": "È richiesto un deposito cauzionale con Octopus?", "acceptedAnswer": { "@type": "Answer", "text": "Sì, restituibile a fine contratto. Luce: 16 €/kW di potenza impegnata. Gas: scalata da 30 € (fino 500 Smc/anno) a 300 € (fino 5.000 Smc/anno)." } },
        { "@type": "Question", "name": "Cos'è il Manifesto di Octopus Energy?", "acceptedAnswer": { "@type": "Answer", "text": "Il documento pubblico in cui Octopus dichiara i propri principi di trasparenza radicale: bolletta semplice, prezzo chiaro, nessun costo nascosto. Disponibile su octopusenergy.it/manifesto." } }
      ]
    },
    {
      "@type": "BreadcrumbList",
      "@id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/#breadcrumb",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.papernest.it/" },
        { "@type": "ListItem", "position": 2, "name": "Luce e Gas", "item": "https://www.papernest.it/luce-gas/" },
        { "@type": "ListItem", "position": 3, "name": "Fornitori energia elettrica", "item": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/" },
        { "@type": "ListItem", "position": 4, "name": "Octopus Energy", "item": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/" },
        { "@type": "ListItem", "position": 5, "name": "Octopus Fissa 12M", "item": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/octopus-fissa-12m/" }
      ]
    },
    {
      "@type": "Organization",
      "@id": "https://octopusenergy.it/#organization",
      "name": "Octopus Energy Italia",
      "legalName": "Octopus Energy Italia S.r.l.",
      "url": "https://octopusenergy.it",
      "vatID": "01771990445",
      "telephone": "+39 02 3858 2776",
      "email": "ciao@octopusenergy.it",
      "address": { "@type": "PostalAddress", "streetAddress": "Via dei Gorghi 9", "addressLocality": "Ascoli Piceno", "addressRegion": "AP", "postalCode": "63100", "addressCountry": "IT" },
      "parentOrganization": { "@type": "Organization", "name": "Octopus Energy Group", "url": "https://octopus.energy" },
      "sameAs": ["https://octopusenergy.it", "https://octopusenergy.it/manifesto"]
    },
    {
      "@type": "Organization",
      "@id": "https://www.papernest.it/#organization",
      "name": "papernest Italia",
      "url": "https://www.papernest.it",
      "description": "papernest confronta e gestisce le utenze domestiche in Italia: luce, gas, internet."
    }
  ]
}
```

---

## 10. Accessibilità (WCAG 2.1 AA)

- **Contrasto colore**: tutti i testi del body devono avere contrasto ≥ 4.5:1 con il
  background. Verificato per `--pn-navy` su `--pn-offwhite` (≥ 12:1). Per il magenta
  `--octo-magenta` su offwhite usare solo per chip di grandi dimensioni o per shadow brutale,
  non per testi piccoli (contrasto ~3.8:1).
- **Focus visibile**: tutti i link e i bottoni devono avere `:focus-visible` con outline
  navy 3px + offset 2px.
- **ARIA labels**: tutte le icone informative devono avere `aria-label`. Le FAQ usano
  `<details>` semantico (accessibile by default).
- **Semantica HTML5**: usare `<header>`, `<main>`, `<section>`, `<article>`, `<nav>`, `<footer>`.
- **Lang attribute**: `<html lang="it">`.
- **Skip link** opzionale: "Salta al contenuto principale" per screen reader.
- **Image alt**: ogni immagine decorativa deve avere `alt=""`; ogni immagine informativa
  (es. logo Octopus) deve avere alt descrittivo ("Logo Octopus Energy").
- **Link descrittivi**: mai "clicca qui". Sempre testo descrittivo nell'anchor.
- **Tabelle prezzi**: usare `<th scope="col">` e `<caption>` accessibile.

---

## 11. Responsive Breakpoints

| Breakpoint | Range | Note |
|------------|-------|------|
| **Mobile** | ≤ 640px | Stack verticale, container `100% - 22px`, padding card 20px |
| **Tablet** | 641–1024px | Container `100% - 90px`, hero-grid 2 colonne strette |
| **Desktop** | ≥ 1025px | Container `min(980px, calc(100% - 30vw))`, hero-grid 2 colonne |

**Mobile-first obbligatorio.** Le 3 colonne di prezzi (luce / gas / cauzione) devono
collassare in stack su mobile. La glass card principale mantiene shadow brutale ma con
offset ridotto su mobile (`8px 8px` invece di `14px 14px`).

**Test obbligatori prima del deploy:**
- Mobile 360px (Galaxy S piccolo)
- Mobile 414px (iPhone Plus)
- Tablet 768px (iPad portrait)
- Desktop 1280px e 1920px

---

## 12. Deliverable Checklist (per l'agente frontend)

Prima di consegnare l'output HTML, verificare punto per punto:

- [ ] File singolo `octopus-fissa-12m_v1.html` salvato in `octopus 12 m/landing-page/`
- [ ] HTML5 semantico, lang="it", DOCTYPE corretto
- [ ] Title tag = Variante A (sezione 1)
- [ ] Meta description = Variante A (sezione 1)
- [ ] hreflang it-IT presente
- [ ] Robots index, follow
- [ ] Canonical URL = sezione 1
- [ ] Google Fonts stack importato (Outfit / Chakra Petch / Plus Jakarta Sans)
- [ ] CSS custom properties dalla sezione 2a (incluso accent magenta Octopus)
- [ ] Glass card principale con shadow brutale magenta
- [ ] Background blob 3x animati
- [ ] H1 unico = "Octopus Fissa 12M: luce e gas a prezzo fisso per 12 mesi, 100% rinnovabili"
- [ ] Architettura H2/H3 = sezione 5 (no deviazioni)
- [ ] Tabella prezzi luce: 0,132 €/kWh + 72 €/anno (6 €/mese)
- [ ] Tabella prezzi gas: 0,540 €/Smc + 84 €/anno (7 €/mese)
- [ ] **NESSUN selettore bioraria/monoraria** (l'offerta è solo monoraria)
- [ ] **NESSUNA sezione di confronto competitor**
- [ ] Sezione cauzione (luce + gas progressiva) presente
- [ ] Sezione 100% rinnovabile + GSE presente
- [ ] Link al Manifesto Octopus (https://octopusenergy.it/manifesto) presente, almeno 2x
- [ ] Customer service Octopus visibile (02 3858 2776 + ciao@octopusenergy.it)
- [ ] 10 FAQ in `<details>` accordion + FAQPage schema
- [ ] 5 internal link papernest dalla sezione 7
- [ ] 4 CTA dalla sezione 8 (mai "clicca qui")
- [ ] Disclaimer prezzi visibile con data 13/04/2026 + link ilportaleofferte.it
- [ ] JSON-LD verbatim dalla sezione 9 nel `<head>`
- [ ] JSON-LD validato su validator.schema.org (zero errori)
- [ ] Word count corpo testo ≥ 1.500 parole
- [ ] WCAG AA contrast verificato (sezione 10)
- [ ] Responsive testato su 360 / 768 / 1280 px (sezione 11)
- [ ] Reflection gate ≥ 90/100: `python3 tools/multi_offer_reflection.py --offer "octopus 12 m"`

---

*Generato da: seo-scheda-offerta multi-offer pipeline → frontend-scheda-offerta handoff*
*Data: 2026-04-13 | Offer: Octopus Fissa 12M | Fonte prezzi: ARERA XML 13/04/2026*
*Validità prezzi: 10/04/2026 → 30/04/2026 — aggiornare priceValidUntil ad ogni nuovo XML ARERA*
