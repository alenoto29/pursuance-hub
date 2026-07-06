# Lead Generation Engine
### Sistema automatizzato di lead generation per Papernest

## Il problema

Papernest ha bisogno di contatti qualificati per diverse iniziative: vendita B2B, distribuzione contenuti, partnership editoriali. Oggi il processo e' **interamente manuale**: cercare aziende o publisher, trovare contatti, valutare se sono in target, scrivere messaggi uno per uno. Tempo stimato per 50 contatti: **~40 ore di lavoro manuale**.

**Primo caso d'uso**: trovare publisher che ripubblicano i report Papernest su notizie energia/geopolitica, aumentando volume e velocita' di distribuzione senza perdere qualita'.

## La soluzione

Un sistema a **2 fasi** che separa la costruzione del database (approfondita, una tantum) dall'attivazione (rapida, reattiva).

```
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   FASE A — Costruzione database (asincrona)                          ║
║                                                                      ║
║   INPUT        →    ENTITA' TARGET     →    CONTATTI QUALIFICATI     ║
║   (prodotto/       (ricerca auto)           (database Google Sheet)  ║
║    contenuto)                                                        ║
║                                                                      ║
║   ┌──────────┐     ┌──────────────┐     ┌───────────────────┐       ║
║   │ Scheda   │     │ Web search   │     │ Decision maker /  │       ║
║   │ prodotto │ ──► │ Ahrefs       │ ──► │ Editor            │       ║
║   │ ICP      │     │ LinkedIn     │     │ Contatti email     │       ║
║   │ Target   │     │ Directory    │     │ Score qualifica    │       ║
║   └──────────┘     │ Google News  │     │ Messaggio custom   │       ║
║        ↑           └──────────────┘     └───────────────────┘       ║
║        │                  ↑                       ↑                  ║
║     UMANO              UMANO                   UMANO                 ║
║    approva             approva                approva                ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║   FASE B — Attivazione rapida (reattiva, target 2h)                  ║
║                                                                      ║
║   NOTIZIA  →  Filtra publisher rilevanti  →  Lista distribuzione     ║
║   (evento      dal database pronto            pronta per outreach    ║
║    caldo)                                                            ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

## Come funziona

### Fase A — Costruzione database

#### Step 1 — Capire cosa cercare
Il sistema riceve la scheda del prodotto/contenuto, il profilo del target ideale e i parametri di ricerca. Valida tutto, e produce un brief strutturato che guida gli step successivi.

**Checkpoint:** il brief viene mostrato per approvazione prima di procedere.

#### Step 2 — Trovare le entita' target
Ricerca automatica multi-canale. Per publisher: Ahrefs (DR/traffico), Google News, directory editoriali, LinkedIn. Per aziende B2B: Google Maps, LinkedIn, registri pubblici, directory di settore.

Ogni entita' viene classificata per settore, rilevanza e pertinenza con un **punteggio oggettivo**. Deduplicazione automatica a 3 livelli per evitare doppioni.

**Checkpoint:** report con numeri e distribuzione — l'operatore decide se procedere, ampliare, o restringere.

#### Step 3 — Qualificare e arricchire i contatti
Per ogni entita': identifica il contatto giusto (decision maker per B2B, editor/giornalista per publisher), genera email candidate, assegna un **punteggio di qualificazione**, e scrive un messaggio personalizzato.

**Checkpoint:** review dei risultati finali prima della consegna.

### Fase B — Attivazione rapida

Quando esce una notizia rilevante:
1. Si selezionano dal database i publisher piu' pertinenti (per topic, settore, velocita' di pubblicazione)
2. Si genera la lista di distribuzione con contatti pronti
3. Il team off-page invia il report in tempo reale

**Il database e' gia' pronto** — la Fase B e' solo un filtro + invio. Target: **2 ore** da notizia a distribuzione.

---

## Il sistema di scoring: configurabile e trasparente

Il cuore del sistema e' lo **scoring adattivo** — il modello cambia in base al tipo di target.

### Modello "Publisher Outreach" (primo caso d'uso)

| Criterio | Come viene calcolato | Peso |
|----------|---------------------|------|
| **Reach** | DR Ahrefs + traffico stimato → regole fisse | 30% |
| **Authority** | Chi decide di pubblicare (editor, direttore) → regole fisse | 25% |
| **Relevance** | Quanto il topic della testata matcha il contenuto → regole + AI | 30% |
| **Timeliness** | Velocita' di pubblicazione della testata → segnali osservabili | 15% |

### Modello "B2B Sales" (futuro)

| Criterio | Come viene calcolato | Peso |
|----------|---------------------|------|
| **Budget** | Fatturato/dimensione azienda → regole fisse | 25% |
| **Authority** | Job title del contatto → regole fisse | 30% |
| **Need** | Correlazione prodotto-azienda → regole + AI | 30% |
| **Timeline** | Segnali di mercato (hiring, funding) → regole fisse | 15% |

**~75% dello scoring e' deterministico** (regole codificate, stessi input = stesso output).
L'AI interviene solo dove il giudizio umano e' necessario: valutare la rilevanza reale di un publisher o il bisogno di un'azienda.

Ogni contatto riceve un punteggio da 0 a 10. Soglia di qualificazione: **6/10**.

---

## Pain point con fonti verificabili

Ogni pain point associato a un lead ha una **fonte esplicita**:

| Tipo fonte | Significato | Affidabilità |
|-----------|-------------|-------------|
| `website` | Trovato sul sito dell'azienda | Alta |
| `industry_report` | Da report/articolo di settore | Alta |
| `signal` | Da segnale osservabile (es. stanno assumendo) | Media |
| `speculative` | Dedotto senza evidenza diretta | Bassa — etichettato |

Il sales team sa sempre **su cosa può appoggiarsi** nella conversazione e cosa è ipotesi.

---

## Output: Excel CRM-ready

Il deliverable è un file Excel con due fogli:

**Foglio 1 — Lead:**
Nome, cognome, azienda, ruolo, email, telefono, LinkedIn, settore, dimensione, regione, punteggio ICP, punteggio BANT, qualificato sì/no, pain point (con fonte), messaggio personalizzato.

**Foglio 2 — Istruzioni di import:**
Mapping delle colonne verso i campi standard HubSpot e Salesforce, con istruzioni per l'importazione diretta.

---

## Compliance GDPR

Il sistema è progettato con la compliance integrata, non aggiunta dopo.

- **Base legale**: Art. 6(1)(f) GDPR — legittimo interesse, con balancing test documentato
- **Solo dati professionali**: email aziendali, ruoli, telefoni aziendali — mai dati personali
- **Solo fonti pubbliche**: siti web, LinkedIn pubblico, registri — mai scraping con login
- **Opt-out in ogni messaggio**: "Se non desideri essere contattato, rispondi 'cancellami'"
- **Data retention**: dati eliminati dopo 90 giorni se nessuna risposta
- **Logging**: ogni operazione è tracciata (fonti, date, numero di soggetti)

---

## Team e effort

| Chi | Effort | Ruolo |
|-----|--------|-------|
| **Alessandro** | 20% | Architettura, sistema, configurazione, esecuzione pipeline |
| **Collega off-page** | 50% | Ricerca publisher (Ahrefs), compilazione database, outreach, relazioni |

**Flusso operativo:**
1. Collega cerca publisher su Ahrefs e compila il Google Sheet template
2. Alessandro importa i dati come seed list nel sistema
3. Il sistema arricchisce, qualifica e produce il database completo
4. Collega usa il database per l'outreach quotidiano
5. Quando esce notizia → Fase B → lista distribuzione → collega invia

---

## Numeri chiave

| Metrica | Valore |
|---------|--------|
| Entita' processabili per run | 30-80 (free tier) |
| Canali di ricerca | 5+ (web, Ahrefs, LinkedIn, Google News, directory) |
| Costo infrastruttura | **€0-100/mese** (4 tier, vedi forecast sotto) |
| Tempo setup per nuovo target | ~15 min (compilare 3 file input — guida in `SETUP_GUIDE.md`) |
| Tempo attivazione (Fase B) | **~2 ore** da notizia a distribuzione |
| Supervisione umana | 3 checkpoint obbligatori |

## Forecast per tier di investimento

| | €0-10/mese | €25/mese | €50/mese | €100/mese |
|---|---|---|---|---|
| **Tool** | Ahrefs (gia' attivo) + free tier | + Hunter.io starter (200 verifiche) | + Apify pay-as-you-go | + Lemlist/Instantly (outreach) |
| **Publisher trovabili/mese** | 10-15 | 20-35 | 40-60 | 80-120 |
| **Publisher raggiunti/report** | 8-12 | 15-25 | 30-45 | 50-80 |
| **Pubblicazioni stimate/mese** | 2-4 | 5-9 | 9-16 | 15-25 |
| **Follow-up** | Gmail manuale | Gmail manuale | Gmail + template | Sequenze automatiche |
| **Collo di bottiglia** | Distribuzione manuale | Verifiche email limitate | Outreach manuale | Setup iniziale (~2 sett.) |

> Stime conservative (answer rate 15-25%, publication rate 30-40%). Report NON prodotti con AI — scritti dalla collega o dal team HP. L'AI interviene solo su distribuzione, matching e outreach.

---

## Cosa lo rende diverso

1. **Product-agnostic** — Non e' fatto per un prodotto specifico. Funziona per report editoriali, servizi B2B, contenuti di partnership. Cambi gli input, cambi il target. Stessa infrastruttura.

2. **2 velocita'** — La costruzione del database e' approfondita e accurata (Fase A). L'attivazione su notizia e' rapida e reattiva (Fase B, target 2h). Le due fasi sono indipendenti.

3. **Deterministico al ~75%** — Lo scoring, la deduplicazione, la classificazione sono basati su regole codificate. Non e' una black box: stessi input = stessi risultati. L'AI interviene solo dove serve giudizio qualitativo.

4. **Human-in-the-loop** — Il sistema non agisce mai da solo. Ogni step ha un checkpoint di approvazione. L'operatore controlla i numeri, i risultati, e decide come procedere.

5. **GDPR-by-design** — La compliance e' integrata, non aggiunta dopo. Regole codificate: blacklist domini personali, opt-out obbligatorio, retention automatica, logging di ogni trattamento. Adattata sia per outreach commerciale che per partnership editoriale.

6. **Scalabile con 4 tier** — 4 livelli di investimento (€0-100/mese), ognuno con capacita' e automazione crescenti. Si parte a costo zero e si scala solo quando i volumi lo giustificano.

## Dashboard operativa

Stack deciso: **Google Sheets** (backend) + **Google Apps Script Web App** (frontend).

3 pagine:
- **Welcome** — 4 KPI live (Lead Attivi, Qualificati, Tasso Conversione, Da Contattare) + funnel di conversione
- **Lead Attivi** — Filtri per prodotto, score, settore, regione. Colonne CRM-ready con messaggio sales espandibile
- **Storico** — Filtri per data, status. Dropdown editabili dal sales (Non contattato → In attesa → Convertito)

Preview statica approvata (`dashboard/preview.html`). Implementazione live post-primo run con dati reali.

## Preparazione operativa

| Documento | Cosa contiene | Stato |
|-----------|---------------|-------|
| `SETUP_GUIDE.md` | Guida passo-passo: setup MCP, compilare input, lanciare run, calibrare scoring | ✅ Pronto |
| `DOMANDE_COLLEGA_OFFPAGE.md` | 35 domande strutturate per mappare workflow collega (7 sezioni: publisher, workflow, metriche, tool, contenuti, pain point, dashboard) | ✅ Pronto |
| Domande CMO | 7 domande strategiche per il meeting (chi scrive, target numerico, mercati, KPI, budget, timeline, scenario) | ✅ Pronto |
| `dashboard/preview.html` | Preview 3 pagine stile Papernest con dati fittizi | ✅ Pronto |
| Forecast 4 tier | Tabella €0-100/mese con stime conservative (senza AI per produzione report) | ✅ Pronto |

---

## Roadmap

| Fase | Descrizione | Stato |
|------|-------------|-------|
| Architettura e design | Spec, data model, scoring rules, GDPR framework | ✅ Completato |
| Architettura 2 fasi | Separazione build database / attivazione rapida | ✅ Completato |
| Scoring configurabile | Modelli adattivi per publisher e B2B | ✅ Completato |
| Dashboard preview | Preview statica 3 pagine, stile Papernest | ✅ Completato |
| Setup Guide | Guida operativa completa per setup e run | ✅ Completato |
| Domande collega off-page | 35 domande strutturate per mappare workflow attuale | ✅ Completato |
| Domande + forecast CMO | 7 domande strategiche + forecast 4 tier (€0-100/mese) | ✅ Completato |
| Dashboard architecture | Stack deciso: Google Sheets + Apps Script, 3 pagine, auth Workspace | ✅ Completato |
| Brief CMO | Meeting con CMO per allineare KPI, target, budget, mercati | ⏳ Lunedi' 31 marzo |
| Setup orchestrazione | Skill workflow, MCP servers, pipeline | 🔄 In corso |
| Interview collega | Raccolta risposte alle 35 domande → requisiti sistema | ⏳ Post-brief |
| Google Sheet collega | Template strutturato per ricerca publisher | ⏳ Post-brief |
| Prima run pilota | Test end-to-end: report off-page → publisher | ⏳ Settimana 7-11 aprile |
| Dashboard live | Google Sheets + Apps Script, dati reali | 📋 Post-primo run |
| Multi-mercato | Publisher stranieri (da confermare al brief) | 📋 Roadmap |



*Documento aggiornato il 2026-03-30 — Lead Generation Engine v1.2*
