# Lead Generation Engine
### Sistema automatizzato di lead generation per Papernest

---

<br>

> **Progettato e architettato da Alessandro Noto**
> Digital Marketing & SEO — Papernest, Barcellona
>
> *Sistema product-agnostic: funziona con qualsiasi prodotto, servizio o contenuto — cambia l'input, non l'infrastruttura.*

<br>

---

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
| **Collega off-page** | 50% | Ricerca publisher, compilazione database, outreach, relazioni |

La collega alimenta il database con ricerca manuale (Ahrefs, Google) su un Google Sheet strutturato. Alessandro gestisce il motore che arricchisce, qualifica e prepara i contatti per la distribuzione.

---

## Numeri chiave

| Metrica | Valore |
|---------|--------|
| Entita' processabili per run | 30-80 (free tier) |
| Canali di ricerca | 5+ (web, Ahrefs, LinkedIn, Google News, directory) |
| Costo infrastruttura | **€0** (tutto free tier) |
| Tempo setup per nuovo target | ~15 min (compilare 3 file input) |
| Tempo attivazione (Fase B) | **~2 ore** da notizia a distribuzione |
| Supervisione umana | 3 checkpoint obbligatori |

---

## Cosa lo rende diverso

1. **Product-agnostic** — Non e' fatto per un prodotto specifico. Funziona per report editoriali, servizi B2B, contenuti di partnership. Cambi gli input, cambi il target. Stessa infrastruttura.

2. **2 velocita'** — La costruzione del database e' approfondita e accurata (Fase A). L'attivazione su notizia e' rapida e reattiva (Fase B, target 2h). Le due fasi sono indipendenti.

3. **Deterministico al ~75%** — Lo scoring, la deduplicazione, la classificazione sono basati su regole codificate. Non e' una black box: stessi input = stessi risultati. L'AI interviene solo dove serve giudizio qualitativo.

4. **Human-in-the-loop** — Il sistema non agisce mai da solo. Ogni step ha un checkpoint di approvazione. L'operatore controlla i numeri, i risultati, e decide come procedere.

5. **GDPR-by-design** — La compliance e' integrata, non aggiunta dopo. Regole codificate: blacklist domini personali, opt-out obbligatorio, retention automatica, logging di ogni trattamento. Adattata sia per outreach commerciale che per partnership editoriale.

6. **Scalabile e a costo zero** — Costruito su tool gratuiti. Quando i volumi crescono, si scala upgrading i singoli servizi senza cambiare l'architettura.

---

## Roadmap

| Fase | Descrizione | Stato |
|------|-------------|-------|
| Architettura e design | Spec, data model, scoring rules, GDPR framework | ✅ Completato |
| Architettura 2 fasi | Separazione build database / attivazione rapida | ✅ Completato |
| Scoring configurabile | Modelli adattivi per publisher e B2B | ✅ Completato |
| Dashboard preview | Preview statica 3 pagine, stile Papernest | ✅ Completato |
| Brief CMO | Definizione dettagli operativi, KPI, mercati target | ⏳ Lunedi' 31 marzo |
| Setup orchestrazione | Skill workflow, MCP servers, pipeline | 🔄 In corso |
| Google Sheet collega | Template strutturato per ricerca publisher | ⏳ Post-brief |
| Prima run pilota | Test end-to-end: report off-page → publisher | ⏳ Settimana 7-11 aprile |
| Dashboard live | Google Sheets + Apps Script, dati reali | 📋 Post-primo run |
| Multi-mercato | Publisher stranieri (da confermare al brief) | 📋 Roadmap |

---

<br>
costruito da Alessandro

Architettura del sistema, design del data model, framework di scoring adattivo, compliance GDPR, orchestrazione AI. Costruito con Claude Code come infrastruttura di esecuzione, il design — le decisioni su *cosa* costruire, *come* strutturarlo, e *perche'* ogni pezzo esiste

> *"L'AI esegue. L'architettura e' umana."*

<br>

---

*Documento aggiornato il 2026-03-27 — Lead Generation Engine v1.1*
