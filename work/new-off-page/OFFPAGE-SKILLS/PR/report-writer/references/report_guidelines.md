# Report guidelines — il contratto editoriale del writer

Cosa deve ESSERE il **Report** (deliverable `.docx` degli stage 3-5). Le 3 skill costruiscono
il modello docx contro questa struttura. Distinto da `papers-references/references/top_tier_targets.md`
(quello guida l'ADVISOR a scegliere angolo/analisi; QUESTO guida il WRITER a comporre il documento).

> Posizionamento: grey zone tra articolo stampa e paper. **Spina scientifica, superficie
> chiara da tabloid.** Il lettore non è il pubblico generico: è un **editor top-tier IT**
> che decide se scrivere un pezzo sui tuoi dati. Si ottimizza per *pickup*, non per completezza.

## 0. Execution guidelines (Alessandro, 2026-06-01)

**Tono:**
- Giornalistico, NON accademico.
- Spiegazioni chiare e semplici.
- Paragrafi brevi + affermazioni forti.

**Da evitare:**
- Nessuna tabella grezza senza spiegazione (ogni tabella/numero accompagnato da prosa in chiaro).
- Nessun gergo eccessivamente tecnico.
- Nessun "data dumping" (non scaricare dati; seleziona e racconta il significato).

## 1. Struttura del documento (sezioni del modello docx)

Mappa 1:1 con la "structure that pickups like" + il modello di `docx_writer.build_report`:

| # | Sezione docx | Contenuto | Note |
|---|---|---|---|
| 1 | **title** | = l'headline number/claim | un numero quotabile È il titolo, no gergo |
| 2 | **subtitle** (standfirst) | il finding in una frase | corsivo, wallet/nazionale |
| 3 | sezione **"I numeri chiave"** | 5-7 stat quotabili (bullets) | ogni numero tracciabile a `compute.py` |
| 4 | sezioni **per analisi** | narrativa attorno ai numeri veri | metodo nel box, numero nel testo |
| 5 | **charts** (stage 4) | 1 signature chart + eventuali secondari | branded, self-explanatory |
| 6 | narrativa **"Perché"** | la sintesi del pattern | il significato, non il metodo |
| 7 | **methodology** (box) | metodo + fonte + data retrieval | credibilità, skippabile |
| 8 | **chiusura** | conclusioni + licenza di riuso + contatto | vedi §8 |

`appendix` (domande/commenti) = solo draft 1-2, MAI nel finale (§ pipeline).

## 2. Lunghezza e ritmo

- Corpo **800-1200 parole**. La profondità vera vive in tabelle/box, non nel corpo.
- Frasi brevi (gate italian-proofreader: < 25 parole). **Paragrafi brevi (2-3 frasi) +
  affermazioni forti** (§0).
- Una idea per sezione. Il box metodologico assorbe il rigore.

## 3. Tono e registro

- **Registro: giornalistico, non accademico** (§0). Spiegazioni chiare e semplici, italiano
  leggibile e autorevole. Numero in chiaro, metodo in box.
- Mai gergo eccessivamente tecnico — non solo nel titolo: in tutto il corpo ("abnormal
  returns" sta nel box metodologico, non nel testo che legge l'editor).

## 4. Regole sui numeri (il cuore)

- **Un headline number.** Una singola stat quotabile che è il titolo.
- **Traduci in €/bolletta o totale nazionale.** €/MWh astratto → "la tua bolletta" / "€X
  all'anno alla famiglia tipo". Wallet/nazionale = massimo pickup.
- **Esclusività**: un numero che *nessun altro ha calcolato* (calc/indice proprio). Se è già
  in un comunicato o lo dà Perplexity → morto.
- **Tracciabilità**: ogni numero risale a un result `computed:True` di `compute.py`. Zero
  numeri dal modello.
- **`[DA CALCOLARE]` visibile**: un'analisi non calcolata resta flaggata nel testo e nelle
  domande dell'appendice (draft 1-2); MAI riempita con un numero plausibile.
- **Significatività dove serve**: n piccolo → aggiungi il t-stat (kill del "n=7 critique").

## 5. Grafici (stage 4)

- **Una signature chart** pulita e auto-esplicativa; eventuali secondari solo se aggiungono.
- Branded (`references/brand.py`): palette/font papernest, no chartjunk.
- Visualizza SOLO numeri calcolati; titolo del grafico = il messaggio, non "Figura 1".
- Fonte + data retrieval in footer del grafico (gli editor controllano la provenance).

## 6. Box metodologico

- Sezione "Metodologia e fonti": metodo nominato (es. "event study, CAR + t-test"), feed +
  data di retrieval, eventuali assunzioni.
- Skippabile dal lettore frettoloso, decisivo per chi verifica. Il rigore vive QUI.

## 7. Cosa uccide il pickup (evita)

- **Tabella grezza senza spiegazione** (ogni tabella/numero va raccontato in chiaro) ·
  **gergo tecnico** · **data dumping** (dati scaricati senza significato) ·
  n piccolo senza significatività · nessun taglio Italia · over-claim di causalità che i
  dati non reggono · un numero che contraddice una fonte ovvia senza spiegare perché ·
  feel da comunicato stampa.

## 8. Chiusura: contatto + licenza di riuso

- Includere SEMPRE un blocco di chiusura con (a) **licenza di riuso** dei dati ("dati
  riutilizzabili citando papernest"), (b) **portavoce nominato: Teresa Monaco** (come il
  pezzo whale). L'editor deve avere un contatto pronto = massimo pickup.

## 9. Applicazione per draft

- **Draft 1 (deep-draft)**: sezioni 1-4 + 6-8 + numeri veri. NO grafici. + appendice.
- **Draft 2 (visual-draft)**: + sezione 5 (grafici branded) + gate italian-proofreader. + appendice.
- **Draft 3 (final)**: incorpora feedback, RIMUOVI appendice, gate proofreader finale, deliverable pulito.

## Open items (validare)

1. Grounding live: leggere 1-2 report reali su `papernest.it/report/` ed estrarre lo house
   style effettivo e confrontarlo con queste guidelines (WebFetch fallito per session limit
   2026-06-01 — TODO al prossimo run).
