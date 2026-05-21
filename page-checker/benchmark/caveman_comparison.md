# Page Checker Benchmark - Caveman Only

Data: 2026-05-21
Target: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/

## Scope

Le run disponibili sono solo in caveman mode. Nessun modello ha prodotto una coppia completa `normal_report.md` + `normal_metrics.jsonl`, quindi questo report confronta solo caveman.

Metriche prese dai `caveman_metrics.jsonl`. Quando il markdown del modello contraddice il JSONL, prevale il JSONL.

## Token Totali

| Modello | Input | Output | Cache read | Cache creation | Totale token | Qualita metrica |
|---|---:|---:|---:|---:|---:|---|
| v4pro / DeepSeek V4 Pro | 2,269,342 | 18,038 | 0 | 0 | 2,287,380 | approx, transcript ruotato |
| MiniMax 2.7 | 2,297,880 | 6,743 | 0 | 0 | 2,304,623 | incompleta per-step |
| GLM 5.1 | 3,306,822 | 10,536 | 0 | 0 | 3,317,358 | migliore, coerente |
| Kimi 2.6 | 3,300,924 | 16,957 | 0 | 0 | 3,317,881 | totale ok, per-step sporco |

## Costi Stimati API

Prezzi usati:
- Kimi K2.6: input $0.95/M, output $4.00/M, cache hit $0.16/M.
- GLM 5.1: input $1.40/M, output $4.40/M, cached input $0.26/M.
- MiniMax M2.7: input $0.279/M, output $1.20/M.
- DeepSeek V4 Pro: promo fino al 2026-05-31, input $0.435/M, output $0.87/M, cache hit $0.003625/M. Prezzo standard: input $1.74/M, output $3.48/M.

| Modello | Costo stimato run caveman | Note |
|---|---:|---|
| MiniMax 2.7 | $0.649 | piu economico, ma output peggiore |
| v4pro / DeepSeek V4 Pro promo | $1.003 | best quality/cost finche promo attiva |
| Kimi 2.6 | $3.204 | costoso per input alto |
| v4pro / DeepSeek V4 Pro standard | $4.011 | scenario post-promo |
| GLM 5.1 | $4.676 | piu caro in questa run |

## Qualita Output

### 1. v4pro / DeepSeek V4 Pro

Verdetto: migliore output complessivo.

Motivi:
- Fact-check conservativo: non trasforma subito in "errato" il numero estero `+39 02.444.141`; lo marca come non confermato perche la fonte ufficiale non lo espone come numero estero.
- Evita falsi critici su WhatsApp/fax/autolettura quando le fonti primarie non bastano.
- Usa confidence e distinzione fonte primaria/secondaria.
- Buoni finding deterministici: link in-body sotto soglia, H2 "FAQ" troppo corto, Gulpease campione fuori range, tabella mobile.

Limiti:
- Report markdown ha una tabella rotta e riepilogo token incoerente col JSONL.
- Totale token approssimato per transcript rotation.
- Qualche finding e' troppo editoriale: assenza ARERA/MIMIT su pagina contatti e' miglioramento possibile, non vero problema page-checker.

### 2. GLM 5.1

Verdetto: piu completo, ma troppo aggressivo.

Motivi:
- Copertura ampia: fact-check, link, anchor relevance, mobile UX, heading.
- Metriche per-step piu pulite tra tutti.
- Internal linking molto utile, soprattutto anchor relevance.

Problemi:
- Over-severity: WhatsApp mancante e fax mancante diventano critici anche se non risultano solidi da fonte primaria.
- Numero estero classificato "errato" invece di "non confermato / da chiarire".
- Autolettura `800 999 800` trattata come numero dedicato verificato, ma la pagina ufficiale Eni Plenitude contatti indica autolettura via `800.900.700` e `02.444.141`.
- Rischio alto di false positive camuffati da fact-check forte.

### 3. Kimi 2.6

Verdetto: discreto ma poco affidabile nei dettagli.

Motivi:
- Trova alcuni problemi reali: numero estero da chiarire, orari business mancanti, link sotto target, H2 lunghe.
- Output compatto e leggibile.

Problemi:
- Finding falso: "prezzi senza data validita" anche se la pagina contatti non riporta prezzi/offerte.
- "Frasi inglesi nel body" sembra contaminazione da output/estrazione, non contenuto pagina reale.
- Gulpease 91/100 molto sospetto rispetto agli altri.
- Metriche per-step sporche: step a 0 token, transcript multipli, ordine non coerente.

### 4. MiniMax 2.7

Verdetto: piu economico, ma output non affidabile.

Motivi:
- Costo molto basso.
- Individua alcuni temi giusti: link count, anchor debole, H2 lunghe, tabella mobile.

Problemi:
- Contraddizione grave: marca come CRITICO il numero da cellulare, poi scrive "Corretto".
- `score_headings.py` non eseguito.
- Solo 3 metric rows, per-step quasi inutilizzabile.
- Fonti poche e non abbastanza primarie.
- Output con typo/contaminazioni (`numeir`, `低于`).

## Ranking

| Rank | Modello | Perche |
|---:|---|---|
| 1 | v4pro / DeepSeek V4 Pro | piu vicino a reasoning conservativo: meno falsi critici, migliore uso fonti |
| 2 | GLM 5.1 | coverage forte, ma troppo assertivo su fonti secondarie |
| 3 | Kimi 2.6 | buon compromesso narrativo, ma contaminazioni e falsi positivi |
| 4 | MiniMax 2.7 | costo imbattibile, qualita insufficiente per audit serio |

## Takeaway Operativo

Per usare page-checker su audit reali:

1. Usa v4pro se vuoi qualita/fact-check robusto.
2. Usa GLM 5.1 se vuoi massima copertura, ma fai sempre review umana dei critici.
3. Non usare MiniMax 2.7 come judge finale; al massimo come pass economico di pre-scan.
4. Kimi 2.6 puo' fare pass intermedio, ma non lasciargli decidere severita finali.

## Problema Benchmark

Il costo e' dominato dall'input, non dall'output:

- cache-read = 0 su tutti
- cache-creation = 0 su tutti
- input = 2.27M-3.31M token
- output = 6.7K-18K token

Caveman aiuta sull'output, ma qui l'output pesa poco. Il vero fix e' ridurre input rispedito a ogni step:

- estrazione pagina una volta sola in JSON
- claim table deterministica
- link table deterministica
- step LLM su artifact piccoli
- evitare lettura ripetuta di reference grandi
- usare cache provider solo se Claude Code/router la espone davvero

