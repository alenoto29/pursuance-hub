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
- Numeri troppo assoluti senza range → usa "può arrivare fino a", "può pesare", "può oscillare": suona meno modellistico e più reale.
- H2 metodologici nel corpo ("il delta dipende dall'intensità d'uso") → titoli data-driven o con numero ("Da -292 € a +820 €: non è il mare, è come si usa la casa").
- H1 senza "bolletta/energia" esplicito → l'editor che scorre titoli deve capire subito l'argomento.

**Human hook obbligatorio:**
- Ogni report deve avere almeno un gancio facile da raccontare: quante notti servono per coprire l'energia, quanto pesa un mese di agosto, cosa significa per un host trattare la casa come un mini-business stagionale.
- Il gancio va messo in evidenza (standfirst o primo paragrafo di sezione), non sepolto nel corpo.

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

## 9. Applicazione per stage (pipeline redesign 2026-06-05)

- **writer**: produce corpo testo (sezioni 1-4 + 6 + "Perché" + metodologia stub). Placeholder {chiave} risolti da numbers.json.
- **grapher**: produce PNG per sezione 5 (signature chart + secondari). Dati da numbers.json.
- **compose-and-review passo 1**: assembla tutto, aggiunge §8 chiusura, gate riconciliazione.
- **compose-and-review passo 2 (finalize)**: applica feedback, gate italian-proofreader, report-final.docx pulito (no scaffolding).

## 10. House style reale — pattern estratti dai report pubblicati

> Grounding su 4 report reali (`papernest.it/report/`, fetch 2026-06-05):
> "Riscaldamento: quanto pesa un grado in più" · "Quando la guerra muove i prezzi" ·
> "Superbonus +400%" · "Earth Day 2026: Spagna 3× meno cara dell'Italia"

### H1 — formula titolo

Quattro pattern ricorrenti (uno per report, non misto):

| Pattern | Esempio |
|---|---|
| `[concetto]: [domanda con numero implicito]` | "Riscaldamento: quanto pesa in bolletta un solo grado in più?" |
| `[numero headline] [contesto]: [domanda]` | "+400% di Domande: il Superbonus ha cambiato l'Italia?" |
| `[evento/data]: [claim comparativo con numero]` | "Earth Day 2026: perché la Spagna paga l'elettricità fino a 3 volte meno dell'Italia" |
| `[metafora narrativa]: [sottotitolo numerico]` | "Quando la guerra muove i prezzi: sette eventi, cinque anni e un mercato energetico sotto pressione" |

**Regola**: il numero o il claim principale appare SEMPRE nel titolo (non nel corpo). Il lettore editor deve capire subito cosa gli stai dando.

### Standfirst

Presente in ~50% dei report. Quando c'è: **una frase sola, con il numero specifico dentro**.

> "Lo shock geopolitico non è solo un titolo di giornale: è un impulso che sposta le medie di PUN e PSV di **oltre il 20%**."

Se assente: il lede assorbe la funzione. Non obbligatorio, ma fortifica il pickup.

### Lede (primo paragrafo)

Due stili alternativi osservati:

**A — Scene-setting + twist:**
"Durante l'inverno, alzare il termostato anche di un solo grado può sembrare una scelta marginale. *In realtà*, quando questa impostazione viene mantenuta per settimane o mesi, l'effetto sui consumi energetici e sulla bolletta diventa tutt'altro che trascurabile."

**B — Claim diretto up-front:**
"L'aggravarsi delle tensioni militari internazionali non è mai un evento isolato: è un terremoto che viaggia lungo i mercati energetici globali fino ad arrivare alla nostra rete nazionale."

Regola: frasi brevi, niente gergo, niente numeri esatti nel lede (quelli vengono nei bullets). Il lede crea la tensione, i bullets la sciolgono.

### Struttura H2 — schema ricorrente

```
H2[1]: "I dati chiave da sapere"          ← bullets quotabili (5-7 numeri)
H2[2..N]: [analisi specifica / scenario]  ← una per analisi, titolo = messaggio
H2[N+1]: "Perché [fenomeno]?" / "Conclusioni"   ← sintesi del pattern
H2[last-1]: "Come è stato realizzato questo studio di Papernest?"  ← metodologia
H2[last]: "Chi è Papernest"               ← company bio
```

Variante breve (report più snelli): H2[1] thematico diretto, no bullets separati, metodologia inline.

### Sezione "I dati chiave da sapere" — formato bullets

Ogni bullet = `[metrica o claim] can [numero specifico] [unità/contesto]`. Auto-esplicativi, zero subordinate:

```
- Ogni grado in meno può ridurre i consumi mediamente tra il 6% e il 10%
- In una casa vecchia, un solo grado in più può superare i 100 euro di costo extra in un inverno
- A parità di temperatura, una casa poco isolata può costare fino a 2 o 3 volte più di una casa efficiente
```

**5-7 bullets massimo.** Ognuno deve essere quotabile standalone da un giornalista nel suo articolo.

### Chiusura — elementi fissi

1. **Download PDF** ("Scarica il PDF del report") — obbligatorio
2. **Link coverage esistente** (se il report è già uscito da qualche parte) — opzionale
3. **Autore con titolo** (es. Chief Marketing Officer) o **portavoce Teresa Monaco** (per outreach) — obbligatorio
4. **"Chi è Papernest"** box aziendale breve — obbligatorio
5. **Licenza riuso** ("dati riutilizzabili citando papernest") — obbligatorio (può stare nel box Teresa Monaco)

### Grafici — cosa fanno i report reali

- Report senza bullets usano grafici come sostituto della sezione numeri chiave
- Ogni grafico = un messaggio nel titolo (non "Figura 1" o "Andamento prezzi")
- Screenshot/immagini in body, non solo nel PDF
- Fonte in footer del grafico visibile sulla pagina

### Cosa NON fanno i report reali (errori da evitare)

- Non usano emoji nel corpo (Superbonus era un'eccezione, stile più vecchio)
- Non hanno tabelle grezze in corpo testo (i dati grezzi stanno nel PDF/docx)
- Non ripetono lo stesso numero in H1 + lede + bullets (distribuiscono i numeri nelle sezioni)
- La metodologia è sempre nell'ultima H2, mai inline nel corpo principale
