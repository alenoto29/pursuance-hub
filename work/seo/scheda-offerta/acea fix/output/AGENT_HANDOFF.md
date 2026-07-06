# Agent Handoff — Acea Energia Fix (SEO → Frontend)

**Data:** 2026-04-13
**Da:** SEO Agent (seo-scheda-offerta v1.1)
**A:** Frontend Agent (frontend-scheda-offerta)
**Stato pipeline:** SEO completata, deliverable pronti per consumo frontend.

---

## Identità Offerta

| Campo | Valore |
|-------|--------|
| **Offer name** | Acea Energia Fix |
| **Short name** | Acea Fix |
| **Slug** | `acea-energia-fix` |
| **Folder progetto** | `work/scheda-offerta/acea fix/` |
| **Brand provider** | Acea Energia S.p.A. (gruppo Acea) |
| **PIVA provider** | 07305361003 |
| **Customer service** | 800 38 38 38 |
| **Canonical URL** | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea-energia/offerte/acea-energia-fix/` |
| **Validità offerta** | 01/04/2026 → 30/04/2026 |
| **Durata blocco prezzo** | 12 mesi |

## Prezzi (verbatim — da `offer_config.json`)

- **Luce monorario F1**: `0,181 €/kWh` (override utente, ARERA 13/04/2026)
- **Quota fissa luce**: `96 €/anno`
- **Gas prezzo unico**: `0,660 €/Smc` (ARERA 13/04/2026)
- **Quota fissa gas**: `96 €/anno`

## Sostenibilità (USP)

- **Luce**: 100% rinnovabile, certificata da Garanzia d'Origine (Delibera ARERA ARG/elt/104/11)
- **Gas**: compensazione CO2 tramite crediti di carbonio certificati

## Vincoli

- **Bolletta Web obbligatoria** (fattura solo in PDF via email)
- Attivazione 100% online (web + comparatori)
- Cooling-off 14 giorni, recesso senza penali con preavviso 1 mese
- Pagamento: SDD, bollettino postale, carta di credito, Mybank
- Copertura: 19 regioni italiane (quasi tutta Italia)

---

## Deliverable prodotti (in `acea fix/output/`)

| File | Tipo | Note |
|------|------|------|
| `content_brief_acea-energia-fix_20260413.md` | Brief 11 sezioni | ~1.850 parole, monorario only, no competitor section |
| `copy_suggestions_acea-energia-fix_20260413.md` | Copy variants | 3 title + 3 meta + H1 + 8 FAQ complete |
| `jsonld_schema_acea-energia-fix_20260413.json` | JSON-LD @graph | 7 nodi: WebPage, 2 Product, FAQPage, BreadcrumbList, 2 Organization |
| `keyword_research_acea-energia-fix_20260413.xlsx` | Keyword pack | prodotto dal parent (4 sheet) |
| `operational_report_acea-energia-fix_20260413.xlsx` | Technical SEO + forecast | prodotto dal parent |
| `AGENT_HANDOFF.md` | Questo file | handoff sintetico per il prossimo agente |

E in `acea fix/` (root della cartella offerta):

| File | Tipo |
|------|------|
| `offer_config.json` | Source of truth (prodotto dal parent) |
| `FRONTEND_DESIGN_HANDOFF.md` | Handoff design completo (12 sezioni) — **leggere PRIMA di scrivere HTML** |

---

## JSON-LD Implementation Note

Il file `jsonld_schema_acea-energia-fix_20260413.json` contiene **un singolo @graph con 7 nodi**:

1. **WebPage** — pagina dual fuel luce + gas, con `@id` = canonical URL completo
2. **Product (Luce)** — 1 Offer monorario (NO bioraria), prezzo `0.181 €/kWh`, `priceValidUntil: "2026-04-30"`
3. **Product (Gas)** — 1 Offer prezzo unico, `0.660 €/Smc`, `priceValidUntil: "2026-04-30"`
4. **FAQPage** — 8 Question/Answer (le 8 FAQ del config, con risposte complete)
5. **BreadcrumbList** — 5 livelli: Home > Luce e Gas > Fornitori energia elettrica > Acea Energia > Acea Energia Fix
6. **Organization (Acea Energia)** — provider/brand/seller, con `vatID 07305361003`, telefono customer service, `parentOrganization Acea S.p.A.`
7. **Organization (papernest)** — publisher e `offeredBy` di entrambi i Product

**Implementazione WP:**
- Inserire il file come tag `<script type="application/ld+json">` nel `<head>` della pagina
- Validare prima del deploy su [validator.schema.org](https://validator.schema.org)
- L'agente frontend deve copiare questo JSON-LD **verbatim** nella Sezione 9 di `FRONTEND_DESIGN_HANDOFF.md` e nell'HTML finale

**Hard rules:**
- NESSUNA bioraria/F91 — la pagina papernest mostra solo monorario F1
- NESSUN competitor comparison — è una landing brand, non un comparatore
- `priceValidUntil` = `2026-04-30` (override utente, non `2026-05-04` di ARERA)

---

## QA checks già passati

- [x] Tutti i prezzi del brief, copy e JSON-LD coincidono con `offer_config.json`
  (0,181 €/kWh + 96 €/anno luce, 0,660 €/Smc + 96 €/anno gas)
- [x] `priceValidUntil` = `2026-04-30` ovunque (no leak della data ARERA reale 2026-05-04)
- [x] Solo monorario, nessuna menzione bioraria/F91 (override utente rispettato)
- [x] Nessuna sezione competitor comparison
- [x] Entity coverage 8/8: Acea Energia, ARERA, mercato libero, prezzo fisso, Garanzia d'Origine, compensazione CO2, bolletta web, 12 mesi
- [x] 5 internal link previsti con anchor esatti (vedi sezione 9 del brief)
- [x] 8 FAQ allineate tra brief, copy_suggestions e JSON-LD
- [x] JSON-LD ha 7 nodi (>= 5 minimo richiesto da reflection_gate)
- [x] Brief ≥ 1.500 parole (target ~1.850 effettive)
- [x] Bolletta Web obbligatoria menzionata come vincolo trasparente
- [x] Customer service Acea (800 38 38 38) presente nel JSON-LD Organization

---

## Cosa deve fare il Frontend Agent

1. **Invocare la skill `frontend-design`** PRIMA di scrivere HTML (gate obbligatorio dal CLAUDE.md di progetto)
2. Leggere `acea fix/FRONTEND_DESIGN_HANDOFF.md` integralmente (12 sezioni: brand, copy, prezzi, JSON-LD, accessibility, responsive, deliverable checklist)
3. Generare la landing page HTML5 in `acea fix/landing-page/acea-energia-fix_v1.html` usando il design system **Orbit Glass Brutal** (palette navy/purple/lime/teal/offwhite/lilac, font Outfit/Chakra Petch/Plus Jakarta Sans)
4. Copiare il blocco JSON-LD **verbatim** dalla Sezione 9 dell'handoff frontend (= contenuto di `jsonld_schema_acea-energia-fix_20260413.json`) nel `<head>` dell'HTML
5. Inserire i 5 internal link nel body con gli anchor esatti definiti nel brief sezione 9
6. Validare HTML su validator.w3.org e JSON-LD su validator.schema.org prima della consegna
7. Verificare contrast WCAG AA su tutte le combinazioni testo/sfondo
8. Test responsive su breakpoint mobile (≤480px), tablet (481-980px), desktop (>980px)

**Non deviare dai dati di `offer_config.json`. Niente prezzi inventati. Niente bioraria. Niente competitor.**
