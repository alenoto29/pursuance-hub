 # Handoff — Detection deterministica AI + grammatica per papernest-italian-final-check

**Data**: 2026-06-11
**Autori**: Alessandro + Claude (sessione di pianificazione)
**Stato**: SOLO PIANO — nessun codice ancora scritto
**Obiettivo del documento**: passare a un collega tutto il contesto per continuare il processo senza perdere informazioni.

---

## 1. Obiettivo del progetto

Rendere il più deterministica possibile, dentro la skill `papernest-italian-final-check`:

1. **AI detection**: rilevamento di costrutti AI nei vari H2 di ogni pagina (score per sezione, non per pagina);
2. **Grammar check di base** a creatività = 0: accenti, apostrofi, spaziatura, punteggiatura meccanica.

Approccio: aggiungere al repo **script Python deterministici con parametri ben chiarificati** (config esterna, soglie esplicite), riducendo la parte lasciata al giudizio dell'LLM.

Processo concordato end-to-end:

```
analisi dati → stabilire parametri → stabilire calcolo scoring AI detection → evals → fine-tuning della skill → skill funzionante con reporting costante man mano che va testata
```

---

## 2. Provenienza e posizione del repo

- Sorgente: https://github.com/teresa-monaco/papernest-seo-toolkit/tree/main/skills/papernest-italian-final-check
- Copiato (sparse checkout) in: `work/seo/skills/papernest-italian-final-check/`
- NON ancora registrato in `personal/skills/ROUTING.md` (da fare se si vuole invocabile per nome).

Struttura:

```
SKILL.md                    → spec skill (Intent, Gotchas, 24 Runtime Rules, Workflow, Output, 16 QA Gates)
ADAPTERS.md                 → adapter multi-AI
agents/openai.yaml, claude/CLAUDE.md, codex/SKILL.md, antigravity/AGENTS.md
scripts/
  extract_html_text.py      → estrazione testo visibile + metriche QA (613 righe) — UNICO script di analisi
  extract_gold_examples.py  → sample dal workbook Gold (richiede openpyxl)
references/
  review-core.md            → procedura canonica, scala giudizi, gate approvazione
  final-review-pipeline.md  → pipeline operativa estesa (417 righe)
  papernest-editorial-guidelines.md → regole MUST (R001-R028) + SHOULD + pattern correzione C001-C016
  final-proofreading-checklist.md   → accenti/apostrofi/grammatica/punteggiatura + severità
  italian-patterns.md       → benchmark quantitativi dal corpus Paisà (387.593 testi web IT)
  spam-ai-detection.md      → red flags H1/H2, frasi AI, segnali strutturali, soglie scoring
  human-writing-guidelines.md → naturalezza, 5 controlli, pattern da correggere
  papernest-voice.md        → tono
  html-visible-text.md      → cosa è testo visibile
  caveman-token-policy.md   → risparmio token
  italian-exemplars.md      → calibrazione ritmo (1208 righe, aprire raramente)
  papernest-gold-italian-examples.xlsx → benchmark umano papernest (sheet: gold_examples, numero_verde_examples, numero_verde_chunks)
```

---

## 3. Stato attuale — cosa fa già `extract_html_text.py` (e dove è debole)

Lo script fa già parte del lavoro deterministico, ma debole:

| Componente | Stato | Problema |
|---|---|---|
| `ACCENT_RULES` (righe 33-53) | whitelist hardcoded di **19 parole** (perche→perché, puo→può, ecc.) | Recall pessimo: mancano `verita`, `citta`, `e'` come accento, `un pò`, migliaia di -tà/-ché |
| `AI_PHRASES` (righe 55-68) | 12 frasi hardcoded | **Diverge già da `spam-ai-detection.md`**: nella reference ci sono in più "in un mondo sempre più...", "non è un segreto che", "gli esperti consigliano", "secondo recenti studi", "come confermano i dati", "è ampiamente riconosciuto che", pattern "Innanzitutto…In secondo luogo…Infine", "Da un lato…Dall'altro", synonym cycling. Due fonti di verità = drift |
| Registro formale | regex `Lei/Sua/Voi/...` | ok |
| Frasi lunghe | flag > 38 parole | ok ma soglia hardcoded |
| `qual'è` | check presente | ok |
| Report `--compact` (righe 530-556) | mappa finding su sezioni H2 via line range, calcola parole/frasi/frasi-lunghe/finding-count per H2 | **Niente score per H2** |
| Soglie scoring AI (0-1 clean / 2-3 yellow / 4+ red) | vivono SOLO in `spam-ai-detection.md` § How to score | Le applica l'LLM a mano, non lo script |
| Benchmark Paisà (bucket frasi, connettori, punteggiatura/100 parole, starters >30%) | vivono SOLO in `italian-patterns.md` | Mai calcolati dallo script |

**Conclusione**: tutto il margine di determinismo sta nel portare in codice le regole quantitative già scritte nelle references.

---

## 4. Piano per priorità (concordato, da implementare)

### P0 — Refactor sezionatore H2 + output JSON per-H2 (fondamenta)

Tutto il resto si appoggia qui.

- Estrarre da `extract_html_text.py` un modulo `sections.py` che produce per ogni sezione: `{h2_title, line_range, paragraphs[], sentences[], words}`. Intro = sezione 0 (da H1 al primo H2, logica già presente nel compact report).
- Output `--json` con un blocco per H2.
- Parametro `--min-words` per ignorare sezioni stub.

### P1 — `ai_score.py`: score AI deterministico per H2

Calcolo per sezione, segnali con peso. **Tutti i parametri in `config.yaml`**: lexicon path, soglie, pesi.

Segnali (9):

1. **Lexicon esternalizzato** `references/ai_phrases.json`: frase → peso. Unica fonte di verità, sincronizzata con `spam-ai-detection.md` (generare una dall'altra, mai mantenere due liste a mano). Match regex word-boundary, count per sezione.
2. **Uniformità lunghezza frasi**: coefficiente di variazione (stdev/media parole per frase). CV < soglia (proposta iniziale 0.35, da calibrare) = segnale "uniform sentence length" (già definito nella reference, mai calcolato).
3. **Distanza dai bucket Paisà**: distribuzione short/medium/long/very_long della sezione vs target 27/28/25/19% (somma deviazioni assolute > soglia). Bucket: short ≤12, medium 13-20, long 21-30, very_long 31+ (già nello script).
4. **Sentence starters**: prima parola ripetuta in > 30% delle frasi della sezione (soglia da italian-patterns.md riga 86).
5. **Connettore ripetuto**: stesso connettore ≥ 3 volte nella stessa sezione.
6. **Uniformità paragrafi**: stdev frasi/paragrafo ~ 0 (es. tutti 3-4 frasi) = segnale "paragraph uniformity".
7. **Densità specificità**: (numeri + date + sigle tipo ARERA/kWh/€/PUN/PSV) per 100 parole sotto soglia = "missing specificity".
8. **Synonym cycling**: set predefiniti (es. `risparmiare/economizzare/ridurre i costi/contenere le spese`) — ≥3 membri dello stesso set nella stessa sezione.
9. **Transizioni rigide**: regex `Innanzitutto.*In secondo luogo.*Infine`, `Da un lato.*Dall'altro` ripetuto.

Output:

- `signals_count` per sezione → bucket `clean` (0-1) / `yellow` (2-3) / `red` (4+), **soglie identiche alla reference** spam-ai-detection.md;
- **evidenza per ogni segnale** (frase esatta + riga) così LLM/umano verifica senza rifare il lavoro.

### P2 — `grammar_check.py`: grammatica base creatività = 0

Tre tier per affidabilità decrescente:

**Tier 1 — deterministico puro (quasi zero falsi positivi):**
- `e'` / `E'` come accento (apostrofo al posto di è);
- `un pò`, `qual'è` e varianti (`qual'era`), `fà`, `stà`, `sò`, `dò`;
- spazio prima di `,.;:?!`, doppi spazi, spazio mancante dopo punteggiatura forte;
- maiuscola dopo `:` (regola R002 delle editorial guidelines) con whitelist eccezioni (sigle = token all-caps, nomi propri in lista);
- punti esclamativi > 1 ogni 200 parole (soglia da proofreading checklist).

**Tier 2 — dizionario:**
- Sostituire le 19 parole hardcoded con approccio **hunspell `it_IT`**: token NON in dizionario ma valido se accentato → suggerisci accento (`perche→perché`, `verita→verità`, `citta→città`). Copre migliaia di casi, sempre deterministico.
- Parametri: path dizionario, lista ignore (brand, sigle: papernest, ARERA, PUN, PSV, POD, PDR, kWh, Smc, CCV, IVA — lista già in final-proofreading-checklist.md).

**Tier 3 — opzionale, valutare DOPO aver misurato i buchi dei tier 1-2:**
- `language-tool-python`: LanguageTool ha centinaia di regole italiane (concordanze, preposizioni), deterministico, ma dipendenza Java pesante;
- alternativa: spaCy `it_core_news_sm` per concordanze soggetto-verbo (deterministico dato il modello, ma il modello può sbagliare POS).
- Decisione presa: **partire senza**, aggiungere solo se serve dopo misurazione.

### P3 — Integrazione nel gate della skill

- Exit code semantici: `0` clean, `1` yellow, `2` red + JSON findings.
- QA Gates 9 (accenti/grammatica) e 12 (anti AI/spam) di SKILL.md diventano **verificati da script**, non da giudizio LLM.
- Regression post-riscrittura: rilanciare entrambi gli script su `.italian-final.html` → gate fallisce se findings deterministici nuovi o non diminuiti. (Oggi lo step 14 del workflow dice solo "riesegui estrazione e confronta" — diventerebbe misurabile.)

### P4 — Aggiornare Runtime Rules / references

- SKILL.md regola 13 ("apri spam-ai-detection quando media parole/frase > 28...") diventa: "apri quando `ai_score.py` segna yellow/red".
- Trigger delle reference attivati da numeri prodotti dagli script, non da impressione dell'LLM.

---

## 5. LA COSA PIÙ IMPORTANTE (rischio principale del progetto)

**Calibrazione su ground truth. Deterministico ≠ corretto.**

Uno script dà sempre lo stesso output, ma soglie e lexicon sono ipotesi: nessuno ha misurato quanti **falsi positivi** producono su testo umano buono. La reference stessa avverte: *"una frase pulita non è automaticamente AI"* — "al fine di", "in questo contesto", "per quanto riguarda" sono italiano normale; contarle meccanicamente flagga testo umano di qualità.

**Se lo score grida "red" su pagine Gold, il team smette di fidarsi dello script e tutto il lavoro è sprecato.**

Serve un **eval set etichettato PRIMA di fissare le soglie**:

- classe "umano buono" → seme già in casa: `papernest-gold-italian-examples.xlsx` + pagine live approvate;
- classe "AI/da correggere" → draft pre-revisione + output LLM grezzi (generabili a volontà);
- misurare precision/recall dello score per sezione, regolare pesi/soglie sui dati;
- tenere l'eval come test pytest: ogni modifica al lexicon ri-passa il set.

Rischi collegati (confermati dalla letteratura, vedi § 6):

- il lexicon di frasi AI **invecchia**: i modelli cambiano tic a ogni generazione → i segnali strutturali (CV frasi, starters, specificità) durano di più: pesarli di più delle frasi;
- Goodhart: chi scrive (umano o LLM riscrittore) ottimizzerà contro la lista → la derivazione automatica del lexicon (§ 6 punto 3) è la difesa;
- i detector a costrutti fissi si aggirano facilmente (paper "Stress-testing MGT Detection", ACL Findings 2025).

---

## 6. Dataset e risorse trovate (ricerca 2026-06-11)

**Verdetto onesto: NON esiste un dataset pubblico pronto "costrutti AI fissi in italiano editoriale".** Italiano assente da MULTITuDE, M4GT-Bench (SemEval 2024 task 8), RAID. Quello che esiste va combinato.

### 6.1 Classe AI vs umano in italiano

| Risorsa | Cosa | Uso | Link |
|---|---|---|---|
| **MultiSocial** (KInIT, ACL 2025) | 472k testi, 22 lingue **incluso italiano**, ~58k umani + 7 LLM, 5 piattaforme social | Unico dataset etichettato human/MGT con subset italiano scaricabile. Caveat: dominio social media, non editoriale — buono per derivare segnali strutturali, NON per soglie finali | https://zenodo.org/records/13846152 + https://github.com/kinit-sk/multisocial + https://arxiv.org/abs/2406.12549 |
| **AI News Content Farms — Case Study in Italian** | 40k articoli news italiani + generazioni Llama fine-tuned; studio detection in italiano | Paper più vicino al dominio (news/editoriale IT). **Verificare release dati nel repo del paper** — abstract non dichiara link | https://arxiv.org/pdf/2406.12128 |
| **LID-XSUM** (ItaliaNLP / CNR Pisa) | MGT stile-shiftato via DPO per ingannare detector | **Solo inglese** → escluso come dati; il paper è riferimento metodologico. Gruppo CNR Pisa (Miaschi, Ciaccio, Dell'Orletta, Papucci, Pedrotti, Puccetti, Esuli) = quello da seguire per l'italiano | https://huggingface.co/datasets/andreapdr/LID-XSUM + https://arxiv.org/pdf/2505.24523 |
| MULTITuDE | 74k testi, 11 lingue | **Italiano NON incluso** — scartato | https://aclanthology.org/2023.emnlp-main.616/ |
| M4GT-Bench / SemEval-2024 Task 8 | multilingua | Italiano non confermato nelle 9 lingue — scartato | https://arxiv.org/abs/2404.14183 |

### 6.2 Baseline "umano buono"

- **Paisà** — 387.593 testi web italiani; già fonte dei benchmark in `italian-patterns.md`. **Scaricarlo e ricalcolare i benchmark sul dominio energia** invece di fidarsi dei numeri ereditati (bucket 27/28/25/19%, connettori, punteggiatura/100 parole).
- **Gold workbook** (`references/papernest-gold-italian-examples.xlsx`) — classe umano domain-perfect, già nel repo.

### 6.3 Fonti per il lexicon di costrutti fissi (`ai_phrases.json`)

Nessun CSV pronto in italiano: il lexicon va **assemblato** da:

1. `references/spam-ai-detection.md` (seed iniziale — richiesta esplicita: tutte le formule lì presenti DEVONO essere comprese nel dataset/lexicon);
2. **Wikipedia Project AI Cleanup** — "Signs of AI writing": https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (fonte curata più grande); riassunti italiani con esempi IT: https://www.libero.it/tecnologia/come-riconoscere-i-testi-scritti-dall-ai-secondo-wikipedia-108687 e https://www.ilpost.it/2026/03/30/scoprire-chi-scrive-con-chatgpt/
3. Liste frasi italiane: https://www.navigaweb.net/2025/10/frasi-e-pattern-riconoscibili-nei-testi.html ("va notato che", "merita attenzione", abuso del trattino lungo —), https://undetectable.ai/blog/gpt-phrases/, https://www.mysocialweb.it/riconoscere-testo-scritto-chatgpt/
4. **Metodo accademico replicabile (punto forte)**: "Why Does ChatGPT 'Delve' So Much?" (COLING 2025, https://aclanthology.org/2025.coling-main.426/) + "Excess vocabulary" (Science Advances, https://www.science.org/doi/10.1126/sciadv.adt3813). Il lexicon non si copia, si **deriva**: frequenza parola/frase nel corpus AI ÷ frequenza in Paisà/Gold → ratio sopra soglia = costrutto AI. Deterministico, misurabile, **rigenerabile quando i modelli cambiano** (difesa contro lexicon stale).

### 6.4 Il pezzo da costruire in casa (nessun dataset pubblico lo copre)

**Corpus AI domain-matched**: prendere brief/H2 delle pagine Gold → generare con 3-4 LLM (GPT, Claude, Gemini, DeepSeek già in pipeline aziendale) → coppie `(umano Gold, AI)` sullo **stesso topic energia**. Costo quasi zero. È l'unico modo per avere eval set nel dominio papernest. MultiSocial e content-farm = sanity check esterno out-of-domain, non fonte primaria.

---

## 7. Mappa dataset → stadi pipeline

```
1. ANALISI DATI            → MultiSocial-IT + Paisà + Gold workbook + corpus auto-generato (§6.4)
2. STABILIRE PARAMETRI     → metodo excess-vocabulary su (corpus AI vs Paisà/Gold):
                             lexicon pesato derivato dai dati; spam-ai-detection.md = seed,
                             poi confermato/pesato empiricamente
3. CALCOLO SCORING         → 9 segnali P1, pesi fittati sulle coppie etichettate,
                             bucket clean/yellow/red con evidenza per segnale
4. EVALS                   → split held-out delle coppie + MultiSocial-IT come test out-of-domain;
                             metrica: precision/recall per sezione H2
5. FINE-TUNING SKILL       → soglie in config.yaml, eval set come test pytest,
                             aggiornamento Runtime Rules (P4)
6. REPORTING COSTANTE      → ogni run produce JSON findings; accumulare
                             (verdetto script, verdetto umano) dalle revisioni reali
                             → il log diventa il dataset di ricalibrazione continua
```

---

## 8. Prossimi passi operativi (ordine consigliato)

1. [ ] Scaricare MultiSocial da Zenodo, estrarre subset italiano; verificare disponibilità dati del paper content-farms (arXiv 2406.12128).
2. [ ] Scaricare Paisà; estrarre testi Gold dal workbook.
3. [ ] Generare corpus AI domain-matched (§ 6.4) con più LLM.
4. [ ] Analisi excess-vocabulary → derivare `ai_phrases.json` pesato (seed: spam-ai-detection.md, tutte le formule incluse).
5. [ ] Implementare P0 (sezionatore H2 + JSON).
6. [ ] Implementare P1 (`ai_score.py`) con soglie provvisorie da reference.
7. [ ] Implementare P2 tier 1-2 (`grammar_check.py` + hunspell it_IT).
8. [ ] Costruire eval set etichettato + pytest; misurare precision/recall; calibrare pesi/soglie (§ 5 — NON saltare).
9. [ ] P3: integrazione gate skill (exit codes, regression post-riscrittura).
10. [ ] P4: aggiornare SKILL.md Runtime Rules e references.
11. [ ] Registrare la skill in `personal/skills/ROUTING.md` (se va invocabile nel hub).
12. [ ] Valutare tier 3 grammatica (LanguageTool/spaCy) SOLO dopo aver misurato i buchi dei tier 1-2.

Opzione discussa: formalizzare il tutto come OpenSpec change (`propose → apply → archive`) prima di scrivere codice.

---

## 9. Vincoli e note di contesto

- La skill è **solo forma linguistica**: mai cambiare fatti, prezzi, date, link, CTA, shortcode, struttura HTML, intent SEO (confine in review-core.md § Confine).
- Workflow a 2 fasi con gate umano: analisi preliminare → STOP → approvazione → riscrittura. Gli script si inseriscono nella fase di analisi e nella verifica post.
- Scala giudizi: pagina/H2 = Ottima/Buona/Ok/Da migliorare/Da cambiare; verdetti = Pubblicabile/Pubblicabile con attenzione/Da rivedere. Severità: critico/medio/minore (definizioni in review-core.md).
- Python 3.9+ (macchina attuale 3.14.3); macOS → preferire venv (`pip install` globale richiede `--break-system-packages`). `extract_gold_examples.py` richiede `openpyxl`.
- Convenzioni hub: parametri in `config.yaml` (non .env per non-segreti), commit `add|update|fix|refactor|remove|docs: descrizione` in inglese, niente `.tmp/` committata.
