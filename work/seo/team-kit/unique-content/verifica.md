
name: unique-content-verifica
description: Use when unique-content has produced a list of editorial angles and you need to verify every factual claim before passing the brief to a content writer. Triggers: after unique-content output, "verifica angoli", "controlla claims", "fact-check brief".

# Unique Content — Verifica

Controlla ogni claim fattuale negli angoli editoriali prodotti da unique-content.
**La skill vince se trova errori, imprecisioni o miglioramenti. Perde se non trova nulla.**

## Principio

L'AI che ha prodotto gli angoli può aver allucinato numeri, date, normative, funzionalità o procedure. Ogni claim non verificato che arriva al content writer diventa un errore nella pagina pubblicata.

## Input

- Output completo di unique-content (lista angoli con motivazioni)
- Nome fornitore + cluster (per orientare le ricerche)

## Workflow

### Step 1 — Estrai tutti i claim verificabili

Leggi ogni angolo e lista ogni affermazione fattuale in modo atomico:
- Numeri (telefono, date, prezzi, soglie)
- Nomi di normative o delibere (es. "ARERA 399/2025")
- Funzionalità dichiarate (es. "WhatsApp disponibile", "trasferimento a umano garantito")
- Comportamenti di competitor (es. "Selectra non menziona X")
- Statistiche o dati di performance (es. "CTR 0.07%")
- Affermazioni su cosa il fornitore "non dice" o "non ha"

Ogni claim diventa una riga da verificare. **Non saltarne nessuno.**

### Step 2 — Verifica ogni claim con ricerca live

Per ogni claim:
1. Cerca la fonte primaria (sito ufficiale fornitore, testo normativa originale, comunicato stampa ufficiale)
2. Cerca attivamente **la versione contraddittoria** — non solo conferma, cerca smentita
3. Classifica con questa gerarchia fonti:

**Gerarchia fonti:**
- **Verde** = trovato su fonte primaria (sito ufficiale fornitore, PDF delibera ARERA, comunicato MIMIT) **oppure** trovato sia su segugio.it/facile.it **che** su fonte primaria
- **Giallo** = trovato solo su segugio.it o facile.it ma non confermato da fonte primaria → classificare ⚠ e citare la fonte secondaria esplicitamente
- **Rosso** = trovato su altre fonti secondarie (selectra, mondomobileweb, luce-gas.it, ecc.) → NON conta come conferma, classificare ⚠ + nota "fonte secondaria non qualificata: [nome sito]"

| Stato | Significato |
|-------|-------------|
| ✓ Confermato | Fonte primaria trovata, claim esatto (o primaria + segugio/facile) |
| ~ Approssimato | Claim vero nella sostanza ma impreciso nel dettaglio |
| ⚠ Non confermato | Solo fonte secondaria non qualificata, o nessuna fonte |
| ✗ Errato | Fonte trovata che contraddice il claim |
| ⏰ Obsoleto | Era vero, ora non più |

**Regole speciali per tipo di claim:**

**Numeri di telefono e contatti:**
- Verifica su fonte primaria (sito ufficiale fornitore)
- Segnala se il contatto è **difficile da trovare** (es. sepolto in FAQ, non nella pagina contatti principale) — questa è informazione utile per il content writer
- Formato segnalazione: `✓ Confermato — ma nascosto in [sezione specifica], non nella pagina contatti principale`

**Claim normativi (delibere, articoli di legge):**
- Fonte obbligatoria: testo originale della delibera (PDF ufficiale ARERA/MIMIT)
- Citare il numero di articolo esatto
- Se il PDF non è leggibile dal tool → classificare ⚠ con nota: "PDF non estraibile — verificare manualmente art. X della delibera Y"
- Analisi di studi legali (iusletter, statella) = fonte secondaria non qualificata per claim normativi

**Claim comparativi ("nessun competitor lo cita", "solo papernest lo spiega"):**
- Verificare **tutti** i competitor del cluster: facile.it, segugio.it, luce-gas.it, SOStariffe.it
- Output obbligatorio: conteggio di quanti lo citano + URL esatta per ciascuno
- Solo se 0 competitor lo citano → ✓ Confermato
- Se anche uno solo lo cita → ✗ Errato, con lista URL
- Formato: `Competitor check: facile.it ✗ [url] | segugio.it ✗ [url] | luce-gas.it ✓ non trovato | SOStariffe.it ✓ non trovato → 1/4 lo citano`

**Angoli parzialmente coperti in pagina papernest:**
- Se l'angolo è già in pagina ma trattato superficialmente → classificare come **"presente ma migliorabile"**
- Non scartarlo — segnalarlo come opportunità di arricchimento per il content writer
- Specificare: cosa c'è già + cosa manca

### Step 3 — Passa 2 anti-complacency

Se il pass 1 produce 0 claim con stato ✗/⚠/~:

- Rileggi ogni angolo cercando **affermazioni implicite** non esplicitate (es. "nessun competitor lo copre" → verificare attivamente su tutti i competitor elencati)
- Abbassa la soglia: anche "potrebbe essere più preciso" conta
- Cerca versioni più aggiornate di normative citate
- Verifica date di entrata in vigore dichiarate

Documenta il pass 2 nell'output.

**Se ancora 0 finding dopo il pass 2: segnalare esplicitamente con "PASS 2 ESEGUITO — 0 finding confermati" e motivare brevemente perché ogni claim regge.**

### Step 4 — Output

Per ogni angolo originale, produce la versione corretta/annotata:

```
**Angolo: [titolo]**
Status: ✓ OK / ⚠ Rivisto / ✗ Da rimuovere

[claim originale] → [stato] → [correzione se necessaria]
[claim originale] → [stato] → [correzione se necessaria]

Versione corretta del testo "Contenuto:" e "Perché funziona:" (se modificata)
Fonte: [URL fonte primaria]
```

Alla fine: riepilogo numerico
```
Angoli verificati: N
Claim totali: X
✓ Confermati: A  |  ~ Approssimati: B  |  ⚠ Non confermati: C  |  ✗ Errati: D  |  ⏰ Obsoleti: E
Angoli da rimuovere: N
Angoli da correggere: N
```

## Regole ferree

- **Mai "sembra plausibile"** come sostituto di una fonte trovata → classificare ⚠ Non confermato
- **Mai fidarsi dell'output di unique-content come fonte di sé stesso** — ogni claim va verificato da zero
- **Un angolo con claim ✗ va rimosso o riscritto completamente** — non si pubblica un brief con errori noti
- **Un angolo con soli claim ⚠ va segnalato** al content writer come "da verificare prima di scrivere"

## Anti-pattern

- Verificare solo i numeri di telefono e ignorare le affermazioni su normative o comportamenti competitor
- Classificare ✓ perché "l'AI di solito è accurata su questo"
- Saltare il pass 2 perché il pass 1 sembra pulito
- Fermarsi alla prima fonte che conferma senza cercare quella che smentisce
