---
name: verifica-claims-pagina
description: Verifica rigorosa di tutti i claim fattuali presenti in una pagina papernest.it. Usato nel Pilastro 2 (Fact-Check) del page-checker. La skill vince se trova errori o imprecisioni, perde se non trova nulla.
---

# Verifica Claims — Pagina Intera

Estrae e verifica ogni claim fattuale presente nell'articolo. Stessa logica di `unique-content/verifica.md` ma applicata a una URL intera invece che a un brief.

## Differenze rispetto a verifica.md

| Aspetto | verifica.md (brief) | verifica-claims.md (pagina) |
|---------|--------------------|-----------------------------|
| Input | Lista claim da brief | URL → fetch → estrazione automatica |
| Scope | Solo claim degli angoli | Tutti i claim dell'articolo |
| Output "Angolo" | Nome angolo editoriale | Sezione / H2 dove appare il claim |

## Step 1 — Fetch e estrazione claim

1. Fetch della pagina dall'URL
2. Estrai **ogni** affermazione verificabile, organizzata per H2/sezione:
   - Numeri di telefono e contatti (telefono, WhatsApp, fax, email, PEC)
   - Orari (call center, sportelli, servizi digitali)
   - Prezzi e tariffe (€/kWh, €/Smc, canoni, bonus)
   - Riferimenti normativi (delibere ARERA, leggi, decreti) — citare articolo dichiarato
   - Procedure dichiarate ("per fare X devi chiamare Y")
   - Claim su competitor ("nessun altro fornitore offre X")
   - Dati aziendali (anno fondazione, numero clienti, certificazioni)
   - Date di validità di offerte o informazioni
3. Non saltare claim "ovvi" — anche i numeri di telefono principali vanno verificati

## Step 2 — Verifica ogni claim

Per ogni claim estratto, applica la **gerarchia fonti**:

**Verde** = trovato su fonte primaria (sito ufficiale fornitore, PDF delibera ARERA/MIMIT, comunicato stampa ufficiale) **oppure** trovato sia su segugio.it/facile.it **che** su fonte primaria

**Giallo (⚠)** = trovato solo su segugio.it o facile.it senza conferma primaria → classificare ⚠ + citare fonte secondaria

**Non qualificato** = trovato solo su altri aggregatori (selectra, mondomobileweb, luce-gas.it, ecc.) → NON conta come conferma → classificare ⚠ + nota "fonte secondaria non qualificata: [sito]"

| Stato | Significato |
|-------|-------------|
| ✓ Confermato | Fonte primaria (o primaria + segugio/facile) |
| ~ Approssimato | Vero nella sostanza, impreciso nel dettaglio |
| ⚠ Non confermato | Solo fonte secondaria non qualificata, o nessuna fonte |
| ✗ Errato | Fonte trovata che contraddice il claim |
| ⏰ Obsoleto | Era vero, ora non più |

**Regole speciali:**

**Numeri di telefono e contatti:**
- Verifica su fonte primaria (sito ufficiale fornitore)
- Segnala se difficile da trovare: `✓ ma nascosto in [sezione] — non nella pagina contatti principale`
- Doppio check: se trovi su segugio, verifica anche su fonte primaria

**Claim normativi:**
- Fonte obbligatoria: testo originale delibera (PDF ARERA/MIMIT)
- Citare numero articolo esatto
- Se PDF non leggibile: `⚠ PDF non estraibile — verificare manualmente art. X della delibera Y`
- Analisi di studi legali = fonte secondaria non qualificata per claim normativi

**Claim comparativi ("nessun competitor", "solo noi"):**
- Verificare su: facile.it, segugio.it, luce-gas.it, SOStariffe.it
- Output: conteggio + URL per ogni competitor che lo cita
- ✓ solo se 0 competitor lo citano

**Prezzi e tariffe:**
- Prezzo senza data di validità esplicita = ⚠ automatico (può essere obsoleto)
- Verificare sempre su fonte primaria (sito fornitore o ARERA)

## Step 3 — Pass 2 anti-complacency

Se pass 1 produce 0 claim con stato ✗/⚠/~:
- Rileggi cercando affermazioni implicite non esplicitate
- Abbassa soglia: anche "potrebbe essere più preciso" conta
- Cerca versioni più aggiornate di normative citate
- Verifica date di entrata in vigore di delibere

Documenta il pass 2 nell'output. Se ancora 0 finding: segnalare esplicitamente "PASS 2 ESEGUITO — 0 finding" con motivazione per ciascun claim principale.

## Output — Tabella unificata

```markdown
| Sezione (H2) | Claim verificato | Stato | Fix |
|--------------|-----------------|-------|-----|
| [H2 dove appare] | [claim atomico] | ✓/~/⚠/✗/⏰ | [fix o "-"] |
```

Righe con ✗: aggiungere **[CRITICO — DA CORREGGERE]**
Righe con ⏰: aggiungere **[OBSOLETO — AGGIORNARE]**
Righe con ⚠: aggiungere **[VERIFICARE MANUALMENTE]**

Dopo la tabella:

```
---
Claim verificati: X
✓ A  |  ~ B  |  ⚠ C  |  ✗ D  |  ⏰ E
Verifiche manuali obbligatorie: [elenco]
Verdetto Fact-Check: Pubblicabile ✓ | Fix necessari ⚠ | Da revisionare ✗
---
```

## Regole ferree

- **Mai "sembra plausibile"** senza fonte trovata → ⚠ Non confermato
- **Un numero di telefono errato è Critico** — viene letto da utenti reali
- **Prezzi senza data = ⚠ automatico** — i prezzi energia cambiano mensilmente
- **Pass 2 obbligatorio** se pass 1 produce 0 finding — documentarlo sempre
