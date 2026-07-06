---
source_agent: seo-scheda-offerta
version: 1.1
date: 2026-03-12
gate_score: 100/100
arera_source: PO_Offerte_E_MLIBERO_20260303.xml
total_keywords: 181
output_dir: /Users/alenoto29/Desktop/scheda offerta/output/
scope: luce (bioraria + monoraria) + gas
---

# Handoff: SEO Analysis — Plenitude Fixa Time Luce + Gas (papernest.it)

> **Per il prossimo agente Claude Code**: questo file contiene tutto il contesto dell'analisi SEO
> completata. Leggilo per intero prima di iniziare qualsiasi attività.
> I deliverable finali si trovano in `output/`. I file `.tmp/` sono intermedi rigenerabili.
> **Novità v1.1**: aggiunto gas (0,54 €/Smc), variant selector UI (bio/mono), JSON-LD multi-offer.

---

## 1. Contesto Progetto

**Obiettivo**: Creare la landing page (scheda offerta) per "Plenitude Fixa Time" su papernest.it.
La pagina copre **luce** (varianti bioraria F1/F91 e monoraria) e **gas** (prezzo unico fisso).

- **Pagina pilota**: se performa in ~2 mesi diventa template per tutte le schede offerta del sito
- **Destinatario deliverable**: CMO papernest.it
- **Deadline originale**: martedì mattina (a partire da 2026-03-12)
- **URL target**: `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-luce/` (ipotetica)
- **Hub page esistente**: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/`

**Stato attuale papernest.it**:
- GSC mostra 52 query correlate a Plenitude/Fixa Time
- papernest.it NON ha ancora una pagina dedicata Fixa Time
- Le keyword "recensioni" vengono servite dalla pagina hub (`/offerte/`) in posizione ~3.35 (buon segnale!)
- Keyword "fixa time luce base" (7.000 vol/mese) non ha ranking su papernest → gap principale

---

## 2. Deliverable Prodotti

Tutti i file si trovano in `/Users/alenoto29/Desktop/scheda offerta/output/`:

| File | Contenuto |
|------|-----------|
| `keyword_research_20260312.xlsx` | 4 sheet: Clusters, Volumes, Intent, Priority — 181 keyword |
| `content_brief_20260312.md` | **11 sezioni** (incl. sezione gas e variant selector UI 4b) |
| `copy_suggestions_20260312.md` | 3 title, 3 meta desc, H1+H2 luce draft, **H2 gas draft**, 5+ FAQ (incl. FAQ gas + bio/mono) |
| `jsonld_schema_20260312.json` | **7 nodi JSON-LD**: WebPage, Product Luce (2 Offer), Product Gas, FAQPage (6 Q&A), BreadcrumbList, Organization×2 |
| `operational_report_20260312.xlsx` | Tech SEO checklist + forecast 30/60/90 giorni |
| `JSONLD_IMPLEMENTATION_GUIDE.md` | **Guida completa** per dove e come inserire il JSON-LD nel CMS/HTML |
| `AGENT_HANDOFF.md` | Questo file |

**Skill riutilizzabile**: `skills/seo-scheda-offerta/SKILL.md`

---

## 3. Keyword Strategy

### Primary Keyword
**`fixa time luce base`** — Volume: 6.200/mese | KD: basso | Intent: transactional

### Top 15 Keyword per Priority Score

| Score | Keyword | Volume | KD | Cluster | Note |
|-------|---------|--------|----|---------|------|
| 92.5 | fixa time eni plenitude | 1.600 | 1 | long_tail | **Striking distance pos 3.35** |
| 87.1 | eni fixa time | 1.700 | 50 | long_tail | Content gap vs competitor |
| 86.0 | **fixa time luce base** | 6.200 | 50 | primary | **PRIMARY KW — max opportunity** |
| 68.0 | fixa time | 1.700 | 50 | long_tail | Broad, alta competition |
| 65.0 | fixa time luce base eni plenitude | 200 | 2 | primary | Long-tail a bassa KD |
| 63.3 | plenitude fixa time | 1.000 | 50 | primary | Brand+prodotto |
| 62.1 | eni plenitude fixa time | 800 | 1 | primary | KD bassissima! |
| 56.5 | fixa time special | 1.100 | 50 | long_tail | Offerta diversa (cross-link) |
| 54.9 | fixa time eni | 1.200 | 50 | long_tail | |
| 53.3 | fixa time gas base plenitude | 90 | 50 | long_tail | **Gas — ora coperto!** |
| 53.0 | fixa time luce base prezzo | 150 | 50 | primary | Transactional — alta priorità |
| 52.0 | fixa time special plenitude recensioni | 100 | 50 | comparison | Recensioni — sezione DA INCLUDERE |
| 51.4 | fixa time luce base costo | 70 | 50 | primary | Transactional |
| 51.2 | fixa time luce base eni plenitude prezzo | 60 | 50 | primary | Long-tail |

### Distribuzione per Cluster

| Cluster | N. Keyword | Note |
|---------|-----------|------|
| primary | 100 | Core topic del prodotto |
| long_tail | 59 | Varianti brand+prodotto |
| comparison | 11 | Recensioni, conviene, confronto |
| cost_calculation | 9 | Prezzo, costo, kwh |
| tariff_type | 1 | Tariffa bioraria/monoraria |
| brand | 1 | eniplenitude |

### Content Gap Principale
`fixa time luce base` (7.000 vol): papernest NON ha una pagina dedicata, ma competitor sì:
- **selectra.net** → posizione #1 (172 visit organiche/mese da questa KW)
- **segugio.it** → posizione #9 (270 visit)
- **luce-gas.it** → posizione #1 (702 visit)

---

## 4. Priorità SEO Immediate (Quick Wins)

Ordinate per impatto atteso × effort:

1. **Creare pagina dedicata Fixa Time** — sola azione che sblocca tutto il potenziale.
   Target URL: `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-luce/`
   Keyword da targetare al lancio: `fixa time luce base` + `plenitude fixa time` + `fixa time eni plenitude`

2. **Implementare JSON-LD** — `output/jsonld_schema_20260312.json` è pronto.
   **7 nodi**: WebPage, Product Luce (con **2 Offer**: bioraria F1=0.1667 + monoraria F1=0.1650),
   Product Gas (0.54 €/Smc), Organization, FAQPage (6 FAQ), BreadcrumbList.
   → Leggere `output/JSONLD_IMPLEMENTATION_GUIDE.md` per istruzioni precise di deploy.
   → Validare su https://validator.schema.org prima del deploy.

3. **Aggiungere variant selector UI** — la pagina deve permettere la scelta bioraria/monoraria per luce.
   Vedi sezione 4b del content_brief per il codice HTML del selector component.
   La tabella prezzi sotto il selector si aggiorna in base alla selezione.

4. **Sezione gas Fixa Time** — includere H2 dedicato con prezzo 0,54 €/Smc.
   Draft già pronto in `copy_suggestions_20260312.md` sezione 5.
   ⚠️ Verificare prezzo gas su ARERA prima del deploy.

5. **Internal linking da hub page** — aggiungere link da
   `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/` → nuova pagina Fixa Time
   con anchor text "Plenitude Fixa Time Luce" (vedi sezione 8 del content brief).

---

## 5. Dati Ufficiali Offerta

### 5a. Luce — Fonte: ARERA XML `PO_Offerte_E_MLIBERO_20260303.xml`

> **IMPORTANTE**: usare questi prezzi SOLO nelle sezioni "prezzi ufficiali da ARERA".
> Non usarli come confronto diretto con competitor — potrebbero essere cambiati.

| Offerta | Struttura | F1 (€/kWh) | F91 (€/kWh) | Costi Fissi |
|---------|-----------|------------|-------------|-------------|
| **Fixa Time Luce** (base) | Bioraria | **0.1667** | **0.1640** | **144 €/anno** |
| Fixa Time (base) | Monoraria | **0.1650** | — | **144 €/anno** |
| Fixa Time Luce Smart | Bioraria | 0.1245 | 0.1225 | Non disponibile |
| Fixa Time Smart | Monoraria | 0.1232 | — | Non disponibile |

- **Fonte**: `PO_Offerte_E_MLIBERO_20260303.xml` (ARERA Portale Offerte)
- **PIVA Plenitude**: 12300020158
- **Validità offerta base**: 19/02/2026 — 25/03/2026
- **COD_OFFERTA bioraria**: `026160ESFFL41XXLFIXATIVBAS190226`

> ⚠️ I prezzi precedenti (CSV feb 2026) erano F1=0.1344, F91=0.1306 — ora obsoleti.

### 5b. Gas — Fornito da papernest (non ancora in ARERA XML)

| Campo | Valore | Note |
|-------|--------|------|
| Prezzo gas | **0,54 €/Smc** | Prezzo fisso unico (monorario) |
| Quota fissa annua | **144 €/anno** | Stesso CVV della luce |
| Struttura | Monoraria | Nessuna distinzione di fascia |

> ⚠️ **Pre-deploy gas**: verificare prezzo su https://www.ilportaleofferte.it/ → Gas → Plenitude

---

## 6. Architettura H-tag Raccomandata (Aggiornata v1.1)

Implementare questa struttura nella pagina CMS:

```
H1: Plenitude Fixa Time: offerta luce e gas a prezzo fisso di ENI
│
├── H2: Cos'è la tariffa Plenitude Fixa Time?
│   ├── H3: Come funziona il prezzo fisso nell'energia
│   └── H3: Bioraria vs monoraria: qual è la differenza?
│
├── H2: Prezzi Fixa Time Luce: scegli tra bioraria e monoraria
│   │   [VARIANT SELECTOR COMPONENT qui]
│   ├── H3: Prezzi fascia F1 (picco) e F91 (fuori picco)
│   ├── H3: Costi fissi e componenti della bolletta
│   └── H3: Esempio calcolo bolletta mensile
│
├── H2: Fixa Time Gas: prezzo fisso per il gas naturale
│   ├── H3: Quanto costa il gas con Plenitude Fixa Time?
│   ├── H3: Caratteristiche dell'offerta gas
│   └── H3: Come attivare il gas con papernest
│
├── H2: Come attivare la tariffa Plenitude Fixa Time su papernest.it
│   ├── H3: Documenti necessari per l'attivazione
│   └── H3: Tempi di attivazione e diritto di recesso
│
├── H2: Plenitude Fixa Time vs altre offerte a prezzo fisso
│   ├── H3: Prezzo fisso vs tariffa variabile PUN
│   └── H3: Confronto con offerte simili 2026
│
└── H2: Domande frequenti su Plenitude Fixa Time
    H3: Cos'è la tariffa Plenitude Fixa Time? [FAQ]
    H3: Come funziona la struttura bioraria? [FAQ]
    H3: Quanto costa nel 2026? [FAQ]
    H3: Qual è la differenza tra bioraria e monoraria? [FAQ]
    H3: È disponibile anche per il gas? [FAQ]
    H3: Come si attiva su papernest? [FAQ]
```

**Word count target**: ≥ 1.500 parole (competitor luce-gas.it ha contenuto esteso)

---

## 7. JSON-LD Status (v1.1 — Multi-Product)

File pronto: `output/jsonld_schema_20260312.json` | 7 nodi @graph

| @type | Contenuto | Status |
|-------|-----------|--------|
| `WebPage` | Pagina combinata luce + gas | ✅ |
| `Product` (Luce) | **2 Offer**: bioraria (F1=0.1667, F91=0.1640) + monoraria (F1=0.1650) | ✅ |
| `Product` (Gas) | 1 Offer: 0,54 €/Smc, 144 €/anno | ✅ ⚠️ da verificare ARERA |
| `FAQPage` | **6 Q&A** (incl. FAQ gas + FAQ bio vs mono) | ✅ |
| `BreadcrumbList` | Home > Offerte Luce > Plenitude > Fixa Time | ✅ |
| `Organization` (Plenitude) | Con parentOrganization ENI S.p.A. | ✅ |
| `Organization` (papernest) | Publisher della pagina | ✅ |

**Istruzioni deploy**: leggere `output/JSONLD_IMPLEMENTATION_GUIDE.md` — spiega:
- Dove inserire il codice nell'HTML (nel `<head>` prima di `</head>`)
- Implementazione per WordPress, Next.js, HTML puro
- Come verificare nel sorgente pagina con Ctrl+U → Ctrl+F `application/ld+json`
- Come testare con Google Rich Results Test
- Procedura di aggiornamento periodico prezzi

> ⚠️ **AZIONE RICHIESTA**: validare su https://validator.schema.org prima di implementare.
> ⚠️ **AGGIORNARE `priceValidUntil`** (attuale: 25/03/2026) ad ogni nuovo XML ARERA.
> ⚠️ **Gas**: prezzo 0,54 €/Smc non ancora su ARERA XML — verificare prima del deploy.

---

## 8. Forecast 30/60/90 Giorni

Modello basato su: GSC baseline (52 query, pos media 9.79, 2.498 imp/mese, 50 click/mese)
+ CTR curve settoriale (senza API esterne).

| Scenario | Posizione Media | Impressioni | Click Stimati | CTR Stimato |
|----------|----------------|-------------|---------------|-------------|
| **Baseline attuale** | 9.8 | 2.498 | 50 | 2.0% |
| **Day 30** | 6.8 | 2.998 | 93 | 3.1% |
| **Day 60** | 4.8 | 3.997 | 212 | 5.3% |
| **Day 90** | 2.8 | 4.996 | **525** | 10.5% |

> Note: stime conservative. Il salto da pos 9 a pos 3 dipende da:
> (a) pagina dedicata creata con contenuto ≥ 1.500 parole,
> (b) JSON-LD implementato correttamente,
> (c) internal linking dalla hub page attivato,
> (d) variant selector funzionante (contribuisce a engagement e dwell time).
> Nessuna garanzia di ranking — sono proiezioni da curve CTR medie di settore.

---

## 9. Limitazioni e Assunzioni

| Limitazione | Impatto | Workaround |
|-------------|---------|-----------|
| **Competitor segugio.it bloccato (403)** | Nessun dato headings/copy competitor | Analisi fatta su struttura URL e content gap da Ahrefs |
| **Pagina Fixa Time non esiste ancora su papernest** | GSC baseline da hub page come proxy | Dati GSC sottostimano il potenziale della pagina dedicata |
| **Prezzi luce validi fino al 25/03/2026** | JSON-LD scadrà presto | Aggiornare `priceValidUntil` ad ogni nuovo XML ARERA |
| **Prezzo gas non su ARERA XML** | Impossibile verifica automatica | Verificare manualmente su portale ARERA prima del deploy gas |
| **KD Ahrefs = 50 per molte keyword** | Difficoltà non calcolata (dato mancante in export) | Priority score usa posizione GSC come segnale principale |
| **Dati GSC limitati a hub page** | Baseline non specifica per Fixa Time | Dopo lancio pagina, raccogliere GSC per URL dedicato |

---

## 10. Tool Map (per Replicabilità)

Tutti gli script sono in `/Users/alenoto29/Desktop/scheda offerta/tools/`:

| Tool | Input | Output | Note |
|------|-------|--------|------|
| `00b_prepare_inputs.py` | Downloads/*.csv (UTF-16) | `input/*.csv` | Normalizzatore — eseguire se cambiano i file raw |
| `01_arera_extractor.py` | XML/CSV ARERA da Downloads | `.tmp/arera_fixa_time.json` | Aggiornare path XML ad ogni nuova release |
| `02_competitor_scraper.py` | URL segugio.it | `.tmp/competitor_*.json` | 403 → manuale. Stub disponibile |
| `03_keyword_merger.py` | `input/*.csv` | `.tmp/keyword_master.json` | 181 kw, 6 cluster |
| `04_content_analyzer.py` | `.tmp/*.json` | `.tmp/content_structure.json` | 5 sezioni + 5 FAQ |
| `05_jsonld_generator.py` | `.tmp/*.json` | `output/jsonld_schema_*.json` | **v1.1**: 2 Product (luce multi-offer + gas) |
| `06_xlsx_builder.py` | `.tmp/keyword_master.json` | `output/keyword_research_*.xlsx` | 4 sheet, colori priorità |
| `07_content_brief_generator.py` | `.tmp/*.json` | `output/content_brief_*.md` + `copy_suggestions_*.md` | **v1.1**: 11 sezioni + gas + variant selector |
| `08_operational_report.py` | `.tmp/*.json` + `output/` | `output/operational_report_*.xlsx` | Tech SEO + Forecast |
| `09_reflection_gate.py` | `output/` + `.tmp/` | `.tmp/reflection_scores.json` | Soglia: 90/100. Attuale: **100/100** |

**Re-run completo (se cambiano i dati)**:
```bash
cd "/Users/alenoto29/Desktop/scheda offerta"
python3 tools/01_arera_extractor.py      # Aggiorna prezzi luce da ARERA XML
python3 tools/00b_prepare_inputs.py      # Normalizza CSV Ahrefs/GSC da Downloads
python3 tools/03_keyword_merger.py
python3 tools/04_content_analyzer.py
python3 tools/05_jsonld_generator.py     # Rigenera JSON-LD con nuovi prezzi
python3 tools/06_xlsx_builder.py
python3 tools/07_content_brief_generator.py
python3 tools/08_operational_report.py
python3 tools/09_reflection_gate.py
# Se GATE PASSED: aggiorna AGENT_HANDOFF.md e implementa in CMS
```

**Re-run parziale (solo JSON-LD e brief — se cambia solo il prezzo gas)**:
```bash
cd "/Users/alenoto29/Desktop/scheda offerta"
# Modificare GAS_PRICE_SMC in tools/05_jsonld_generator.py e tools/07_content_brief_generator.py
python3 tools/05_jsonld_generator.py
python3 tools/07_content_brief_generator.py
python3 tools/09_reflection_gate.py
```

---

## 11. Istruzioni per il Prossimo Agente

### Se sei un agente di **content writing**:

1. **Leggi prima** `output/content_brief_20260312.md` (tutte e 11 le sezioni)
2. **Draft copy da** `output/copy_suggestions_20260312.md` (title × meta × H1 × FAQ già pronti)
3. **Segui la struttura H-tag** della sezione 6 di questo file — non deviare
4. **Includi variant selector** dopo l'intro: 2 opzioni (Bioraria / Monoraria) con tabella prezzi dinamica
5. **Includi sezione gas** (H2): prezzo 0,54 €/Smc, struttura monoraria, stessa quota fissa
6. **Includi tabella prezzi ARERA** (sezione 5 di questo file) nella sezione H2 "Prezzi"
7. **Includi 6 FAQ** con accordion — usa Q già formulate in `copy_suggestions`
8. **Target word count**: ≥ 1.500 parole. Competitor luce-gas.it ha contenuto lungo
9. **CTA principale**: "Attiva Fixa Time Luce" o "Confronta le offerte Plenitude"

### Se sei un agente di **implementazione CMS / WordPress**:

1. **Leggi prima** `output/JSONLD_IMPLEMENTATION_GUIDE.md` — istruzioni complete per ogni CMS
2. **JSON-LD**: inserire `output/jsonld_schema_20260312.json` nel `<head>` come `<script type="application/ld+json">`
   → Validare su https://validator.schema.org PRIMA del deploy
3. **Variant selector**: implementare component radio/tabs (vedi sezione 4b del content brief)
   → Bioraria come default, monoraria come alternativa
   → La tabella prezzi cambia al clic (F1/F91 bioraria vs F1 monoraria)
4. **Title tag**: usa Variante A da `copy_suggestions_20260312.md`
5. **Meta description**: usa Variante A da `copy_suggestions_20260312.md`
6. **URL slug**: `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-luce/`
7. **Canonical**: puntare a URL assoluto della pagina
8. **Internal link**: dalla hub page `/eni-plenitude/offerte/` → aggiungere link a Fixa Time
9. **Robots**: `index, follow` (nessuna restrizione)
10. **Verifica post-deploy**: Ctrl+U sul browser → cerca `application/ld+json` nel sorgente

### Se sei un agente di **SEO monitoring / reporting**:

1. Configura GSC per tracciare URL specifico dopo il lancio
2. KPI da monitorare (vedi forecast sezione 8):
   - Settimana 1-2: crawling avvenuto (conferma da GSC Coverage)
   - Mese 1: impressioni > 2.500 per keyword "fixa time luce base"
   - Mese 2: posizione media < 7 per primary cluster
   - Mese 3: click mensili > 300 (target conservativo) / > 525 (target ottimistico)
3. Alert se `priceValidUntil` nel JSON-LD supera la data corrente → ri-eseguire Tool 01 + 05
4. Verificare prezzo gas su ARERA prima della pubblicazione sezione gas
5. Monitorare anche keyword gas ("fixa time gas base plenitude") dopo il lancio sezione gas

---

*Generato automaticamente da `seo-scheda-offerta` workflow — Gate Score: 100/100*
*Data analisi: 2026-03-12 | ARERA luce: PO_Offerte_E_MLIBERO_20260303.xml | Gas: 0.54 €/Smc (papernest)*
*Versione: 1.1 — Aggiornamento: luce multi-variant (bio+mono) + gas section + JSON-LD multi-product*
