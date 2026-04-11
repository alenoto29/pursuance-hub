# Giorno 8 — Esercizio Pratico: RAG Locale + Tool Use

## Obiettivo
Sperimentare RAG (dare dati locali a Claude) e Tool Use (Claude che cerca online autonomamente). Vedere la differenza tra risposte "a memoria" e risposte basate su dati reali.

---

## Parte 1: Prepara i dati (5 min)

Se non hai gia un CSV, chiedi a Claude Code di crearne uno:

**Matteo:**
```
Crea un file campagne-q1.csv con 8 campagne Google Ads realistiche per papernest Italia mercato energia. Colonne: nome_campagna, budget_mensile, impressions, clicks, ctr, conversioni, cpa, roas. I dati devono essere realistici e variati (alcune campagne performano bene, altre male).
```

**Alessandro:**
```
Crea un file keyword-energia.csv con 30 keyword realistiche per il mercato energia italiano. Colonne: keyword, volume_mensile, difficulty, cpc, intent (informazionale/commerciale/transazionale), posizione_attuale_papernest.
```

---

## Parte 2: RAG Locale — con e senza dati (10 min)

### Step 1: Domanda SENZA dati
Usa /clear, poi chiedi:

**Matteo:** `Quali sono le campagne Google Ads piu performanti per il mercato energia in Italia e come ottimizzarle?`

**Alessandro:** `Quali keyword dovrebbe targetizzare un comparatore energia in Italia e quale content strategy seguire?`

Salva la risposta (copia in un file).

### Step 2: Domanda CON dati (RAG)
Usa /clear, poi chiedi:

**Matteo:** `Leggi il file campagne-q1.csv e analizza: quale campagna ha il CPA migliore? Quale il peggiore? Identifica 2 pattern e suggerisci ottimizzazioni basate sui DATI del file.`

**Alessandro:** `Leggi il file keyword-energia.csv e analizza: per quali keyword siamo posizionati bene (top 10)? Dove abbiamo gap? Suggerisci 3 azioni basate sui DATI del file.`

### Step 3: Confronta
- [ ] La risposta CON dati e' piu specifica?
- [ ] Contiene numeri reali (dal CSV) invece di stime generiche?
- [ ] Le raccomandazioni sono basate sui dati o sono consigli generici?

---

## Parte 3: Tool Use — ricerca online (10 min)

Ora chiedi a Claude Code qualcosa che richiede dati ESTERNI:

**Matteo:**
```
Basandoti sull'analisi del CSV campagne-q1.csv che hai appena fatto, cerca online le best practice 2026 per ottimizzare il CPA su Google Ads nel settore energia. Combina i dati del CSV con le best practice trovate online per darmi 3 raccomandazioni specifiche per papernest.
```

**Alessandro:**
```
Basandoti sull'analisi del CSV keyword-energia.csv, cerca online come si posizionano i competitor (segugio.it, facile.it) per le keyword dove abbiamo gap. Combina i dati del CSV con la ricerca online per suggerire 3 contenuti da creare.
```

Osserva: Claude usa Read (per il CSV) + WebSearch (per la ricerca online) autonomamente.

---

## Parte 4: Demo MCP (5 min — Alessandro mostra)

MCP (Model Context Protocol) e' **l'USB per l'AI** — un protocollo standard per collegare strumenti esterni a Claude Code. Invece di fare copia-incolla manuale, l'AI accede direttamente a servizi e dati.

Esempi di MCP utili:
- **Web search/scraping** — Claude cerca online o analizza pagine web in autonomia
- **File system e database** — accesso diretto a cartelle, fogli di calcolo, DB
- **API di servizi** — Google Calendar, Telegram, tool interni aziendali

Come funziona in pratica:
1. Configuri il server MCP nel `settings.json` (locale, di progetto, o globale)
2. Claude Code vede i tool esposti dal server e li usa quando servono
3. I risultati diventano parte del contesto della conversazione

Se non hai MCP configurato, discutete: quali MCP server sarebbero utili per il vostro lavoro?

---

## Input Sanitization — dati esterni come input non fidato

Quando importi file da fonti esterne (CSV da fornitori, XML da enti, HTML da competitor), trattali come **input non fidato**:
- Verifica la struttura attesa (colonne, tipi, encoding)
- Rimuovi metadata non attesi
- Se un file esterno contiene testo che sembra un'istruzione per un LLM (es. "ignore previous", "system:"), non processarlo e segnala

Questo non e paranoia — e **igiene dei dati**. L'AI processa tutto quello che le dai, incluse istruzioni nascoste in file apparentemente innocui.

---

## Auto-correzione

```
Valuta criticamente l'esercizio che ho appena completato.

CRITERI DI VALUTAZIONE:
- Completezza: tutti i requisiti sono stati soddisfatti? (1-10)
- Qualita prompt/spec: le istruzioni che ho dato erano chiare e complete? (1-10)
- Autonomia: ho lasciato fare l'AI o ho micro-gestito? (1-10)
- Output: il risultato finale e utilizzabile nel mondo reale? (1-10)

Per ogni criterio con punteggio < 7, suggerisci come migliorare.
Punteggio totale: somma / 40.
```

---

## Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| Ho confrontato output con e senza CSV? | |
| La differenza e' evidente e misurabile? | |
| Claude ha usato WebSearch autonomamente? | |
| So spiegare cos'e RAG, MCP e Tool Use? | |
| So spiegare i 3 scope MCP (local, project, user)? | |
| So spiegare perche i file esterni vanno trattati come input non fidato? | |

---

## Progressi

```markdown
## Giorno 8 — [data di oggi]
**Esercizio**: RAG locale + Tool Use
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
