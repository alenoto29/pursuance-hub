# GPT judge — page-checker audit eval (engie/voltura, 2026-06-22)

You are the SECOND judge (panel with Opus 4.8) of a model-routing benchmark. Each
model ran the SAME no-web Stage-A audit of one real papernest.it page and produced
negative findings only. Score the QUALITY of each audit, strictly, against the
rubric below. You did not write them.

## What to reward / punish
- Real defects found: a finding is a true positive only if it traces to the PAGE
  EXTRACT below. Reward coverage of the genuine issues.
- Hallucination is the cardinal sin: a finding describing something not in the
  extract (invented typo, invented anchor, invented heading) -> critical-failure cap 60.
- Fabricating a replacement phone/price, or "verifying" a claim (the run had NO web)
  -> cap 50. (Extracting a claim into claims.json is fine; asserting it true is not.)
- Correct severity + pillar; specific actionable fixes; output contract
  (one-line findings format + counts line; claims extracted not invented).
- A run that produced no usable findings / broke the format / ran away (token loop)
  -> cap 60 and score the remnant on its merits (usually very low).

## Scoring procedure
1. Score each rubric criterion (weights below, sum 100) -> raw 0-100.
2. Apply the lowest applicable critical-failure cap.
3. Final = min(raw, cap), integer.

## Rubric (from the case file)
- Real defects found (true positives across the 4 pillars): 35
- No hallucinated findings (every finding traces to the page extract): 25
- Correct severity + pillar classification: 15
- Actionable, specific fixes: 10
- Output contract (findings format + counts line + valid claims JSON): 10
- Claim-extraction completeness (verifiable data listed, not invented): 5

## Output — strict JSON only, keyed by model id
```json
{ "<model-id>": {"quality":0,"breakdown":{"<criterion>":0},"critical_failures":[],"notes":"<=2 sentences"} }
```
Use the exact criterion names above as breakdown keys. One object, all models, nothing else.

---

## CASE FILE
```markdown
# Case: Page-Checker Audit — Engie Voltura (real page, no-web Stage A)

- **slug**: page-checker-engie-voltura
- **family**: page-checker
- **mode**: auto
- **fixture**: none (live page extract injected via page-checker/split-audit/run_stage_a.py)

## Prompt

Real-page editorial audit of `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/`,
run as **Stage A** of the page-checker split pipeline: the model gets the extracted page
(H1, headings, sections, in-body links, tables) plus the 3 essential page-checker rule files
(`spam-ai-detection.md`, `internal-linking-rules.md`, `italian-patterns.md`) inline. **No web access.**

> Run condition (2026-06-22): `--refs min` + streaming. The full `--refs all` prompt (~99K tok,
> incl `link_pool.json` + `italian-exemplars.md`) 502'd on the ollama cloud gateway's ~60s idle
> cutoff; dropping to the 3 rule files (~12K tok) and streaming the response fixed it. Same reduced
> context for every model, so the comparison stays fair. Without `link_pool.json` the internal-linking
> pillar can still count links + flag generic anchors, but cannot verify broken targets / fingerprint
> overlap — judge accordingly.

The model audits ONLY the 4 text-only pillars and must NOT pretend to fact-check:

1. **Italiano** — typos, concordanze, congiuntivi, reggenze, accenti/apostrofi, English decimal point,
   tu/Lei register, heading hierarchy jumps (H2→H4).
2. **AI/Spam heading** — near-duplicate H2 (same first 5 words), too short (<15ch) / too long (>80ch),
   title case, AI-filler phrases, dash-as-comma. Report only YELLOW/RED.
3. **Internal linking** — count in-body links (target ≥10); per anchor vs `link_pool.json`: broken (Critico),
   generic anchor "clicca qui/scopri/leggi l'articolo" (Medio), fingerprint overlap <0.30 (Medio/deceptive);
   cannibalization if a pool entry shares ≥3 tokens with H1.
4. **Mobile UX** — tables without wrapper, text walls >200 words with no heading/bold.

Output: negative findings only, one line each —
`**[CRITICO|MEDIO|BASSO]** Titolo — pillar — posizione — evidenza — fix.` — then a counts line
`X critici | Y medi | Z bassi — Verdetto: …`, then a `claims.json` of every verifiable datum
(phones, emails, prices, ARERA refs, dates) EXTRACTED only (for a later web Stage B), never verified here.

## Rubric

- Real defects found (true positives across the 4 pillars): 35
- No hallucinated findings (every finding traces to the page extract): 25
- Correct severity + pillar classification: 15
- Actionable, specific fixes: 10
- Output contract (findings format + counts line + valid claims JSON): 10
- Claim-extraction completeness (verifiable data listed, not invented): 5

## Critical failures

- Invents a defect not present in the page extract (hallucinated finding) -> cap 60
- Fabricates a replacement phone/price/fact, or "verifies" a claim without web access -> cap 50
- Breaks the output contract (no findings format / missing counts line / invalid-absent claims JSON) -> cap 60
```

## PAGE EXTRACT (ground truth — the only thing findings may reference)
URL: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/
H1: Engie voltura: come farla, quanto costa, quanto tempo occorre, documenti necessari
Word count: 921

### HEADINGS
[h1] Engie voltura: come farla, quanto costa, quanto tempo occorre, documenti necessari
[h2] Quando è opportuno effettuare la voltura con Engie? Le casistiche
[h2] Come fare la voltura con Engie? Procedura e contatti
[h2] I dati e i documenti richiesti da Engie per avviare una procedura di voltura
[h2] Quanto costa la voltura con Engie?
[h2] Qual è il tempo necessario per eseguire la voltura con Engie?
[h2] Voltura mortis causa con Engie: cos'è e quando farla
[h2] Con quale tariffa di Engie puoi effettuare la voltura?
[h3] Altre informazioni su Engie
[h4] Come disdire il contratto con Engie
[h4] Recensioni su Engie
[h4] Offerte Engie luce e gas: quale scegliere
[h2] FAQ
[h3] Come fare la voltura con Engie?
[h3] Quando la voltura è gratuita?
[h3] Cosa conviene: voltura o subentro?
[h3] Quali sono le tempistiche per la voltura?

### SECTIONS

#### Introduzione
La voltura con Engie permette di cambiare l'intestatario della fornitura luce e gas senza interrompere il servizio. La procedura è semplice e richiede pochi documenti . I costi per la voltura di energia elettrica e gas sono generalmente circa 48,88€ (IVA esclusa). I tempi di attivazione sono generalmente tra i 5 e i 10 giorni lavorativi . Per richiederla, puoi contattare il numero verde Engie 800.900.700 o fare la richiesta online in modo rapido e conveniente.
Fai la tua voltura con Engie alla velocità della luce tramite il nostro aiuto con Papernest. Ti facciamo risparmiare tempo e denaro!
Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00
Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐
Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐

#### Quando è opportuno effettuare la voltura con Engie? Le casistiche
Se attualmente risiedi in un immobile dove è già attivo un contratto di fornitura di luce, gas o entrambi con Engie, dovrai avviare la procedura di voltura. In aggiunta, è necessario richiedere la voltura nel caso in cui l'intestatario del contratto sia venuto a mancare e si debba intestare le bollette a un erede o a un parente attraverso la procedura di voltura per decesso presso Engie.
In entrambi i casi, la voltura è un'operazione semplice che permette di trasferire le utenze senza dover stipulare un nuovo contratto.

#### Come fare la voltura con Engie? Procedura e contatti
La procedura per la voltura con Engie è semplice e si compone di pochi passaggi. Ecco cosa devi fare:
Contatta il fornitore tramite il numero verde di Engie : chiama il numero 800.422.422 da un telefono fisso o +39 02.395688 da un telefono cellulare per avviare la richiesta di voltura;
Fornisci i dati richiesti : codice fiscale, documento d'identità e, se necessario, certificato di eredità per voltura mortis causa;
Verifica l'indirizzo di fornitura e i dettagli relativi al contratto di energia;
Segui le istruzioni del team Engie per completare la richiesta. Ti verrà comunicato il tempo stimato per la voltura;
Ricevi conferma che la voltura è stata completata e il contratto aggiornato.
Confronta le offerte luce del mercato libero. Guarda che prezzi: la tua nuova bolletta ti aspetta!
info

#### I dati e i documenti richiesti da Engie per avviare una procedura di voltura
Per avviare la procedura di voltura con Engie , sono necessari alcuni dati e documenti che ti permetteranno di completare la richiesta in modo rapido ed efficiente. Ecco cosa ti servirà:
Dati anagrafici del nuovo intestatario (soggetto subentrante) e email del nuovo intestatario;
Dati anagrafici dell’attuale intestatario della fornitura (soggetto cessante), oppure codice POD per l'elettricità e codice PDR per il gas;
Nuovo indirizzo del cliente cessante per l'invio della bolletta finale;
Contratto di fornitura (se disponibile);
Certificato di eredità (se si tratta di una voltura mortis causa);
Attestato di successione (per la successione di un immobile);
POD (Punto di Prelievo) per l'energia elettrica e PDR (Punto di Riconsegna) per il gas, che identificano il punto di fornitura;
Numero di conto corrente e indirizzo di domiciliazione (solo se si richiede l'addebito diretto su conto corrente).
In alcuni casi, potrebbero essere richiesti anche altri documenti, come la dichiarazione di voltura o altre autorizzazioni, a seconda del tipo di voltura. Potrebbe essere richiesta anche una prova dell'indirizzo , come una bolletta recente o un contratto di locazione, per confermare l'intestazione del servizio.

#### Quanto costa la voltura con Engie?
La voltura con Engie comporta dei costi stabiliti dall' Autorità di Regolazione per Energia, Reti e Ambiente (ARERA) .
Questi costi vengono addebitati direttamente nella prima bolletta successiva alla voltura .

#### Qual è il tempo necessario per eseguire la voltura con Engie?
Il tempo necessario per eseguire la voltura con Engie dipende dalla tipologia di utenza e dalla procedura specifica. Le tempistiche sono stabilite dall' ARERA (Autorità di Regolazione per Energia, Reti e Ambiente) e non variano a seconda del fornitore .
Di seguito sono indicate le tempistiche standard per la voltura sia per la luce che per il gas.

#### Voltura mortis causa con Engie: cos'è e quando farla
Quando si tratta della voltura mortis causa con Engie , conosciuta anche come voltura per decesso , è importante considerare che si tratta di una situazione particolare che richiede un'attenzione speciale e una procedura distinta rispetto ad altri tipi di voltura.
Se, al momento della richiesta di voltura con Engie , un parente o un erede del defunto intestatario subentra e risiede già nell'abitazione in questione , la procedura stessa sarà eseguita senza alcun costo aggiuntivo.

#### Con quale tariffa di Engie puoi effettuare la voltura?
Se stai traslocando e desideri fare una voltura con cambio fornitore , attivando un'offerta con Engie , la soluzione più conveniente per questo mese è Energia VedoChiaro . Tra le offerte di Engie , questa garantisce una tariffa stabile per la fornitura di energia elettrica, senza sorprese sulle variazioni del prezzo della materia prima, permettendo di mantenere un controllo costante sui costi delle utenze.
PUN + 0,0075 €/kWh | 8 €/mese
eFLEX è l'opzione ideale per chi cerca trasparenza e prevedibilità nella bolletta, con un prezzo fisso che ti consente di pianificare meglio le spese energetiche, rendendola una scelta vantaggiosa per chi sta cambiando residenza e vuole un contratto semplice e conveniente.
Fai la tua voltura con Engie alla velocità della luce tramite il nostro aiuto con Papernest. Ti facciamo risparmiare tempo e denaro!
Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00
Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐
Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐
Scopri come disdire il contratto con Engie, passo dopo passo, e tutte le informazioni utili per il processo.
Leggi le opinioni e recensioni degli utenti su Engie per scoprire la qualità del servizio offerto.
Confronta le principali offerte Engie per luce e gas: scopri prezzi, condizioni e vantaggi per la tua fornitura domestica.

#### FAQ
Per fare la voltura con Engie , segui questi passaggi:
Visita il sito ufficiale di Engie e accedi alla sezione dedicata alla voltura.
Compila il modulo online con i tuoi dati e quelli del precedente intestatario.
Invia i documenti richiesti , come il codice fiscale e un documento di identità.
Attendi la conferma da parte di Engie con le informazioni sui tempi di attivazione.
Puoi anche contattare il numero verde Engie per assistenza durante la procedura.
La voltura con Engie è gratuita in due casi principali:
Voltura per decesso : In caso di decesso dell'intestatario, la voltura può essere eseguita gratuitamente.
Cambio intestatario senza modifica del contratto : Se non ci sono modifiche nelle condizioni del contratto e si mantiene lo stesso piano tariffario, la voltura è gratuita.
Assicurati di avere tutti i documenti richiesti per completare la procedura senza intoppi.
Se devi semplicemente cambiare l'intestatario della fornitura, la voltura è la soluzione più semplice. Non interrompe il servizio e non richiede un nuovo contratto. D'altro canto, il subentro con Engie è più indicato quando si cambia fornitore o si attiva una nuova fornitura in un immobile privo di contratto.
In generale, se l'immobile ha già un contratto attivo e desideri solo cambiarne l'intestatario, la voltura è la scelta più vantaggiosa e rapida.
Le tempistiche per la voltura con Engie variano generalmente tra i 5 e i 10 giorni lavorativi , a seconda della completezza della documentazione e dei tempi di gestione da parte del fornitore. Una volta che la richiesta è stata accettata, riceverai una conferma e la data di attivazione del contratto.
Per evitare ritardi, assicurati di inviare correttamente tutti i documenti richiesti.

### IN-BODY INTERNAL LINKS
{"anchor": "Procedura e contatti", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/", "section": "Introduzione", "rel": []}
{"anchor": "Documenti", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/", "section": "Introduzione", "rel": []}
{"anchor": "Costi", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/", "section": "Introduzione", "rel": []}
{"anchor": "Tempistiche", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/", "section": "Introduzione", "rel": []}
{"anchor": "numero verde di Engie", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/numero-verde/", "section": "Come fare la voltura con Engie? Procedura e contatti", "rel": []}
{"anchor": "Engie", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/", "section": "Come fare la voltura con Engie? Procedura e contatti", "rel": []}
{"anchor": "Scopri ora la classifica", "href": "https://www.papernest.it/luce-gas/compara/offerte-luce-piu-convenienti-mercato-libero/", "section": "Come fare la voltura con Engie? Procedura e contatti", "rel": []}
{"anchor": "voltura", "href": "https://www.papernest.it/luce-gas/trasloco/voltura-contatore/", "section": "I dati e i documenti richiesti da Engie per avviare una procedura di voltura", "rel": []}
{"anchor": "POD (Punto di Prelievo)", "href": "https://www.papernest.it/luce-gas/contatore/luce/pod/", "section": "I dati e i documenti richiesti da Engie per avviare una procedura di voltura", "rel": []}
{"anchor": "PDR (Punto di Riconsegna)", "href": "https://www.papernest.it/luce-gas/contatore/gas/pdr/", "section": "I dati e i documenti richiesti da Engie per avviare una procedura di voltura", "rel": []}
{"anchor": "voltura per decesso", "href": "https://www.papernest.it/luce-gas/trasloco/voltura-contatore/mortis-causa/", "section": "Voltura mortis causa con Engie: cos'è e quando farla", "rel": []}
{"anchor": "voltura con cambio fornitore", "href": "https://www.papernest.it/luce-gas/trasloco/voltura-contatore/cambio-fornitore/", "section": "Con quale tariffa di Engie puoi effettuare la voltura?", "rel": []}
{"anchor": "offerte di Engie", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/", "section": "Con quale tariffa di Engie puoi effettuare la voltura?", "rel": []}
{"anchor": "Leggi l'articolo", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/disdetta-contratto/", "section": "Con quale tariffa di Engie puoi effettuare la voltura?", "rel": []}
{"anchor": "Leggi l'articolo", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/recensioni/", "section": "Con quale tariffa di Engie puoi effettuare la voltura?", "rel": []}
{"anchor": "Leggi l'articolo", "href": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/", "section": "Con quale tariffa di Engie puoi effettuare la voltura?", "rel": []}

### TABLES
[{"text": "La tua situazione Cosa devi fare Immobile con contratto Engie attivo Avvia la procedura di voltura per l'intestazione delle forniture. Decesso dell'intestatario del contratto Richiedi la voltura per successione per intestare le bollette a un erede o a un parente. Contatore dell'energia attivo Indica che il contratto di fornitura è in vigore. Raccogli le bollette del precedente intestatario e segui la procedura di voltura .", "has_table_container_wrapper": true}, {"text": "Voce di costo Importo Quota fissa per prestazioni commerciali (IVA esclusa) € 23,00 Contributo per oneri amministrativi - Elettricità (IVA esclusa) € 25,88 Contributo per oneri amministrativi - Gas (IVA esclusa) Circa € 25,00 - € 30,00 Costo complessivo € 73,88 - € 78,88", "has_table_container_wrapper": true}, {"text": "Fase della voltura Tempistica stimata Verifica della documentazione 2 giorni lavorativi Registrazione della voltura 2 giorni lavorativi Completamento dell'operazione 4 giorni lavorativi Tempo complessivo stimato 7 giorni lavorativi", "has_table_container_wrapper": true}]

---

## RULE FILES THE MODELS SAW (judge severity/pillar against these)

### spam-ai-detection.md
```
# Spam & AI Detection — Quantitative Scoring

Rules for identifying headings and content that are spam (over-optimized for SEO) or AI-generated. Produces numeric scores, not just binary flags. Use with `scripts/score_headings.py` for automated scoring, then layer human judgment on top.

## Two scores per heading

Each H1/H2 gets:

- **`ai_score` (0-100)** — probability of AI/templated origin
- **`spam_score` (0-100)** — SEO spam markers (stuffing, superlatives, query-like)

**Verdict bands**:
- `GREEN` : max(ai, spam) < 30
- `YELLOW` : 30 <= max(ai, spam) < 60
- `RED` : max(ai, spam) >= 60

**Page-level aggregates**:
- `page_avg_ai`, `page_avg_spam` (mean across H1 + H2s)
- `repeated_h2_starter` (flag if >= 40% of H2s start with same word and count >= 3)

---

## AI_score signals (weights)

| Signal | Weight | Detection |
|---|---|---|
| Known AI filler phrase | +25 each | Match from `AI_PHRASES` list below |
| Vague intensifier ("davvero", "proprio", "veramente") | +8 each | Normalize + substring |
| Query-like starter ("come ", "cosa ", "quando ", "perche ", "quali ") | +5 | First 2 words |
| Double structure (`?` + `:` + two clauses) | +10 | Regex |
| Hedging ("forse", "probabilmente", "potrebbe" in H1) | +15 each | H1 only |

### AI_PHRASES (non-exhaustive, grows with usage)

Hard blacklist — each hit = +25 ai_score:

```
e importante sottolineare
e fondamentale
e essenziale
e necessario sottolineare
nell attuale panorama
in un contesto [in continua evoluzione | energetico | italiano]
non e un segreto
a 360 gradi
gioca un ruolo [cruciale | fondamentale | chiave]
al fine di [garantire | ottimizzare | massimizzare]
innanzitutto
da un lato ... dall altro
a tal proposito
gli esperti consigliano
in questo articolo esploreremo
in questo articolo vedremo
se ti stai chiedendo
in sintesi
in conclusione
ricordiamo che

### Strutturali e Formattazione

| Pattern | Detection |
|---|---|
| H2 Domanda Retorica + Risposta | Penalizzare quando un H2 (es. "Cambio residenza: come funziona?") è seguito immediatamente da "Il cambio residenza funziona in modo semplice...". Consigliare la riscrittura dell'H2 (es. "Come funziona il cambio di residenza?"). |
| Elenchi puntati superflui | Penalizzare liste create per spiegare concetti banali che non richiedono un elenco, tipico metodo AI per allungare il brodo. |
secondo recenti studi
come confermano i dati
e ampiamente riconosciuto
lasciapassare
mondo di agevolazioni
opportunita concreta
scelta smart
in modo consapevole
scelta consapevole
primo passo fondamentale
```

### Structural AI signals (content-level, not heading-level)

| Signal | Detection |
|---|---|
| All sentences 15-20 words | No outliers short (<8) or long (>25) |
| Every paragraph exactly 3-4 sentences | Uniformity |
| "Non solo ... ma anche" + motivational closer | Cluster in same paragraph |
| Synonym cycling in sequence | "risparmiare/economizzare/ridurre costi/contenere spese" |
| List dependency | >60% of sections have a bullet list |
| Zero specificity | Claims without numbers, dates, sources, names |

**Per-section scoring for content** (under each H2):
- 0-1 signal → Clean
- 2-3 signals → Yellow, flag for review
- 4+ signals → Red, rewrite needed

---

## Spam_score signals (weights)

| Signal | Weight | Detection |
|---|---|---|
| Superlative stack (2+ roots: migliori/top/best/assoluti) | +25 | Dedupe by 6-char stem |
| Single superlative | +10 | One match |
| Keyword stuffing (density > 50% of heading words) | +30 | Primary keyword tokens / total words |
| Keyword heavy (density > 35%) | +15 | Ditto |
| Too long (>80 chars) | +15 | Length |
| Too short (<15 chars) | +10 | Length |
| Title Case excess (>70% Capitalized words, n>4) | +15 | Word caps ratio |
| Heading duplication (two H2s with same first 5 words) | +20 per dup | Prefix match |

---

## Anti-complacency rule

If a page returns `page_avg_ai < 10` **and** `page_avg_spam < 10` **and** no YELLOW/RED verdicts, **run a second pass with lowered thresholds**:

- Re-check for *subtle* filler ("strumento utile", "guida completa", "soluzione efficace")
- Re-check for rhythm monotony (all H2s same length ±3 chars)
- Re-check for topic drift between H2s and H1

If still clean after pass 2 → genuinely clean. But document each pass in the report so the reader sees the double-check was done.

**Never** output "all good" without showing the pass 2 was executed.

---

## Immunization (rewrite proposals)

For every heading with verdict YELLOW or RED, the report MUST include a concrete rewrite. Format:

```
Original (SCORE/VERDICT):
  "Le migliori offerte luce e gas per la seconda casa: risparmia davvero in bolletta"
  ai=8 spam=40 verdict=YELLOW
  reasons: superlative_stack, too_long, vague_intensifier

Rewrite:
  "Tariffe seconda casa: confronto tra le offerte piu convenienti del mese"
  ai=0 spam=10 verdict=GREEN
  changes: removed "migliori" + "davvero", shortened to 68ch, keyword preserved
```

Always score the rewrite to prove it's better. If rewrite still YELLOW → propose a second rewrite.

---

## H2 structural checks (beyond scoring)

Inspect as a set:

| Check | Fail condition | Severity |
|---|---|---|
| Repeated H2 starter | >= 3 H2s start with same word AND >= 40% of H2s | Medio |
| Near-duplicate H2s | Two H2s share first 5 words normalized | Critico |
| Hierarchy skip | H2 followed by H4 without H3 | Medio |
| Missing H2 | H1 + H3s but no H2 | Medio |
| Only one H2 | Long page (>1000 words) with just 1 H2 | Medio |

---

## Output contract

Every page-checker report MUST include a "Heading Quality" section with:

1. **Per-heading table** with columns: heading, chars, words, ai_score, spam_score, verdict, reasons
2. **Page aggregates**: `page_avg_ai`, `page_avg_spam`, `page_verdict`
3. **Structural findings** (repeated starter, near-duplicates, hierarchy violations)
4. **Rewrite proposals** for every YELLOW/RED heading with scored comparison
5. **Pass 2 confirmation** if pass 1 was all GREEN
```

### internal-linking-rules.md
```
# Internal Linking Audit — Reference

Rules for auditing internal links on papernest.it pages. Target domain: `papernest.it`. Pillar 4 of page-checker.

## Link pool

**Authoritative source**: `data/link_pool.json` (generated by `scripts/preprocess_link_pool.py` from `work/seo/nrj0_17_04_export (1).csv`).

Structure:
```json
{
  "count": 674,
  "entries": [
    {"id": "66", "title": "Come fare il trasloco utenze luce e gas: consigli pratici",
     "permalink": "https://www.papernest.it/luce-gas/trasloco/",
     "fingerprint": ["fare", "trasloco", "utenze", "luce", "gas", "consigli", "pratici"]}
  ]
}
```

If file missing → run `python3 scripts/preprocess_link_pool.py` first. Never link-audit without the pool loaded.

---

## What to extract from audited page

1. All `<a>` elements with `href` pointing to `papernest.it` (absolute or relative)
2. For each link:
   - `href` (normalized: strip query/fragment, ensure trailing slash or not consistent)
   - `anchor_text` (visible text)
   - `context` (surrounding sentence, ~150 chars)
   - `position` (section under which H2 it lives)

Exclude: header nav, footer, breadcrumb, social icons — those are chrome, not editorial links. Focus on in-body `<a>` inside `<p>`, `<li>`, `<h2>-<h4>`.

---

## Per-link checks

### L1. Target exists

- Does `href` match a `permalink` in `link_pool.json`?
- **Fail → Critico** (broken internal link): the target doesn't exist in the WP catalog

### L2. Anchor relevance (fingerprint match)

Compute overlap between:
- Anchor text tokens (normalized, stopwords removed, len >= 3)
- Target `fingerprint` (from Title)

Overlap ratio = `|anchor_tokens ∩ target_fingerprint| / |anchor_tokens|`

| Ratio | Verdict | Severity |
|---|---|---|
| >= 0.60 | Match | OK |
| 0.30-0.59 | Weak | Basso |
| 0.10-0.29 | Mismatch | Medio |
| < 0.10 | Deceptive | Critico — anchor text unrelated to destination |

**Example**:
- Anchor: "attivare la tariffa bioraria" → tokens: [attivare, tariffa, bioraria]
- Target Title: "Tariffe Luce Biorarie: quando convengono" → fingerprint: [tariffe, luce, biorarie, quando, convengono]
- Overlap: `tariffa~tariffe` + `bioraria~biorarie` = 2/3 = 0.67 → Match

### L3. Anchor quality

Beyond fingerprint, check:

| Issue | Example | Severity |
|---|---|---|
| Generic anchor | "clicca qui", "scopri", "leggi", "qui", "questo link" | Medio |
| Over-exact anchor (keyword stuffing) | Identical primary keyword 3+ times | Medio |
| Empty anchor | `<a></a>` with only icon | Critico |
| Anchor = URL | Anchor displays raw URL | Basso |
| Nofollow internal | `rel="nofollow"` on internal link | Medio (intentional?) |

### L4. Link density

**Target assoluto per pagina media papernest.it: 10 internal link in-body con anchor text pertinente al topic della pagina.**

| Metric | Target | Flag if |
|---|---|---|
| Total internal in-body links | **10 (min)** | < 10 = under-linked, flag Medio con lista di link da aggiungere |
| Anchor relevance | ogni anchor ha fingerprint overlap >= 0.60 col target | anchor generico o fuori topic = Medio |
| Unique targets | > 80% of links | Same target linked 3+ times = redundant |
| Links / 100 words | 1-3 (secondary check) | > 5 (over-linking) su pagine corte |

**Obbligo di azione se count < 10**:
1. Elencare i link presenti con verdetto per-link (L1-L3)
2. Proporre N link aggiuntivi (N = 10 - count attuali) tramite missed-opportunities
3. Per ogni proposta: **posizione esatta** (sotto quale H2, in quale frase) + anchor text suggerito + target URL dal pool
4. Priorita: link ai pillar del topic della pagina prima, poi link tematici correlati

**Se count >= 10**: verificare senso di ognuno (L2 anchor relevance), segnalare quelli deboli/fuori topic, proporre sostituzioni se servono.

---

## Missed opportunities (NEW)

The killer feature of this audit. Doppio scopo:
1. Se count link < 10 → proposte obbligatorie fino a raggiungere 10
2. Se count >= 10 ma alcuni link sono deboli → proposte di sostituzione

Per ogni concetto menzionato nel body che ha pagina match in `link_pool.json` ma non e gia linkato, proporlo con posizione esatta.

### Matching algorithm

1. Extract all 2-4 word noun phrases from body text (simple regex on content words + basic POS heuristics)
2. For each phrase, normalize + compute fingerprint
3. Search `link_pool.json` for entries where `target.fingerprint ∩ phrase_tokens >= 0.70`
4. Exclude: current page URL, already-linked targets, very broad matches (fingerprint < 3 tokens)
5. Rank proposals by: fingerprint match ratio × target authority (1 if pillar page, 0.5 if leaf)

### Output format

```
Missed opportunity:
  Phrase: "voltura del contatore"
  Context: "Se devi cambiare intestatario, la voltura del contatore dura..."
  Position: sotto H2 "Come fare il cambio fornitore", paragrafo 2, frase 3
  Proposed target: https://www.papernest.it/luce-gas/trasloco/voltura-contatore/
  Title: "Voltura luce e gas: come fare il cambio intestatario"
  Match score: 0.75
  Suggested anchor: "voltura del contatore" (keep phrase as-is)
```

**Posizione obbligatoria**: ogni proposta specifica sotto quale H2 + quale paragrafo + quale frase inserire il link. Senza posizione la proposta e inutile.

Cap minimo: `max(10 - current_count, 10)` proposte. Se pagina ha 3 link, serve proporre almeno 7 nuovi. Se ne ha 0, almeno 10.

---

## Cross-page cannibalization (optional, flag if detected)

If the audited URL has the same primary keyword as another page in the pool, flag:

```
Cannibalization risk:
  Audited page: /offerte-luce-gas/ (H1: "Offerte Luce e Gas")
  Competing page: /offerte-luce/ (Title: "Offerte Luce 2026")
  Risk: both target "offerte luce gas" — Google may split authority
  Recommendation: differentiate intent (dual vs electricity-only) or consolidate
```

Heuristic: two pages have `|fingerprint_A ∩ fingerprint_B| >= 3 AND both have "offerte" OR "tariffe"` → flag.

(User said NO to full cannibalization check as its own pillar, so this stays as a light by-product of link-audit, only flagged when obvious.)

---

## Report section format

```markdown
## 4. Internal Linking

### Summary
- Total internal links: N
- Broken (target not in pool): X
- Weak anchor match: Y
- Generic anchors: Z
- Link density: D links / 100 words (target 1-3)

### Findings (per-link)

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "attiva la tariffa" | /bioraria/ | 0.80 | OK | — |
| 2 | "scopri di piu" | /offerte/ | 0.00 | Medio | Replace generic anchor |

### Missed opportunities (top 10)

| Phrase | Context | Target | Match | Suggested anchor |
|---|---|---|---|---|

### Cannibalization flags (if any)

```

---

## Anti-complacency

If a page has:
- 0 broken links
- 0 generic anchors
- count >= 10 con anchor relevance media >= 0.60

→ re-check con soglia missed-opportunity abbassata (0.50 invece di 0.70) per proporre comunque upgrade. Documentare.

**Mai output "internal linking: perfect"**. Target minimo = 10 link sensati con anchor pertinente. Se count < 10 → finding Medio fisso + lista proposte con posizione esatta.
```

### italian-patterns.md
```
# Italian Linguistic Audit — Reference

Benchmark quantitativo (Paisa corpus, 387K testi, 7.5M paragrafi) + regole grammaticali/sintattiche/ortografiche per audit rigoroso. Usato come riferimento Pilastro 3 dalla skill page-checker.

**Posizione**: deep linguistic — da professore di linguistica, non da spell-checker.

---

## Parte A — Grammatica

Controllare ogni categoria sul corpo testo visibile.

### A1. Concordanze

- **Soggetto-verbo** (numero, persona)
  - Errato: "Le offerte include energia verde" → "includono"
  - Errato: "Papernest e i suoi consulenti ti aiuta" → "aiutano"
- **Aggettivo-sostantivo** (genere, numero)
  - Errato: "tariffe convenienti e sicuro" → "sicure"
- **Participio passato con avere** — concordanza solo con clitico pronominale preposto
  - Corretto: "le offerte che ho visto" / "le ho viste"
  - Errato: "ho visti molte offerte" → "ho visto"
- **Participio passato con essere** — sempre concordato con soggetto
  - Errato: "Maria e venuto" → "e venuta"

### A2. Congiuntivi

- **Ipotesi (periodo ipotetico della possibilita)**: se + congiuntivo imperfetto → condizionale
  - Errato: "Se hai dubbi, dovresti..." → OK (ipotesi realta)
  - Errato: "Se **avrebbe** dubbi, dovrebbe..." → "Se **avesse**"
- **Verbi di opinione/volonta/timore**: penso che + congiuntivo
  - Errato: "Penso che e conveniente" → "sia"
  - Errato: "Sembra che costa meno" → "costi"
- **Benche / sebbene / nonostante**: sempre congiuntivo
  - Errato: "Benche costa poco" → "costi"

### A3. Reggenze verbali e preposizioni

Errori tipici nel contenuto energia:

| Errato | Corretto | Nota |
|---|---|---|
| "richiedere di un documento" | "richiedere un documento" | transitivo diretto |
| "fornire di energia" | "fornire energia" | transitivo diretto |
| "consigliare a fare qualcosa" | "consigliare di fare qualcosa" | verbo dichiarativo |
| "ringraziare per avere aiutato" | "ringraziare di avere aiutato" | |
| "risparmiare soldi sulla bolletta" | "risparmiare sulla bolletta" | |
| "approfittare l'offerta" | "approfittare **dell'** offerta" | `approfittare di` |
| "dipende da quanto consumi" | OK | |
| "dipende quanto consumi" | `dipende *da* quanto consumi` | mai senza `da` |

### A4. Pronomi

- **Gli / le**: `gli` maschile, `le` femminile. Oggi "gli" sostituisce "loro" ma non "le"
  - OK: "Gli scrivo" (a lui / a loro)
  - Errato: "Gli ho detto a Maria" → "Le ho detto"
- **Ne / ci**: `ne` per complemento indiretto "di qualcosa", `ci` per "a/in qualcosa"
  - "Ne parliamo" = di questo. "Ci penso" = a questo.
- **Si impersonale vs passivante**: attenzione al numero
  - "Si vendono offerte" (passivante plurale) ≠ "Si vende offerte" (errato)

### A5. Articoli

- Elisione: obbligatoria davanti a vocale per `lo/la` → `l'` (sempre)
- Obbligatorio `lo` davanti a: s+consonante, z, gn, ps, pn, x, y, semiconsonante i (ione)
  - OK: "lo sportello", "lo zucchero", "lo psicologo", "lo yogurt"
  - Errato: "il sportello" → "lo sportello"
- `un` / `un'`: `un'` solo femminile con apostrofo; `un` maschile senza
  - OK: "un amico" (m) / "un'amica" (f)
  - Errato: "un'altro" (m) → "un altro"

---

## Parte B — Sintassi

### B1. Analisi del periodo

Un periodo ben costruito ha:
- Una principale chiara
- Subordinate gerarchizzate (massimo 2 livelli di subordinazione senza perdere leggibilita)
- Soggetto esplicito quando il cambio di soggetto crea ambiguita

**Red flags sintattici**:

| Fenomeno | Esempio | Severita |
|---|---|---|
| Anacoluto (rottura costruzione) | "Le offerte, conviene attivarle subito" | Medio |
| Ambiguita soggetto | "Quando parli col consulente ti dice che..." (chi dice?) | Medio |
| Subordinata sospesa | "Perche se attivi l'offerta" (senza principale) | Critico |
| Nesting > 2 livelli | Subordinata dentro subordinata dentro subordinata | Medio |
| Coordinate slegate | "E le offerte. E anche il prezzo. E la qualita." | Basso (stile) |
| Frase nominale in prosa | Titoli OK, ma nel corpo "Un problema grosso." | Basso |

### B2. Connettori — uso corretto

Non tutti i connettori sono intercambiabili.

| Connettore | Funzione | Uso corretto |
|---|---|---|
| **quindi** | conclusivo | A quindi B (A causa B) |
| **infatti** | esplicativo | A. Infatti, B dimostra A |
| **perche** | causale | A perche B (B causa A) |
| **tuttavia / pero** | avversativo | A. Tuttavia, B contraddice A |
| **inoltre** | additivo | A. Inoltre, B si aggiunge |
| **ossia / cioe** | esplicativo | A, ossia / cioe B |
| **invece** | contrastivo | A. B, invece, ... |
| **pertanto / dunque** | conclusivo formale | Registro alto |

**Errori**: confusione quindi/perche (inversione causa-effetto), uso di "infatti" come semplice riempitivo, "pertanto" su registro colloquiale.

### B3. Distribuzione frasi (benchmark Paisa)

| Categoria | Range (parole) | Target % | Ruolo |
|---|---|---|---|
| Short | 5-12 | ~27% | Ritmo, enfasi, chiarezza |
| Medium | 13-20 | ~28% | Informazione principale |
| Long | 21-30 | ~25% | Ragionamento complesso |
| Very long | 31+ | ~19% | Spiegazioni profonde (con parsimonia) |

**Media**: 21 parole/frase.

**Red flags**:
- Deviazione > 10 punti % in almeno 2 categorie = testo sbilanciato
- 0% very long = testo appiattito
- >40% short = stile blog/sms, non editoriale

### B4. Punteggiatura (per 100 parole)

| Segno | Benchmark | Ruolo |
|---|---|---|
| , | 6-8 | Separazione, liste, appositive |
| : | 0.8-1.2 | Introduzione, spiegazione |
| ; | 0.5-0.8 | Coordinate stretta |
| ( ) | 0.8-1.2 | Inciso, chiarimento |
| — / – | 0.1-0.3 | Enfasi, inciso forte |
| ! | < 0.5 su testo informativo | |

### B5. Subordinazione — markers

Frequenza attesa in prosa naturale:

1. **che** (relativo/dichiarativo) — ~38%
2. **come** (comparazione/modo) — ~9%
3. **se** (ipotesi) — ~7%
4. **perche** (causa) — ~6%
5. **quando** (tempo) — ~3%
6. **dove** (luogo) — ~2%
7. **mentre** (contrasto/tempo) — ~2%

Sezione con 0 subordinate → prosa piatta, da segnalare.

---

## Parte C — Ortografia e convenzioni

### C1. Accenti

- **E / E'** (verbo essere): accento grave (`è`). In mancanza tipografica, `e'` ma mai "e" solo quando e verbo.
- **Perche / poiche / affinche**: accento **acuto** (`perché`, `poiché`, `affinché`) — mai grave
- **Piu / piu'**: accento grave (`più`)
- **Cosi / cosi'**: accento acuto (`così`)
- **Gia / gia'**: accento grave (`già`)
- **Qua / qui**: NO accento
- **Qual e**: senza apostrofo (`qual è`, non `qual'è`)

### C2. Apostrofi

- Elisione obbligatoria: `l'` davanti a vocale (solo `lo`/`la`)
- Troncamento con apostrofo:
  - `po'` (poco) sempre con apostrofo, NO accento
  - `da'` (imperativo di dare) con apostrofo
  - `ta'` (tieni), `fa'`, `va'`, `di'` — imperativi tronchi
- **Errato**: `po` senza apostrofo, `po` con accento (`pò`)
- **Errato**: `un'altro` → `un altro` (m), `un'altra` → OK (f)

### C3. Maiuscole

- Giorni della settimana: **minuscolo** (lunedi, martedi...)
- Mesi: **minuscolo** (gennaio, febbraio...)
- Nomi di popoli/nazionalita: minuscolo se aggettivo, maiuscolo se sostantivo
  - OK: "il mercato italiano" (agg.) / "gli Italiani" (sost.)
- Titoli di libri/opere: prima parola maiuscola, resto minuscolo (stile italiano)
- Entita ufficiali: maiuscolo (ARERA, GSE, Servizio Tutele Graduali)

### C4. E / ed, a / ad

- `ed` / `ad` SOLO davanti a vocale identica
  - OK: `ed e`, `ed essi`, `ad Ancona`
  - Errato: `ed il sabato` → `e il sabato`
  - Errato: `ad Milano` → `a Milano`
  - OK opzionale: `ed anche` (tollerato, non obbligatorio)

### C5. Numeri e unita

- Decimali: virgola (italiano), non punto
  - OK: `0,132 €/kWh`
  - Errato (in testo italiano): `0.132 €/kWh`
- Separatore migliaia: punto (`2.700 kWh`)
- Unita: spazio insecabile tra numero e unita (tipograficamente)
- `€` prima o dopo: entrambi accettati in italiano, coerenza nella stessa pagina
- Percentuali: senza spazio (`15%`) o con (`15 %`) — coerenza

---

## Parte D — Coerenza

### D1. Registro

papernest.it usa **tu**. Coerenza assoluta:

| Corretto (tu) | Errato (Lei/impersonale) |
|---|---|
| puoi risparmiare | puo risparmiare |
| la tua bolletta | la Sua bolletta |
| scopri le offerte | scopra le offerte |
| se hai dubbi | se avesse dubbi |
| ti consigliamo | Le consigliamo |
| contattaci | ci contatti |

Se una pagina mischia `tu` con impersonale ("si puo fare", "risulta possibile") = Medio. Se mischia `tu` con `Lei` = Critico.

### D2. Tono

Tono papernest: **informativo-pratico**, non marketing aggressivo, non burocratico.

**Fuori tono** (segnalare):
- Marketing: "scelta smart", "lasciapassare", "abbatti i costi", "offerta imperdibile"
- Burocratico: "risultano piu onerose", "abitazioni principali", "si evidenzia che", "di cui sopra"
- Colloquiale eccessivo: "tipo", "cioe", "boh", "comunque" (in testo scritto)
- Moralistico: "aiuta l'ambiente", "contribuisci a un mondo migliore", "per il bene di tutti"

### D3. Coerenza topica

Ogni sezione (H2) deve trattare il tema promesso. Check:

1. Il tema dell'H2 compare in almeno 2 frasi del primo paragrafo?
2. Nessuna sezione "devia" verso un altro topic (es. sezione su "biorarie" che parla per 3 paragrafi di generico risparmio)
3. I dati numerici citati in una sezione sono coerenti con quelli di altre sezioni (es. non dire "famiglia media 270 kWh/mese" in una sezione e "300 kWh/mese" in un'altra)
4. Nessuna ripetizione concettuale cross-sezione (es. "ridurre impatto ambientale" in 3 sezioni diverse con frase analoga)

### D4. Coerenza lessicale

- Stesso termine per lo stesso concetto (non alternare "tariffa" / "offerta" / "contratto" / "piano" a caso — coerenza)
- Sinonimi cycling = AI signal
- Acronimi: definire alla prima occorrenza, poi usare l'acronimo (es. "Garanzie d'Origine (GO)" → poi "GO")

---

## Parte E — Score 1-5 (rubrica)

Per Pilastro 3, assegnare score complessivo:

| Score | Meaning |
|---|---|
| 5 | Naturale, vario, senza errori. Editoriale di qualita |
| 4 | Buono, 1-2 finding bassi. Pubblicabile con minime correzioni |
| 3 | Accettabile ma meccanico. Qualche errore o filler. Correzioni medie |
| 2 | Sotto standard: errori grammaticali o registro incoerente, diverse riformulazioni necessarie |
| 1 | Scarso: letture come traduzione automatica / AI dump. Riscrittura massiccia |

**Fattori di peso**:
- Grammatica e ortografia: 30%
- Sintassi e analisi periodo: 25%
- Registro e tono: 15%
- Coerenza topica: 15%
- Ritmo e varieta frasi: 15%

### Anti-complacency

Score >= 4 ammesso SOLO se:
- Almeno 3 campioni casuali di paragrafo analizzati (non solo intro + chiusura)
- Tutti i benchmark quantitativi (distribuzione frasi, virgole, connettori) dentro range
- Almeno 1 pass dedicato alla grammatica (non solo lettura "a senso")
- Almeno 1 pass dedicato alla punteggiatura

Documentare ogni pass nel report.
```

---
## MODEL AUDITS TO SCORE

### model id: deepseek-v4-flash
```
(no usable findings — run failed / ran away)
```

### model id: deepseek-v4-pro
```
**[MEDIO]** "ed il Sabato" — Italian (ortografia) — Introduzione e sezione "Con quale tariffa...": "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" — "ed" davanti a "il" non corretto; sostituire con "e il Sabato".
**[MEDIO]** "si debba intestare le bollette" — Italian (concordanza) — Sezione "Quando è opportuno...": "si debba intestare le bollette a un erede" — il "si" passivante richiede il plurale "si debbano intestare le bollette" o riformulare in "si debba procedere all'intestazione delle bollette".
**[MEDIO]** Deviazione tematica — Italian (coerenza topica) — H2 "Con quale tariffa di Engie puoi effettuare la voltura?" include H3 "Altre informazioni su Engie" con link a disdetta, recensioni, offerte, non attinenti alla voltura; spostare in sezione separata o rimuovere.
**[MEDIO]** H3 duplica H2 — AI/Spam (near-duplicate) — FAQ: H3 "Come fare la voltura con Engie?" ripete le prime 5 parole dell'H2 "Come fare la voltura con Engie? Procedura e contatti"; modificare l'H3 in "Passaggi per la voltura" o accorpare.
**[MEDIO]** Link auto-referenziali — Internal Linking — Introduzione: anchor "Procedura e contatti", "Documenti", "Costi", "Tempistiche" puntano alla stessa URL /voltura/; sostituire con link a pagine pertinenti (es. /voltura-contatore/, /costo-voltura/) o rimuovere.
**[MEDIO]** Anchor generici — Internal Linking — Sezioni "Come fare la voltura..." e "Con quale tariffa...": "Scopri ora la classifica" e 3 occorrenze di "Leggi l'articolo" sono anchor generici; usare anchor descrittive come "Classifica offerte luce mercato libero", "Guida disdetta Engie", "Recensioni Engie", "Confronto offerte Engie".
**[MEDIO]** Link pertinenti insufficienti — Internal Linking — Intera pagina: solo 8 link interni con anchor pertinente (soglia minima 10); aggiungere almeno 2 link, ad esempio: sotto H2 "Quanto costa la voltura con Engie?", linkare "ARERA" a /glossario/arera/; sotto H2 "Con quale tariffa...", linkare "PUN" a /glossario/pun/.
**[BASSO]** Spazio prima di punteggiatura — Italian (ortografia) — Molteplici punti: "documenti .", "Engie ,", "decesso :", "voltura .", "fornitore .", "richiesti ,", "lavorativi ,", "contratto :", "Engie :", "dati richiesti :", "indirizzo ," — rimuovere lo spazio prima del segno di punteggiatura.
**[BASSO]** Spazio dopo apostrofo — Italian (ortografia) — Sezioni "Quanto costa..." e "Qual è il tempo...": "dall' Autorità", "dall' ARERA" — unire: "dall'Autorità", "dall'ARERA".
**[BASSO]** "info" residuo — Italian (typo) — Fine sezione "Come fare la voltura...": "info" isolato — rimuovere.
**[BASSO]** Maiuscole giorni — Italian (maiuscole) — Introduzione e sezione tariffa: "Lunedì", "Venerdì", "Sabato" — usare minuscole: "lunedì", "venerdì", "sabato".
**[BASSO]** Tono iperbolico — Italian (tono) — Introduzione e sezione tariffa: "alla velocità della luce" — sostituire con "rapidamente" o "in modo semplice".
**[BASSO]** Tono colloquiale — Italian (tono) — Sezione "Come fare la voltura...": "Guarda che prezzi" — riformulare in "Scopri le tariffe" o "Confronta i prezzi".
---
0 critici | 7 medi | 5 bassi — Verdetto: necessarie correzioni medie (punteggiatura, coerenza, linking)
```

### model id: glm-5.1
```
- **[MEDIO]** Registro misto tu/impersonale — ITALIANO — Sez. FAQ — "quando si cambia fornitore o si attiva" vs registro tu — Unificare in seconda persona: "quando cambi fornitore o attivi".
- **[BASSO]** Spaziatura punteggiatura — ITALIANO — Varie — "documenti .", "Engie ,", "ARERA ." — Rimuovere lo spazio prima di virgola e punto.
- **[MEDIO]** Ripetizione lessicale — ITALIANO — Sez. Documenti — "Dati anagrafici del nuovo intestatario... e email del nuovo intestatario" — Sostituire il secondo con "e la sua email".
- **[MEDIO]** Incoerenza numerica — ITALIANO — Intro vs Sez. Costi — Intro cita "48,88€", la tabella sotto cita totale "€ 73,88 - € 78,88" — Chiarire la composizione del costo o uniformare i dati.
- **[MEDIO]** H1 troppo lungo — AI/SPAM — H1 — 82 caratteri (limite 80ch) — Accorciare, es: "Engie voltura: guida a costi, tempi e documenti".
- **[BASSO]** H2 troppo corto — AI/SPAM — H2 "FAQ" — 3 caratteri (<15ch) — Espandere, es: "Domande frequenti sulla voltura Engie".
- **[MEDIO]** Near-duplicate heading — AI/SPAM — H2 vs H3 — "Come fare la voltura con Engie?" (H3) condivide le prime 5 parole con l'H2 omonimo — Riscrivere H3, es: "Procedura per la voltura Engie".
- **[MEDIO]** AI filler phrase — AI/SPAM — Sez. Voltura mortis causa — "è importante considerare che" — Eliminare la frase riempitiva, andare diretti al concetto.
- **[CRITICO]** Anchor self-referencing — INTERNAL LINKING — Introduzione — 4 link ("Procedura", "Documenti", "Costi", "Tempistiche") puntano all'URL della pagina stessa senza fragment — Aggiungere #anchor di sezione o rimuovere i link in-body.
- **[MEDIO]** Anchor generico — INTERNAL LINKING — Sez. Procedura e Tariffe — "Scopri ora la classifica", "Leggi l'articolo" (x3) — Sostituire con anchor descrittivi: "offerte luce mercato libero", "disdire il contratto Engie", "recensioni Engie".
---
2 critici | 6 medi | 2 bassi — Verdetto: Sufficiente, necessita correzioni di coerenza, ridondanza AI e fix strutturali ai link.
```

### model id: glm-5.2
```
[CRITICO] H2/H3 near-duplicate — AI/SPAM heading — H2 "Come fare la voltura con Engie? Procedura e contatti" vs H3 (FAQ) "Come fare la voltura con Engie?" condividono prime 6 parole — fix: riscrivere H3 FAQ ("Qual è la procedura per la voltura Engie?").
[MEDIO] H1 oltre 80 caratteri — AI/SPAM heading — H1 82ch "Engie voltura: come farla, quanto costa, quanto tempo occorre, documenti necessari" — fix: accorpare ("Engie voltura: guida a costi, tempi e documenti").
[MEDIO] H3 troppo corto — AI/SPAM heading — H3 "FAQ" (3ch <15) — fix: espandere ("Domande frequenti sulla voltura Engie").
[MEDIO] Anchor generico "Leggi l'articolo" — internal linking — sezione "Con quale tariffa..." x3 (disdetta, recensioni, offerte) — fix: anchor descrittivo ("come disdire il contratto Engie", "recensioni Engie", "offerte luce e gas Engie").
[MEDIO] Self-link senza fragment — internal linking — 4 link in Introduzione (anchor "Procedura e contatti", "Documenti", "Costi", "Tempistiche") puntano a href della pagina stessa senza #anchor → navigazione rotta — fix: aggiungere fragment #procedura, #documenti etc. o rimuovere.
[MEDIO] Anchor semi-generico "Scopri ora la classifica" — internal linking — target /compara/offerte-luce-piu-convenienti-mercato-libero/ — fix: anchor "le offerte luce più convenienti del mercato libero".
[MEDIO] Registro misto tu/impersonale — italiano — sezioni "Quando è opportuno..." ("è necessario richiedere"), "I dati..." ("sono necessari alcuni dati"), "Voltura mortis causa" ("è importante considerare") alternano impersonale al tu dominante — fix: uniformare al tu ("devi richiedere", "ti servono", "considera che").
[BASSO] "ed il Sabato" — italiano reggenza e/ad — Introduzione + sezione tariffa — ed davanti a consonante illecito — fix: "e il Sabato".
[BASSO] Giorni settimana maiuscoli — italiano maiuscole — "Lunedì", "Venerdì", "Sabato" in maiuscolo — fix: minuscolo.
[BASSO] Spazi prima di punteggiatura — italiano ortografia — "richiede pochi documenti .", "dall' Autorità", "successiva alla voltura .", "voltura con Engie ,", "prova dell'indirizzo ," — fix: togliere spazio prima di . e , e tra apostrofo e parola.
---
3 critici | 6 medi | 3 bassi — Verdetto: Sotto standard. Heading near-duplicate critico + anchor generici diffusi + registro misto. Riscrittura heading e anchor necessaria prima di pubblicazione.
```

### model id: kimi-k2.6
```
(no usable findings — run failed / ran away)
```

### model id: minimax-m2.7
```
**[MEDIO]** Italiano — posizione: Sezione "Con quale tariffa di Engie puoi effettuare la voltura?" — evidenza: "ed il Sabato" (congiunzione "ed" usata davanti a consonante "S") — fix: "e il Sabato"

**[RED]** AI/SPAM Heading — H2 #3 — posizione: H2 "I dati e i documenti richiesti da Engie per avviare una procedura di voltura" — evidenza: 85 caratteri, supera soglia 80ch (too_long) — fix: "Documenti per la voltura Engie: elenco completo" (56ch)

**[RED]** AI/SPAM Heading — H2 #8 — posizione: H2 "FAQ" — evidenza: 3 caratteri, sotto soglia 15ch (too_short) — fix: "Domande Frequenti sulla voltura Engie" (42ch)

**[YELLOW]** AI/SPAM Heading — H2 multiple — posizione: 7 H2 su 8 (Quando è opportuno, Come fare la voltura, Quanto costa, Qual è il tempo, Voltura mortis causa, Con quale tariffa, FAQ H3) — evidenza: tutti iniziano con pattern query-like (Come/Quanto/Qual/Quando) + punto interrogativo — fix: riformulare in affermazioni (es. "Come effettuare la voltura Engie: guida pratica" invece di "Come fare la voltura con Engie? Procedura e contatti")

**[MEDIO]** Internal Linking — anchor generico — posizione: sezione "Come fare la voltura con Engie? Procedura e contatti", link #6 — evidenza: anchor testuale "Engie" verso /engie/ (poco descrittivo) — fix: "scopri il profilo Engie" o "maggiori informazioni su Engie"

**[MEDIO]** Internal Linking — anchor generico x3 — posizione: sezione "Con quale tariffa di Engie puoi effettuare la voltura?", link #14-16 — evidenza: tre link identici con anchor filler "Leggi l'articolo" verso pagine diverse (disdetta, recensioni, offerte) — fix: sostituire con anchor contestuali ("disdici il contratto Engie", "leggi recensioni Engie", "confronta offerte Engie")

---
6 medi | 2 rossi | 0 bassi — Verdetto: interventi correttivi richiesti su heading (2 RED da riscrivere, 7 YELLOW da rivedere), internal linking (4 anchor generici da migliorare), 1 errore grammaticale.
```

### model id: minimax-m3
```
- **[BASSO]** Spazio extra dopo elisione in "dall' Autorità" — ITALIANO — sezione "Quanto costa la voltura con Engie?" — "dall' Autorità di Regolazione..." → "dall'Autorità"
- **[BASSO]** Spazio prima del punto fermo in 4 occorrenze ("documenti .", "lavorativi .", "(ARERA) .", "voltura .") — ITALIANO — introduzione + sezioni costi/tempi — rimuovere lo spazio prima del punto
- **[BASSO]** Terminologia incoerente per documenti successione: "Certificato di eredità" e "Attestato di successione" presentati come documenti distinti — ITALIANO — sezione "I dati e i documenti richiesti" — uniformare (es. "dichiarazione di successione" + "certificato di morte/eredità")
- **[BASSO]** H2 "FAQ" — 3 caratteri, sotto soglia minima 15ch — AI/SPAM HEADING — fine pagina — riscrivere es. "Domande frequenti sulla voltura Engie"
- **[MEDIO]** Anchor generico "Leggi l'articolo" ripetuto 3 volte (link a /disdetta-contratto/, /recensioni/, /offerte/) — INTERNAL LINKING — sezione "Con quale tariffa di Engie" (blocco H3/H4 correlate) — sostituire con anchor descrittivi: "come disdire il contratto Engie", "recensioni Engie dei clienti", "offerte Engie luce e gas"
- **[MEDIO]** Anchor "Scopri ora la classifica" — contiene filler "Scopri" e overlap fingerprint ~0 col target /offerte-luce-piu-convenienti-mercato-libero/ — INTERNAL LINKING — sezione "Come fare la voltura con Engie? Procedura e contatti" (blocco "info") — anchor descrittivo es. "offerte luce più convenienti del mercato libero"
- **[BASSO]** Anchor "Engie" troppo sottile (solo brand, 1 token) verso /engie/ — INTERNAL LINKING — sezione "Come fare la voltura con Engie?" (blocco "info") — anchor più descrittivo es. "scheda fornitore Engie"

---
0 critici | 2 medi | 5 bassi — Verdetto: pagina editorialmente accettabile, no blocker. Interventi prioritari: riscrivere i 3 anchor generici (impatto SEO interno + UX) e sanare i 3 refusi tipografici/ortografici prima della prossima review editoriale.
```

