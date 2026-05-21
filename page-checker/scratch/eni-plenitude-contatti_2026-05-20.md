# Page Checker Report — Eni Plenitude Numero Verde Contatti

**URL:** `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/`
**Data audit:** 2026-05-20
**Pagina aggiornata:** 23 aprile 2026 (autore: Daniele Pjetri)

---

## Pilastro 1 — Fact Check

**[MEDIO]** Canale WhatsApp assente — pagina non menziona WhatsApp `334 508 8552`. Fonti terze (Punti Energia, TagliaLaBolletta) lo riportano come ufficiale. Il sito ufficiale Plenitude non lo espone in homepage contatti ma il numero esiste. Aggiungere nella sezione "Gli altri contatti".

**[MEDIO]** Numero autolettura dedicato `800.999.800` non citato — la pagina indica solo i numeri generici (800.900.700 / 02.444.141) per l'autolettura. Fonti terze riportano `800.999.800` come linea dedicata h24 automatica. Verificare con fonte ufficiale e aggiungere se confermato.

**[BASSO]** Orari fibra non distinti — il sito ufficiale Plenitude specifica orari diversi per energia (lun-sab 8-20) e fibra (lun-sab 8-22). La pagina non menziona la differenza.

---

## Pilastro 2 — Italiano & Sintassi

**[MEDIO]** Concordanza plurale errata in H2 — "I numeri **verde** di Eni Plenitude" → "I numeri **verdi**" (aggettivo concorda col plurale). H2 iniziale, sotto H1.

**[BASSO]** Punto decimale in numeri telefonici — `02.444.141` usa punto come separatore. Uso ambiguo: in contesto italiano il punto nei numeri telefonici è accettabile ma atipico vs spazio (02 444 141). Non bloccante.

**[BASSO]** Disomogeneità formato numeri — `800.900.700` vs `02.444.141`. Manca prefisso internazionale su alcuni, presente su altri (`+39 02.444.141`). Standardizzare.

---

## Pilastro 3 — AI/Spam Detection

Tutti GREEN. Nessun finding critico.

**[BASSO]** H2 "Gli altri contatti: PEC, area clienti, app" — struttura a due punti (Topic: Spiegazione), marker AI `colon_ai_structure`, score=20. Riformulare in "PEC, area clienti e app: tutti i contatti Eni Plenitude".

**[BASSO]** 2 H2 oltre 80 caratteri:
- "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?" (90ch) → accorciare
- "Quando conviene chiamare il centralino per trovare subito un operatore disponibile?" (83ch) → accorciare

---

## Pilastro 4 — Internal Linking

**[MEDIO]** Link in-body: **8** (target ≥10). Mancano 2 link.

Link presenti:
1. "Eni Plenitude" → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/`
2. "voltura a Eni Plenitude" → `.../voltura/`
3. "servizio per l'autolettura" → `.../autolettura/`
4. "richiedere la rateizzazione" → `.../bolletta/rateizzazione/`
5. "area clienti" → `.../area-clienti/`
6. "stato delle tue fatture" → `.../bolletta/`
7. "E-Distribuzione" → `.../distributori/e-distribuzione/numero-verde-contatti-assistenza/`
8. Autore → `/redazione/daniele-pjetri/`

Proposte (5 link, posizione + anchor):
- **"offerte Eni Plenitude"** → `.../offerte/` — sotto H2 "I numeri verde", frase prime righe
- **"subentro Eni Plenitude"** → `.../subentro/` — sotto H2 "Come parlare con un operatore", dopo "nuova fornitura"
- **"recensioni Eni Plenitude"** → `.../recensioni/` — nella FAQ "Quali operazioni posso gestire", come approfondimento
- **"disdetta contratto"** → `.../enil-plenitude/` — nella FAQ su cambi fornitore
- **"Eni Plenitude Store"** → `.../eni-plenitude-store/` — sotto "Gli altri contatti"

Anchor tutti descrittivi, fingerprint match ≥0.60. Nessun broken link rilevato. Nessuna cannibalization (0 competitor condividono ≥3 token con H1).

---

## Pilastro 5 — Mobile UX & Leggibilità

**[MEDIO]** Gulpease fuori range su 2/3 campioni:
- Intro H2 iniziale: **73.9** (target 55-70) — testo troppo semplice
- Truffe telefoniche: **70.4** — al limite superiore
- Come parlare operatore: **62.3** — in range

Il range superiore sforato indica registo troppo colloquiale per pagine informative. Aumentare complessità frasi o ridurre frammentazione.

**[BASSO]** Tabella disponibilità operatori (lun-dom, fasce orarie) — verificare presenza wrapper `table-container__wrapper` per scroll mobile. Non verificabile da WebFetch.

---

## Riepilogo

**0 critici | 5 medi | 6 bassi** — Verdetto: **Fix necessari**

### Priorità intervento
1. Aggiungere WhatsApp `334 508 8552`
2. Portare link in-body a ≥10 (aggiungerne 2-5)
3. Correggere "I numeri verde" → "I numeri verdi"
4. Accorciare 2 H2 oltre 80ch
5. Rivedere Gulpease (frasi più strutturate)

### Fonti verifica
- [Sito ufficiale Eni Plenitude Contatti](https://eniplenitude.com/contatti)
- [Punti Energia — Eni Plenitude Servizio Clienti](https://puntienergia.com/fornitori/eni/servizio-clienti)
- [TagliaLaBolletta — Eni Plenitude Numero Verde](https://taglialabolletta.it/energia/eni-plenitude-numero-verde)
- [tariffe-energia.it — Numero Verde Plenitude](https://www.tariffe-energia.it/eni-plenitude/numero-verde/)

---

## Token Consumption

I dati di consumo **non sono accessibili via tooling interno**. Ecco dove recuperarli:

### Per l'intera conversazione (session-level)
- **Claude Code UI** → clicca l'icona ⓘ o il badge "Usage" nella barra in alto
- Suddivisione: input / output / cache read / cache write

### Per singolo passaggio pipeline
- **Usage breakdown per turno** non esposto direttamente. Alternativa: esportare il transcript (menu `...` > Export) e parsare i blocchi `usage` nel JSON.

### Stima approssimativa da osservazione
| Passaggio | Modello | Note |
|---|---|---|
| WebFetch URL + 2x WebSearch | Haiku (fetch+search interni) | Non scalano token conversazione |
| WebFetch sito ufficiale + score_headings + Gulpease | — | Script Python locali, 0 token |
| 2x WebSearch (estero + WhatsApp) | Haiku (search interni) | Non scalano token conversazione |
| Report composition | — | Incluso nei token totali sessione |

Il grosso del consumo è su questo modello (DeepSeek) per orchestrazione + stesura report, non sui WebSearch che usano modelli piccoli dedicati.

Per dati precisi: **`/usage`** nella chat oppure esporta il transcript.
