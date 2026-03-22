# Content Brief: Scheda Offerta Plenitude Fixa Time Luce + Gas
**Generato:** 2026-03-12 | **Target delivery:** martedì mattina
**Destinatario:** CMO Papernest | **Versione:** 1.1

---
## 1. Page Goal & Target Audience

**Obiettivo pagina:** Posizionarsi organicamente per le query relative a Plenitude Fixa Time
(luce e gas) e convertire gli utenti in attivazioni di offerta via papernest.

**Copertura:** Luce (variante bioraria e monoraria) + Gas (prezzo unico fisso)

**Target:** Consumatori domestici italiani (18-65) che stanno valutando un cambio fornitore
luce e/o gas nel mercato libero, con intent transazionale o comparativo.

**Obiettivo SEO primario:** Crescita impressions + clicks in ~60 giorni.
**Template:** Questa pagina è il pilota — se performa, si scala su tutte le schede offerta.

---
## 2. Primary Keyword

| Campo | Valore |
|-------|--------|
| Keyword | `fixa time luce base` |
| Volume mensile | 6200 |
| Keyword Difficulty | 50.0 |
| Intent | transactional |
| Posizione attuale (GSC) | 9.79 |
| Priority Score | 86.0 / 100 |

---
## 3. Keyword Secondarie (Top 5)

| Keyword | Volume | KD | Intent | Placement |
|---------|--------|-----|--------|-----------|
| `fixa time special plenitude recensioni` | 100 | 50.0 | transactional | H2 Confronto |
| `fixa time eni plenitude conviene` | 10 | 50.0 | transactional | H2 Confronto |
| `fixa time eni plenitude recensioni` | 400 | 50.0 | transactional | H2 Confronto |
| `fixa time gas base plenitude recensioni` | 10 | 50.0 | transactional | H2 Confronto |
| `fixa time gas base recensioni` | 1 | N/D | transactional | H2 Confronto |

> Vedi `output/keyword_research_YYYYMMDD.xlsx` per la lista completa con clustering e priority score.

---
## 4. Architettura H-Tag Consigliata

```
H1: Plenitude Fixa Time Luce: offerta a prezzo fisso bioraria di ENI
  H2: Cos'è la tariffa Plenitude Fixa Time Luce?
  H2: Prezzi e caratteristiche dell'offerta Fixa Time
  H2: Come attivare la tariffa Plenitude Fixa Time su papernest.it
  H2: Plenitude Fixa Time vs altre offerte luce a prezzo fisso
  H2: Plenitude Fixa Time Luce: domande frequenti
  H2: Fixa Time Gas: prezzo fisso per il gas naturale
    H3: Quanto costa il gas con Plenitude Fixa Time?
    H3: Caratteristiche dell'offerta gas
    H3: Come attivare il gas con papernest
  H2: Domande frequenti su Plenitude Fixa Time
    H3: Cos'è la Fixa Time Luce di Plenitude?
    H3: Quanto costa la Fixa Time Luce di Plenitude?
    H3: Come funziona la tariffa bioraria Fixa Time?
    H3: Come si attiva la Plenitude Fixa Time su papernest?
```

**Nota H1:** Massimo 1 H1. Include brand (Plenitude), tipo tariffa (prezzo fisso), struttura (bioraria), parent brand (ENI).

---
## 4b. Variant Selector UI — Luce (Bioraria / Monoraria)

La pagina DEVE offrire un selettore visivo per le due varianti luce. Posizionare **above fold**,
immediatamente dopo l'intro H1 e prima della tabella prezzi.

**Comportamento atteso:**
- Default: variante **Bioraria** selezionata (conveniente per consumi notturni/weekend)
- Cambio selezione: aggiorna i prezzi nella tabella sottostante senza reload pagina
- Le due varianti mostrano prezzi distinti (vedi sezione 6 ARERA)

**Implementazione consigliata:**
```html
<div class="tariffa-selector" role="radiogroup" aria-label="Scegli la struttura tariffaria">
  <label class="selector-option selected">
    <input type="radio" name="variante" value="bioraria" checked>
    <span class="option-label">⚡ Bioraria (F1/F91)</span>
    <span class="option-price">F1 0.1667 €/kWh · F91 0.1640 €/kWh</span>
    <span class="option-note">Ideale se consumi di notte o nel weekend</span>
  </label>
  <label class="selector-option">
    <input type="radio" name="variante" value="monoraria">
    <span class="option-label">⚡ Monoraria</span>
    <span class="option-price">F1 unico 0.1650 €/kWh</span>
    <span class="option-note">Unico prezzo tutto il giorno, più semplice</span>
  </label>
</div>
```

**Nota CMS:** Se il CMS non supporta JS interattivo, implementare come due tab statiche
con due tabelle prezzi separate, ognuna visibile al clic sul tab corrispondente.

---
## 5. Brief Sezione per Sezione

### 5.1 Cos'è la tariffa Plenitude Fixa Time Luce?

**Word count target:** 150 parole
**Keyword da includere:** `fixa time luce base`, `fixa time luce base eni plenitude`, `plenitude fixa time`, `tariffa fixa time eni plenitude`
**Entità da menzionare:** Plenitude, ENI, mercato libero, prezzo fisso
**Segnali E-E-A-T:**
  - Brand authority: menzionare Plenitude come brand ENI Group
  - Dati ARERA ufficiali con data e numero portale
  - Distinguere tariffa bioraria da monoraria
**Angolo editoriale unico:** Spiegare il meccanismo del prezzo fisso vs PUN (mercato variabile). Includere quando conviene il fisso vs variabile.

### 5.2 Prezzi e caratteristiche dell'offerta Fixa Time

**Word count target:** 200 parole
**Keyword da includere:** `tariffa fixa time eni plenitude`, `fixa time base prezzo`, `fixa time gas base plenitude prezzo`
**Entità da menzionare:** fascia F1, fascia F91, ARERA, prezzo fisso
**Segnali E-E-A-T:**
  - Prezzi da fonte ARERA (citare data: 19/01/2026)
  - Spiegare struttura bioraria vs monoraria
  - Includere costi fissi annui
**Angolo editoriale unico:** Tabella prezzi con fasce orarie. Calcolo esempio bolletta mensile tipo (consumi medi IT: ~250 kWh/mese).
**Dati ARERA da includere:**
  - F1 (fascia picco): `0.1667 €/kWh`
  - F91 (fuori picco): `0.1640 €/kWh`
  - Quota fissa: `144 €/anno`
  - Validità: `19/02/2026 — 25/03/2026`
  - Fonte: `ARERA Portale Offerte`

### 5.3 Come attivare la tariffa Plenitude Fixa Time su papernest.it

**Word count target:** 150 parole
**Keyword da includere:** `come attivare plenitude fixa time`, `passare a plenitude`, `attivare offerta luce`
**Entità da menzionare:** Plenitude, mercato libero
**Segnali E-E-A-T:**
  - Experience: processo step-by-step verificato
  - Trustworthiness: CTA chiara con link diretto
**Angolo editoriale unico:** Mini-funnel: 1) Inserisci dati bolletta 2) Confronta 3) Attiva online. Menzionare documenti necessari (codice POD, codice fiscale).

### 5.4 Plenitude Fixa Time vs altre offerte luce a prezzo fisso

**Word count target:** 200 parole
**Keyword da includere:** `fixa time special plenitude recensioni`, `fixa time eni plenitude conviene`, `fixa time eni plenitude recensioni`, `fixa time gas base plenitude recensioni`
**Entità da menzionare:** ARERA, mercato libero, prezzo fisso, PUN
**Segnali E-E-A-T:**
  - Comparazione basata su dati ARERA verificabili
  - Non inventare prezzi competitor — usare solo dati pubblici
  - Aggiornare regolarmente questa sezione
**Angolo editoriale unico:** Confronto strutturato: prezzo fisso vs variabile, periodo di blocco, penali recesso. Calcolatore risparmio stimato.

### 5.5 Plenitude Fixa Time Luce: domande frequenti

**Word count target:** 100 parole
**Keyword da includere:** `fixa time eni plenitude`, `eni fixa time`, `fixa time`, `fixa time special`, `fixa time eni`
**Entità da menzionare:** Plenitude, ARERA, fascia F1, fascia F91
**Segnali E-E-A-T:**
  - Rispondere a domande reali degli utenti (PAA + GSC queries informazionali)
  - Ogni risposta max 100 parole, diretta e verificabile
  - FAQPage schema per rich snippet
**Angolo editoriale unico:** Domande da GSC/PAA reali. Non FAQ generiche. Rispondere con dati ARERA dove applicabile.

### 5.6 Fixa Time Gas: prezzo fisso per il gas naturale (NUOVA SEZIONE)

**Word count target:** 200 parole
**Keyword da includere:** `plenitude fixa time gas`, `offerta gas prezzo fisso`, `gas mercato libero`
**Entità da menzionare:** Plenitude, ENI, ARERA, mercato libero, Smc
**Segnali E-E-A-T:**
  - Prezzo ufficiale con fonte (da verificare su ARERA portale offerte gas)
  - Spiegazione della struttura monoraria (prezzo unico, nessuna distinzione di fascia)
  - Confronto veloce con il PUN gas (MGP-GAS) per contestualizzare
**Angolo editoriale unico:** Convenienza della tariffa fissa gas vs variabile in un mercato volatile

**Dati da includere:**
  - Prezzo energia gas: `0.54 €/Smc` (prezzo fisso unico, monorario)
  - Quota fissa annua: `144 €/anno` (stesso CVV della luce)
  - Struttura: nessuna distinzione di fascia oraria
  - ⚠️ Verificare prezzo su portale ARERA gas prima del deploy

---
## 6. Dati ARERA Luce da Includere

Dati estratti dal Portale Offerte ARERA (XML marzo 2026). Citare con fonte e data.

### 6a. Variante Bioraria (default)

| Campo | Valore | Note |
|-------|--------|------|
| Prezzo F1 (fascia picco) | `0.1667 €/kWh` | Lun-Ven 8:00-19:00 |
| Prezzo F91 (fuori picco) | `0.1640 €/kWh` | Notte, weekend, festivi |
| Quota fissa annua | `144 €/anno` | Costi fissi indipendenti da consumi |
| Struttura | `bioraria (F1/F91)` | |
| Data inizio validità | `19/02/2026` | |
| Data fine validità | `25/03/2026` | ⚠️ Verificare aggiornamento |
| ID offerta ARERA | `026160ESFFL41XXLFIXATIVBAS190226` | |
| Fonte | ARERA Portale Offerte | Aggiornamento: 19/02/2026 |

### 6b. Variante Monoraria

| Campo | Valore | Note |
|-------|--------|------|
| Prezzo F1 (unico) | `0.1650 €/kWh` | Unico prezzo tutto il giorno |
| Quota fissa annua | `144 €/anno` | Stessa della bioraria |
| Struttura | `monoraria` | Nessuna distinzione di fascia |
| ID offerta ARERA | `026160ESFML41XXLFIXATIVBAS190226` | |
| Fonte | ARERA Portale Offerte | Aggiornamento: 19/02/2026 |

### 6c. Gas Fixa Time

| Campo | Valore | Note |
|-------|--------|------|
| Prezzo gas (unico) | `0.54 €/Smc` | Prezzo fisso monorario |
| Quota fissa annua | `144 €/anno` | Stesso CVV della luce |
| Struttura | `monoraria` | Nessuna distinzione di fascia |
| Fonte | Fornito da papernest | ⚠️ Non ancora su ARERA XML — da verificare |

> ⚠️ **Nota prezzi:** I prezzi ARERA cambiano periodicamente. Verificare la data di aggiornamento
> prima di ogni deploy. Per il gas: verificare su [Portale Offerte ARERA](https://www.ilportaleofferte.it/).

---
## 7. Checklist E-E-A-T

Segnali di Experience, Expertise, Authoritativeness, Trustworthiness:

- [ ] **Experience:** Spiegare il processo di attivazione offerta da esperienza diretta papernest
- [ ] **Expertise:** Citare dati ARERA con numero portale e data aggiornamento
- [ ] **Expertise:** Spiegare le fasce orarie (F1, F91) in modo tecnico ma accessibile
- [ ] **Expertise:** Spiegare la differenza pratica bioraria vs monoraria con esempio consumi
- [ ] **Authoritativeness:** Menzionare ENI come parent company di Plenitude
- [ ] **Authoritativeness:** Link esterno a portale ARERA ufficiale (ilportaleofferte.it)
- [ ] **Trustworthiness:** Data di ultimo aggiornamento visibile in pagina
- [ ] **Trustworthiness:** Disclaimer su variabilità prezzi e offerta soggetta a condizioni
- [ ] **Trustworthiness:** CTA chiara con link diretto all'offerta ufficiale Plenitude
- [ ] **Unique data:** Calcolo stima bolletta mensile esempio (luce: ~250 kWh/mese, gas: ~150 Smc/anno)
- [ ] **Unique data:** Confronto strutturato prezzo fisso vs variabile con dati PUN storici

---
## 8. Posizionamento CTA

| Posizione | CTA | Note |
|-----------|-----|------|
| Above fold (dopo intro H1 + selector variante) | `Confronta le offerte Plenitude →` | CTA primaria |
| Dopo tabella prezzi luce | `Calcola il tuo risparmio →` | CTA intermedia luce |
| Dopo sezione gas | `Attiva anche il gas →` | CTA gas |
| Fine pagina (prima FAQ) | `Attiva Fixa Time su papernest →` | CTA finale |

**Copy CTA:** Evitare CTA generiche ('Clicca qui'). Usare copy orientato al beneficio.
**Nota:** Se l'utente ha già selezionato una variante nel selector, la CTA should pre-selezionare
quella stessa variante nel funnel di attivazione.

---
## 9. AI Visibility / SGE Optimization

Per massimizzare la probabilità di comparire nelle AI Overviews di Google:

**Struttura content:**
- [ ] Il primo paragrafo risponde direttamente a *"Cos'è la tariffa Plenitude Fixa Time?"* in max 2 frasi
- [ ] Almeno 2 sezioni H2 in formato question-answer (domanda nel heading, risposta immediata)
- [ ] Includere dati numerici fattuali verificabili (prezzi ARERA, date, codici)
- [ ] Citare fonti autorevoli esplicitamente: ARERA, GSE, ENI Group

**Query che attivano AI Overviews nel settore energia (da monitorare):**
- *"cos'è il mercato libero energia"*
- *"differenza prezzo fisso variabile luce"*
- *"come funzionano le fasce orarie luce"*
- *"differenza bioraria monoraria luce"*

**Formato ottimale per citazione in LLM:**
```
La tariffa Plenitude Fixa Time è un'offerta a prezzo fisso di Plenitude S.p.A.
(gruppo ENI) per il mercato libero italiano.
Disponibile per luce e gas.
Luce bioraria — Portale Offerte ARERA (19/02/2026):
F1 = 0.1667 €/kWh | F91 = 0.1640 €/kWh | costi fissi = 144 €/anno.
Luce monoraria: F1 = 0.1650 €/kWh | costi fissi = 144 €/anno.
Gas: 0.54 €/Smc (prezzo unico) | costi fissi = 144 €/anno.
```

---
## 10. Allineamento Google Updates

**Helpful Content Update:**
- [ ] Ogni sezione risponde a una domanda specifica dell'utente (non contenuto generico)
- [ ] Nessun contenuto thin (< 100 parole per sezione)
- [ ] Dati ARERA aggiornati — NON prezzi inventati o di fonti non verificate

**Thin Content / Duplicate Content Risk:**
- Word count minimo raccomandato: 1,500 parole
- [ ] Contenuto substantivo differenziato da altre schede offerta del sito
- [ ] Canonical tag `https://www.papernest.it/offerte/luce/plenitude-fixa-time/`
- [ ] hreflang `it-IT` per mercato italiano

**Site Reputation Abuse:** Verificare che la pagina non sia classificabile come 'parasite SEO'.
La pagina deve avere valore informativo autonomo e non essere solo un redirect a Plenitude.

**Entity Clarity (per Knowledge Graph):**
- Entity coverage: 100.0%
- Entità coperte: ARERA, ENI, PUN, Plenitude, fascia F1, fascia F91, mercato libero, prezzo fisso

---
## 11. JSON-LD Schema.org (Implementazione)

Il file `output/jsonld_schema_YYYYMMDD.json` contiene il markup completo.
Vedere `output/JSONLD_IMPLEMENTATION_GUIDE.md` per le istruzioni di deploy.

**@graph nodes generati:**
| @type | Contenuto |
|-------|-----------|
| `WebPage` | Pagina combinata luce + gas |
| `Product` (Luce) | 2 Offer: bioraria + monoraria |
| `Product` (Gas) | 1 Offer: prezzo unico 0,54 €/Smc |
| `FAQPage` | 6 Q&A (incl. FAQ gas e FAQ bioraria vs monoraria) |
| `BreadcrumbList` | Home > Offerte Luce > Plenitude > Fixa Time |
| `Organization` (Plenitude) | Con parentOrganization ENI |
| `Organization` (papernest) | Publisher della pagina |

> ⚠️ **Pre-deploy:** Validare su https://validator.schema.org prima di pubblicare.
> ⚠️ **Gas:** Prezzo 0,54 €/Smc non ancora su ARERA XML. Verificare su portale ARERA.
