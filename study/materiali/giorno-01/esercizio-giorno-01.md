# Giorno 1 — Esercizio Pratico

## Primo Contatto con Claude Code

### Obiettivo
Fare il primo task reale con Claude Code su VS Code e osservare come l'agente lavora.

---

### Setup (2 min)
1. Apri VS Code
2. Apri la cartella del tuo progetto come workspace
3. Apri il pannello Claude Code (icona nella sidebar o Cmd+Shift+P → "Claude Code")

---

### Esercizio (8 min)

**Prompt da dare a Claude Code:**

```
Crea un file HTML chiamato "campagna-example.html" nella cartella corrente.

Il file deve contenere:
- Una tabella con 5 campagne Google Ads di esempio per il mercato energia in Italia
- Colonne: Nome Campagna, Budget Mensile, Impressions, Clicks, CTR, Conversioni, CPA
- Dati realistici ma inventati
- Stile: sfondo scuro, font moderno, tabella leggibile
- Un titolo "Report Campagne Q1 2026"

Non chiedermi conferma, fai tutto in autonomia.
```

### Cosa Osservare (importante!)

Mentre Claude lavora, presta attenzione a:

- [ ] **Legge la struttura della cartella?** (tool: Bash/ls o Glob)
- [ ] **Crea il file direttamente?** (tool: Write)
- [ ] **Decide autonomamente lo stile CSS?** (senza che tu glielo dica nel dettaglio)
- [ ] **Quanto tempo ci mette?** (cronometra)
- [ ] **Ti chiede permesso prima di scrivere il file?** (sistema di permessi)
- [ ] **Legge il CLAUDE.md se presente?** (contesto persistente del progetto)

### Dopo l'esecuzione

1. Apri il file HTML nel browser (click destro → "Open with Live Server")
2. Valuta: e utilizzabile? I dati sembrano realistici? Lo stile e professionale?
3. **NON correggere manualmente** — se qualcosa non va, dai feedback a Claude e lascia che corregga lui

---

### Auto-correzione

Dopo aver completato l'esercizio, chiedi a Claude Code:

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

### Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| Claude ha creato il file senza che tu intervenissi? | |
| L'HTML si apre correttamente nel browser? | |
| La tabella contiene tutte le colonne richieste? | |
| Non hai modificato manualmente il codice? | |
| Sai spiegare cosa sono LLM, token e context window (fino a 1M token nei modelli recenti)? | |

**Target Giorno 1**: almeno 4/5 check.

---

### Salva i progressi

Apri (o crea) il file `progressi.md` nella root del tuo progetto e aggiungi:

```markdown
## Giorno 1 — [data di oggi]
**Esercizio**: Primo contatto — creazione file HTML
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
