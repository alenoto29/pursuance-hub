# TEMPLATE — struttura obbligatoria per ogni flow doc

> Questo file definisce la struttura IDENTICA che ognuno dei 6 flow doc (`flows/<scenario>.md`) deve avere.
> L'HTML di fase 2 parsa i doc assumendo questa struttura: non deviare.
> Lingua: italiano, termini tecnici in inglese. Stile: denso, tabelle, zero fronzoli (come `attribution-a-to-z.md`).
> Concetti base (ATT, SKAN, SSOT, gap allocation...) NON si rispiegano: link a `../attribution-a-to-z.md#sezione`.

---

```markdown
# Flusso <canale> × <OS> — <etichetta breve>

> Spec sorgente: `specs/NN-<scenario>.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: <deterministico pieno | misto determ+SKAN | residuale>

## TL;DR

3-5 bullet: cosa caratterizza questo scenario, dove è forte, dove è cieco.

## Viaggio dati (spina dorsale)

Tabella con ESATTAMENTE queste colonne:

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|

Una riga per step del viaggio (click → store → install/primo open → attribution →
setCustomerUserId → eventi in-app → contratto → S2S ritorno → warehouse).
Gli step esatti li detta lo spec sheet dello scenario (possono variare: ASA non ha
redirect store, organic non ha click...).

## Failure modes

Callout per ogni failure mode elencato nello spec. Formato:

> ⚠️ **<nome>** — cosa si rompe, sintomo visibile, fix.

## Differenze vs gemello

Tabella o bullet: dove questo scenario diverge dallo scenario gemello indicato nello spec.
Solo differenze REALI, non parafrasi.

## Riga BigQuery finale

Esempio concreto di come appare l'utente di questo scenario nella tabella join del warehouse
(stile a-to-z §7). Una riga esempio + 2-3 frasi su cosa la rende riconoscibile.

## [SOLO scenari iOS misti] Slice & gap allocation

Come si spartisce il traffico tra slice deterministico / SKAN / modeled in QUESTO canale.
Rimando a a-to-z §8 per la meccanica di allocazione — non riderivarla.

## [SOLO scenari iOS paid] Appendice view-through

Breve: cosa succede alle impression senza click in questo canale su iOS.

## Rimandi

Link alle sezioni rilevanti del doc madre + fonti dello spec.
```

---

## Regole di compilazione (vincolanti)

1. **Zero fatti fuori spec.** Se lo spec sheet non lo dice, NON inventare: scrivi `[DA VERIFICARE: <cosa>]` e prosegui. Gli spec contengono già marker `[DA VERIFICARE]` → vanno mantenuti nel doc finale, mai risolti di fantasia.
2. **Copertura totale.** Ogni bullet dello spec deve comparire nel doc. Self-check finale obbligatorio (vedi RUNBOOK).
3. **Struttura fissa.** Sezioni esattamente come sopra, stesso ordine. Sezioni `[SOLO ...]` omesse dove non applicabili.
4. **No rispiegazioni.** Concetto già nel doc madre → link, non duplicare.
5. **1 file = 1 commit.** Prefisso `add:`.
