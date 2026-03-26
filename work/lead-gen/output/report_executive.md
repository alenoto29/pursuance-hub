# B2B Lead Generation Engine
### Sistema automatizzato di lead generation per Papernest Italia

---

<br>

> **Progettato e architettato da Alessandro Noto**
> Digital Marketing & SEO — Papernest, Barcellona
>
> *Sistema product-agnostic: funziona con qualsiasi prodotto o servizio B2B.*

<br>

---

## Il problema

Il team sales ha bisogno di lead qualificati per vendere prodotti B2B. Oggi il processo è **interamente manuale**: cercare aziende, trovare contatti, valutare se sono in target, scrivere messaggi uno per uno. Tempo stimato per 50 lead: **~40 ore di lavoro manuale**.

## La soluzione

Un sistema in 3 fasi che automatizza l'intero flusso — dall'input del prodotto all'Excel pronto per il CRM — con supervisione umana a ogni passaggio.

```
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   PRODOTTO     →    AZIENDE TARGET    →    LEAD QUALIFICATI      ║
║   (input)           (ricerca auto)         (Excel CRM-ready)     ║
║                                                                  ║
║   ┌──────────┐     ┌──────────────┐     ┌───────────────────┐    ║
║   │ Scheda   │     │ Web search   │     │ Decision maker    │    ║
║   │ prodotto │ ──► │ Google Maps  │ ──► │ Contatti email    │    ║
║   │ ICP      │     │ LinkedIn     │     │ Score BANT        │    ║
║   │ Target   │     │ Registri     │     │ Pain point        │    ║
║   └──────────┘     │ Directory    │     │ Messaggio custom  │    ║
║        ↑           └──────────────┘     └───────────────────┘    ║
║        │                  ↑                       ↑              ║
║     UMANO              UMANO                   UMANO             ║
║    approva             approva                approva            ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## Come funziona

### Fase 1 — Capire cosa cercare
Il sistema riceve la scheda del prodotto, il profilo del cliente ideale e i parametri di ricerca. Valida tutto, e produce un brief strutturato che guida le fasi successive.

**Checkpoint:** il brief viene mostrato per approvazione prima di procedere.

### Fase 2 — Trovare le aziende
Ricerca automatica su 5 canali (web, Google Maps, LinkedIn, registri pubblici, directory di settore). Ogni azienda viene classificata per settore (codici ATECO), dimensione, e pertinenza con un **punteggio oggettivo**.

Deduplicazione automatica a 3 livelli per evitare doppioni.

**Checkpoint:** report con numeri e distribuzione — l'operatore decide se procedere, ampliare, o restringere.

### Fase 3 — Qualificare e preparare i lead
Per ogni azienda: identifica il decision maker, genera email candidate, assegna un **punteggio BANT** (Budget, Authority, Need, Timeline), e scrive un messaggio personalizzato.

**Checkpoint:** review dei risultati finali prima della consegna.

---

## Il sistema di scoring: trasparente e replicabile

Il cuore del sistema è lo **scoring BANT** — un metodo standard di qualificazione lead usato da team sales enterprise.

| Criterio | Come viene calcolato | Peso |
|----------|---------------------|------|
| **Budget** | Basato su fatturato/dimensione azienda → regole fisse | 25% |
| **Authority** | Basato su job title del contatto → regole fisse | 30% |
| **Need** | Correlazione prodotto-azienda → analisi AI | 30% |
| **Timeline** | Segnali di mercato (hiring, funding, crescita) → regole fisse | 15% |

**75% dello scoring è deterministico** (regole codificate, stessi input = stesso output).
Solo il 25% usa intelligenza artificiale, e solo dove serve: capire *quanto* un'azienda ha bisogno del prodotto.

Ogni lead riceve un punteggio da 0 a 10. Soglia di qualificazione: **6/10**.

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

## Numeri chiave

| Metrica | Valore |
|---------|--------|
| Aziende processabili per run | 30-80 (free tier) |
| Canali di ricerca | 5 (web, Maps, LinkedIn, registri, directory) |
| Costo infrastruttura | **€0** (tutto free tier) |
| Tempo setup per nuovo prodotto | ~15 min (compilare 3 file input) |
| Supervisione umana | 3 checkpoint obbligatori |

---

## Cosa lo rende diverso

1. **Product-agnostic** — Non è fatto per un prodotto specifico. Cambi gli input, cambi il target. Stessa infrastruttura, infinite applicazioni.

2. **Deterministico al 95%** — Lo scoring, la deduplicazione, la classificazione sono basati su regole codificate. Non è una black box: stessi input = stessi risultati. L'AI interviene solo dove il giudizio umano è necessario (valutare il bisogno reale di un'azienda).

3. **Human-in-the-loop** — Il sistema non agisce mai da solo. Ogni fase ha un checkpoint di approvazione. L'operatore controlla i numeri, i risultati, e decide come procedere.

4. **GDPR-by-design** — La compliance non è un afterthought. Le regole sono codificate nel sistema: blacklist domini personali, opt-out obbligatorio, retention automatica, logging di ogni trattamento.

5. **Scalabile e a costo zero** — Costruito interamente su tool gratuiti. Quando i volumi crescono, si scala upgrading i singoli servizi senza cambiare l'architettura.

---

## Roadmap

| Fase | Descrizione | Stato |
|------|-------------|-------|
| Architettura e design | Spec, data model, scoring rules, GDPR framework | ✅ Completato |
| Setup orchestrazione | Skill workflow, MCP servers, pipeline | 🔄 In corso |
| Prima run pilota | Test end-to-end con prodotto reale | ⏳ Prossimo step |
| Integrazione CRM | Push diretto HubSpot/Salesforce | 📋 Roadmap |
| Multi-lingua | Francia, Spagna | 📋 Roadmap |
| Dashboard CMO | Monitoring e metriche per run | 📋 Roadmap |

---

<br>
costruito da Alessandro

Architettura del sistema, design del data model, framework di scoring BANT, compliance GDPR, orchestrazione AI. Costruito con Claude Code come infrastruttura di esecuzione, il design — le decisioni su *cosa* costruire, *come* strutturarlo, e *perché* ogni pezzo esiste

> *"L'AI esegue. L'architettura è umana."*

<br>

---

*Documento generato il 2026-03-26 — B2B Lead Generation Engine v1.0*
