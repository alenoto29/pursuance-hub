# Methods & Papers Brief — Conversion Harness

> Generato 2026-06-27 con la logica `papers-references`: harvest paper recenti (free
> API/web) → consultant brief di metodi **feasible**, mappati alle tensioni di design
> già note (vedi `STATUS.html` §04). Niente numeri inventati: ogni claim cita la fonte.
> Due thread: **A** = migliorare l'harness, **B** = "modello papernest" piccolo locale
> (progetto Lipari).

---

## TL;DR (i 5 colpi che contano)

1. **Text-first è l'anello debole, non la scelta sicura.** Su fatture/bollette il parsing
   nativo a immagine batte la conversione testo (Docling) di **+11pp clean, +28pp scansioni,
   +40pp scontrini**. I campi alfanumerici (IBAN → nel nostro caso POD/PDR/codice cliente)
   sono i peggiori anche per i modelli buoni. → La pipeline `text-first → OCR fallback`
   regge, ma il "fallback" deve essere un **VLM vero**, e il confidence-gate deve beccare
   il caso "PDF pulito ma POD/numero sbagliato".
2. **Confidence honest = cross-validation aritmetica (gratis) + self-consistency (path LLM).**
   Risolve la tensione #2 (gate 0.90 OCR-shaped su path testo binario).
3. **"Modello papernest" piccolo è fattibile e misurabile.** SmolVLM gira in **<1 GB–5 GB
   VRAM** su laptop; SmolDocling 256M fa doc→struttura. Distillazione: teacher grande →
   student 1–8B, e lo **student batte il teacher sul dominio** (89,1% vs 76,1%). Progetto
   Lipari perfetto.
4. **Ranking: uplift modeling, non "chi converte".** Ottimizza *chi viene mosso dall'offerta*
   (incrementale). L'energy retail è il caso-scuola dell'uplift. Lega diretto alla metrica TR.
5. **"Exponential" = data flywheel + hybrid router.** Ogni bolletta etichettata migliora il
   modello piccolo → costo scende → etichetti di più. Router cheap-testo / costoso-VLM fa
   scalare il costo sub-lineare.

---

## Thread A — Migliorare l'harness

### A1. Estrazione: text-first vs vision (decisione ADR da rivedere)

**Fonte:** *Multi-Modal Vision vs. Text-Based Parsing: Benchmarking LLM Strategies for
Invoice Processing* — arXiv:2509.04469 (2025).

Numeri (accuracy estrazione campi):

| Dataset | Vision nativo | Testo (Docling) | Gap |
|---|---|---|---|
| Scontrini scansionati | 87,46% | 47,00% | **−40,5pp** |
| Fatture clean (digital-born) | 96,50% | 85,14% | **−11,4pp** |
| Fatture scansionate | 92,71% | 63,94% | **−28,8pp** |

Altri due fatti chiave:
- **IBAN = campo peggiore** per tutti (0↔O, U confusi). Mappa diretto sui nostri
  `supply_code_pod` / `supply_code_pdr` / codici cliente: anche un PDF pulito può dare
  un POD sbagliato in silenzio.
- **gemma-3-4b-it crolla al 45,69%** su fatture clean → esiste una **soglia di capacità**
  per il vision. Sotto un certo size il VLM non estrae. (Rilevante per quanto piccolo
  possiamo andare nel Thread B.)

**Implicazioni per noi:**
- Confermato: le nostre bolletta E.ON/Plenitude *text-extractable* → text-first va bene
  (siamo nel caso "digital-born clean", gap solo ~11pp e recuperabile con regex+validazione).
- `bolletta-luce-fac-simile.pdf` (solo `INTERNAL`) e qualsiasi **foto/scansione** → text-first
  perde 28–40pp. Il fallback NON può essere "OCR + stesso parser": dev'essere **VLM**.
- Il gate deve trattare i campi alfanumerici (POD/PDR) come **alto-rischio sempre**, anche
  con confidence overall alta → check checksum/lunghezza (POD = `IT` + 14 char; PDR = 14 cifre).

**Analisi feasible:**
- A1.1 — Router a 2 stadi: `pdftotext` → se testo > soglia E cross-check passano → path testo;
  altrimenti → VLM. Misura % che cade su ogni ramo sulle fixture reali.
- A1.2 — Validatore deterministico campi codice: regex POD/PDR + lunghezza + (se possibile)
  check di formato. Marca `low_confidence` indipendente dall'overall.

### A2. Confidence honest (tensione #2)

**Fonti:** uncertainty/calibration LLM 2025 — *CoCoA* (likelihood + agreement),
arXiv:2510.20460 (systematic eval: token-level / verbalized / semantic-consistency),
conformal prediction per intervalli calibrati (arXiv:2509.18658).

Due meccanismi, uno per path:

- **Path testo (deterministico):** confidence = **cross-validation aritmetica**, gratis e
  auditabile:
  - `commodity + rete + oneri + imposte ≈ bill_total` (entro X%)
  - `period_kwh / giorni × 365 ≈ annual_kwh` (coerenza consumo)
  - range-sanity per campo (es. annual_kwh domestico 1.000–6.000)
  - campo trovato da regex **e** dentro range → high; trovato ma fuori range → flag.
- **Path LLM/VLM:** **self-consistency** = campiona N estrazioni, agreement per-campo =
  confidence; poi **conformal prediction** per calibrare la soglia 0,90 in modo onesto
  (copertura garantita). Riusiamo il know-how CQR già in `pun-forecast`.

**Analisi feasible:**
- A2.1 — Implementare i 3 check aritmetici come funzione pura → produce `field_confidence`
  + `overall` derivato (no numero finto).
- A2.2 — Calibrare la soglia con conformal su un set di bolletta etichettate (anche 30–50),
  invece di hardcodare 0,90.

### A3. Ranking & savings (tensione #1, HIGH)

**Fonti:** *Stay or Switch: Competitive Online Algorithms for Energy Plan Selection*
(arXiv:1905.07145); rassegna tariff-optimization. Conferma: il risparmio va calcolato sul
**profilo di consumo reale dell'utente**, non su un costo-scenario fisso del catalogo.

→ Fix: catalogo tiene **prezzi unitari** (€/kWh, €/Smc, quota fissa), costo partner =
`kwh×prezzo + fixed_fee` sul consumo reale. (Già nel mirino in STATUS §04 #1.)

### A4. Conversione: uplift modeling (lega a TR>10%)

**Fonti:** *Robust Uplift Modeling for Real-time Marketing* (arXiv:2502.15697);
*Incremental Profit per Conversion* (arXiv:2306.13759); CMR 2025 "Five Lessons". Energy
retail = caso-scuola dell'uplift.

Idea: non ottimizzare "chi converte" ma **chi viene mosso** dall'offerta/copy. Quale
ordinamento offerte / quale pain-point mostrato genera lo switch incrementale. Misurabile
con A/B + uplift (LightGBM uplift, già abbiamo LightGBM in `pun-forecast`).

**Feasible (post-MVP, serve traffico):** loggare variante mostrata + esito → uplift model
sul copy/ordinamento. Non MVP, ma è la leva vera sulla success metric.

---

## Thread B — "Modello papernest" piccolo locale (progetto Lipari)

Tesi: un **VLM piccolo specializzato** che fa l'intero core estrazione bolletta IT in
locale, gratis, veloce, on-device. Non un LLM generalista: un modello-strumento distillato
sul nostro dominio.

### B1. Quanto piccolo si può andare

**Fonte:** *SmolVLM: Redefining small and efficient multimodal models* — arXiv:2504.05299.

| Modello | Params | VRAM inference | DocVQA | OCRBench |
|---|---|---|---|---|
| SmolVLM-256M | 93M vis + 135M LM | **< 1 GB** | — | 52,6% |
| SmolVLM-500M | 93M + 360M | 1,2 GB | 70,5% | — |
| SmolVLM-2.2B | 400M + 1,7B | 4,9 GB | **80,0%** | 72,9% |

- **SmolDocling 256M** (variante DocTags) = doc→struttura end-to-end, ultra-compatto.
- Gira su laptop / Colab free. Il 2.2B è il "sweet spot" qualità/peso per estrazione campi.
- Ricorda A1: sotto soglia il vision crolla (gemma-4b 45%) → **non andare a 256M per
  estrazione critica**; 2.2B (o Qwen2.5-VL-3B) è il floor ragionevole.

### B2. Come costruirlo: distillazione (la ricetta)

**Fonte:** *Synthetic data distillation enables extraction of clinical information at
scale* — npj Digital Medicine 2025 (PMC12065832).

Ricetta riproducibile sul nostro dominio:
1. **Teacher grande** (loro: Llama-3.1-70B; noi: Opus/Sonnet o Qwen2.5-VL-72B) genera
   coppie Q/A struttura + source text + difficulty da N documenti (loro: 10k discharge
   summary → **634k coppie**).
2. **Filtra per difficoltà** (loro: 25k più difficili).
3. **Fine-tune student** piccolo via **QLoRA** (loro: Llama 1B/3B/8B).
4. Valuta su dati reali held-out.

**Risultato chiave:** lo student 8B **batte il teacher 70B** sul dominio:
**89,1% vs 76,1%** (synthetic), **93,5% vs 88,7%** (criteri reali). Specializzazione >
size grezzo.

**Traduzione papernest:**
- Teacher = Opus/Sonnet (+ VLM grande) etichetta bolletta IT reali/sintetiche → schema
  `bill_input.json`.
- Student = SmolVLM-2.2B / Qwen2.5-VL-3B fine-tuned QLoRA su bolletta IT.
- Output = modello on-device, €0 a runtime, privacy (PDF non esce dal backend), veloce.
- **= il "modello papernest".** Misurabile: accuracy per-campo vs teacher, su fixture
  reali.

Conferma costo/velocità (TensorZero 2025): distillazione con data-curation →
inference **5–30× più economica, 4× più veloce**, spesso battendo il modello grande.

### B3. Perché è un buon progetto Lipari

- **Piccolo, completo, locale, misurabile**: scope finito (bolletta IT luce/gas), pipeline
  vera ML (label → distill → eval), gira su un laptop.
- Tocca tutto lo stack "complex": VLM, QLoRA, dataset sintetico, calibrazione confidence
  (A2), valutazione onesta (held-out, conformal). Stessa filosofia honest-backtest di
  `pun-forecast`.
- Deliverable tangibile: `bolletta.pdf → bill_input.json` in locale, + report accuracy.

### B4. "Exponential" — i loop che compongono

- **Data flywheel:** ogni bolletta processata in prod → (con consenso) nuovo esempio di
  training → modello migliora → confidence sale → meno fallback → più lead → più bolletta.
- **Hybrid router (A1.1):** ~70% PDF clean sul path cheap testo, ~30% hard sul VLM →
  costo cresce sub-lineare col volume.
- **Distill-down ricorrente:** rilancia la distillazione quando il teacher migliora →
  student segue a costo ~0 runtime.

---

## Paper harvested (fonti)

| ID | Titolo | Uso |
|---|---|---|
| arXiv:2509.04469 | Vision vs Text-Based Parsing for Invoice Processing | A1 — text-first vs VLM, numeri |
| arXiv:2510.15727 | Invoice Information Extraction: Methods & Eval | A1 — metodi estrazione |
| arXiv:2504.05299 | SmolVLM: small efficient multimodal | B1 — size/VRAM/scores |
| PMC12065832 (npj Dig Med 2025) | Synthetic data distillation for extraction | B2 — ricetta distillazione |
| arXiv:2510.20460 | Systematic Eval of Uncertainty Estimation in LLMs | A2 — confidence |
| arXiv:2509.18658 | Uncertainty via Conformal Prediction | A2 — calibrazione soglia |
| arXiv:2502.15697 | Robust Uplift Modeling for Real-time Marketing | A4 — conversione |
| arXiv:1905.07145 | Stay or Switch: Online Energy Plan Selection | A3 — savings/switching |
| arXiv:2411.09944 | SlimLM: on-device document assistance | B — on-device baseline |
| TensorZero 2025 (blog) | Distillation w/ Programmatic Data Curation | B2 — costo 5–30× |

> Nota metodo: numeri presi da abstract/tabelle dei paper via web fetch. Prima di citarli
> in materiale esterno, ri-verificare sul PDF sorgente (alcuni sono preprint).
