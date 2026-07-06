# XY Pre-Publication Audit

Audit SEO pre-pubblicazione per pagine X-or-Y, calibrato sul Google Core Update di marzo 2026. Analizza keyword, qualita' contenuto, Information Gain, E-E-A-T, humanization e produce un verdetto publish-ready con fix actionable.

## Intent

- **Obiettivo**: validare che una pagina X-or-Y (INTRO + TESTO) sia pronta per la pubblicazione su papernest.it, ottimizzata per il core update marzo 2026
- **Ottimizza per**: ranking post-core-update (Information Gain + E-E-A-T + human voice) > velocita' di esecuzione
- **Sacrifica**: perfezione accademica — il goal e' una pagina che rankhi, non un paper
- **Successo**: pagina pubblicata che entra in top 10 entro 30 giorni, nessun segnale di contenuto AI-filtrato
- **Fallimento**: pagina ignorata da Google, filtrata come AI-content, o penalizzata per thin content / template pattern

## Gotchas

1. **Template trap**: le 8 pagine X-or-Y condividono la stessa struttura. Google filtra contenuto con pattern ripetitivi e nomi swappati. Ogni pagina DEVE avere almeno 3 elementi unici non derivabili dalle altre (dati specifici, angolo editoriale, insight differenziante).
2. **Pro/contro generici**: frasi come "buon equilibrio prezzo/praticita'" senza numeri o fonti = zero Information Gain. Ogni bullet pro/contro deve avere un fatto verificabile o un dato specifico.
3. **Prezzi stima**: le card offerta mostrano "Stima mensile editoriale". Se i prezzi non sono aggiornati al mese corrente o non hanno fonte (ARERA, sito fornitore), penalizzazione E-E-A-T.
4. **Recensioni dal nulla**: il carousel usa recensioni da `reviews.json`. Se i link sono rotti o le recensioni sono troppo vecchie (>12 mesi), il segnale di freshness crolla.
5. **Keyword stuffing involontario**: i bold nel testo (`<strong>`) possono creare over-optimization se la keyword target compare troppo spesso. Controllare keyword density < 2.5%.
6. **INTRO sconnesso dal TESTO**: l'INTRO (radar chart + metodologia + CTA) e il TESTO (contenuto editoriale) sono due blocchi separati in WP. Il tono e le keyword devono essere coerenti tra i due.
7. **Humanization di facciata**: aggiungere "secondo la nostra esperienza" senza dettagli = peggio di non metterlo. La humanization deve portare dati first-hand o osservazioni specifiche verificabili.
8. **CTA compliance**: i placeholder `$IT_*$` NON vanno toccati. L'info-text del CTA deve dichiarare correttamente la non-partnership con i fornitori.

## Runtime Rules

1. Leggere SEMPRE i file nella cartella della pagina (`exports/` per GSC/Ahrefs, HTML per INTRO e TESTO) PRIMA di qualsiasi analisi
2. Ogni finding deve avere severity (`CRITICAL` / `WARNING` / `INFO`) + fix suggerito con testo concreto
3. Lo score finale e' una media pesata: Keyword (20%) + Content Quality (25%) + Information Gain (25%) + E-E-A-T (15%) + Humanization (15%)
4. Il verdetto e' binario: `READY` (score >= 80/100) o `NOT READY` (< 80) — con lista dei fix bloccanti
5. I fix CRITICAL sono bloccanti: se ce n'e' anche solo 1, il verdetto e' `NOT READY` indipendentemente dallo score
6. NON riscrivere il contenuto durante l'audit — l'audit produce solo il report. La riscrittura e' uno step separato
7. Validare i link delle recensioni (non aprirli, ma controllare che gli URL siano ben formati e che la fonte corrisponda al badge)
8. Se gli export GSC/Ahrefs non sono nella cartella `exports/`, chiedere ad Alessandro di caricarli e FERMARSI

## Sub-skill disponibili

Questa skill puo' invocare:
- **ppn-design-system** (`personal/skills/ppn-design-system/SKILL.md`) — per validare HTML/CSS compliance con Design System CAT
- **italian-proofreader** (`work/landing-risparmio/skills/italian-proofreader/`) — per quality check italiano (se esiste)
- **seo-audit/page-analyzer** (`work/skills/seo-audit/page-analyzer/SKILL.md`) — per analisi tecnica on-page

## Input

Per ogni pagina da auditare, nella cartella della pagina (es. `work/x or Y/enel-o-edison/`):

| File | Obbligatorio | Descrizione |
|------|-------------|-------------|
| `*_INTRO.html` o sezione INTRO nell'RTF | Si | Blocco INTRO con radar, metodologia, CTA |
| `*_TESTO.html` | Si | Blocco TESTO con contenuto editoriale + carousel |
| `exports/gsc_queries.csv` | Si | Export GSC: query, click, impressions, CTR, position |
| `exports/ahrefs_keywords.csv` | Si | Export Ahrefs: keyword, volume, KD, CPC, SERP features |
| `exports/ahrefs_organic.csv` | No | Traffico organico pagina (se gia' indicizzata) |
| `exports/ahrefs_content_gap.csv` | No | Keyword dei competitor che la pagina non copre |

### Come esportare i dati

**GSC** (Google Search Console):
1. Vai su Performance > Search Results
2. Filtra per pagina: URL esatto della pagina X-or-Y
3. Periodo: ultimi 3 mesi (o dalla creazione se piu' recente)
4. Esporta come CSV → rinomina `gsc_queries.csv`

**Ahrefs**:
1. Site Explorer > inserisci URL della pagina
2. Organic Keywords > Export CSV → rinomina `ahrefs_keywords.csv`
3. (Opzionale) Content Gap > inserisci 3-5 competitor URLs > Export → `ahrefs_content_gap.csv`

## Workflow

### Step 1 — Keyword Mapping

1. Leggere `exports/gsc_queries.csv` e `exports/ahrefs_keywords.csv`
2. Identificare:
   - **Primary keyword**: la query con piu' volume/impressions (es. "enel o edison")
   - **Secondary keywords**: top 10 per volume (es. "enel o edison opinioni", "meglio enel o edison")
   - **Long-tail opportunities**: keyword con impressions alte ma CTR < 3% (opportunita' di ottimizzazione title/snippet)
   - **Content gap**: keyword dei competitor non coperte (se `ahrefs_content_gap.csv` disponibile)
3. Mappare ogni keyword a una sezione specifica della pagina (H2/H3)
4. Segnalare keyword importanti senza copertura nel contenuto attuale

**Output step**: tabella keyword → sezione → stato (coperta / parziale / mancante)

### Step 2 — Content Quality Audit

Analizzare INTRO + TESTO contro questi criteri:

**Struttura**:
- [ ] Gerarchia heading corretta (H2 > H3, no salti)
- [ ] Ogni H2 ha contenuto sostanziale (non solo una tabella o un componente)
- [ ] Table of Contents implicita: i titoli permettono di capire il contenuto senza leggere il body

**Specificita'**:
- [ ] Prezzi offerte aggiornati (verificare data e fonte)
- [ ] Pro/contro con fatti verificabili (non opinioni generiche)
- [ ] Numeri concreti: €/kWh, €/Smc, costi fissi, durata contratto
- [ ] Link interni pertinenti e funzionanti

**Completezza rispetto al search intent**:
- [ ] La pagina risponde alla domanda principale ("meglio X o Y?") nei primi 200 parole
- [ ] Copertura di tutti gli aspetti attesi: offerte, prezzi, servizio clienti, recensioni, come scegliere
- [ ] Presenza di un "verdetto" o framework decisionale (non solo dati affiancati)

### Step 3 — Information Gain Audit (Core Update 2026)

Questo e' il check piu' importante post-core-update. Per ogni sezione principale:

1. **Cercare in SERP** (via web search) le top 3-5 pagine per la primary keyword
2. **Identificare cosa offrono** i competitor per la stessa query
3. **Valutare** cosa la nostra pagina aggiunge di unico:
   - Dati proprietari (radar chart con scoring originale)? → OK
   - Recensioni reali con link verificabili? → OK
   - Framework decisionale specifico per scenario utente? → Verificare
   - Dati ARERA/Portale Offerte originali? → Verificare
   - Metriche specifiche non presenti altrove? → Verificare
4. **Segnalare** sezioni a rischio zero-Information-Gain (contenuto che riscrive i competitor senza aggiungere nulla)

**Criteri specifici per X-or-Y**:
- Il radar chart e' Information Gain se il metodo di scoring e' documentato e non replicabile → CHECK metodologia accordion
- Le recensioni sono Information Gain se curate da fonti diverse (YouTube, Reddit, Facebook) e non presenti su competitor → CHECK diversita' fonti
- La expert card e' Information Gain se il nome dell'esperto e' reale e linkato a un profilo verificabile → CHECK author box

### Step 4 — E-E-A-T Audit

**Experience**:
- [ ] L'expert card ha nome reale, foto, titolo, link a pagina autore
- [ ] Il link alla pagina autore (`/redazione/nome-cognome/`) funziona
- [ ] C'e' almeno un'osservazione first-hand specifica (non "nella nostra esperienza" generico)
- [ ] La metodologia e' documentata e trasparente (accordion aperto)

**Expertise**:
- [ ] L'autore ha credenziali pertinenti all'energia/finanza
- [ ] I dati citati hanno fonti (ARERA, Altroconsumo, Trustpilot)
- [ ] I disclaimer legali sono presenti e corretti

**Authority**:
- [ ] Link interni verso guide di approfondimento papernest.it
- [ ] Citazione di fonti istituzionali (Portale Offerte ARERA, AGCM)
- [ ] Nessuna affermazione non supportata in area YMYL (prezzi, risparmio, convenienz)

**Trust**:
- [ ] CTA compliance: dichiarazione non-partnership presente
- [ ] Prezzi con nota "stima editoriale" (non presentati come ufficiali)
- [ ] Data ultimo aggiornamento visibile (`$IT_today_date$` nel template)
- [ ] Link alle fonti originali delle recensioni funzionanti

### Step 5 — Humanization Audit

Verificare che il contenuto non presenti pattern tipici di AI-generated content:

**Red flags AI**:
- [ ] Frasi troppo simmetriche tra i due fornitori (stessa struttura, parole diverse)
- [ ] Hedging eccessivo ("potrebbe", "in genere", "tendenzialmente" ripetuti)
- [ ] Transizioni generiche ("passiamo ora a", "vediamo quindi", "e' importante notare che")
- [ ] Elenchi con bullet tutti della stessa lunghezza e struttura
- [ ] Assenza di opinione editoriale (tutto neutro, mai una presa di posizione)

**Segnali human positivi** (da verificare che ci siano):
- [ ] Almeno 1 frase con opinione editoriale chiara (es. "in questo caso Enel ha un vantaggio netto")
- [ ] Variazione naturale nella lunghezza dei paragrafi
- [ ] Riferimenti temporali specifici ("ad aprile 2026", "dopo l'ultimo aggiornamento ARERA")
- [ ] Connettivi colloquiali italiani appropriati (non "inoltre" e "pertanto" ripetuti)
- [ ] Almeno 1 dettaglio che solo chi ha esperienza nel settore conoscerebbe

**Se la humanization e' insufficiente** (score < 70 su questa dimensione):
- Produrre una lista di interventi specifici con testo suggerito
- Segnalare le frasi da riscrivere con il motivo
- Suggerire punti dove inserire osservazioni editoriali first-hand

### Step 6 — Technical Micro-Audit

Controlli rapidi HTML (non un audit tecnico completo):
- [ ] Heading hierarchy: un solo H2 principale, H3 per sottosezioni
- [ ] Alt text su immagini/SVG (aria-label sui radar chart)
- [ ] No CSS/JS inline che rompa su WP (verificare `setTimeout` wrap)
- [ ] Placeholder `$IT_*$` tutti intatti
- [ ] Responsive: media queries `@768px` presenti per tutti i componenti
- [ ] Link `rel="noopener noreferrer"` su tutti i link esterni

## Output

### Report Audit (file markdown)

```
# Pre-Publication Audit: [Nome Pagina]
Data: YYYY-MM-DD
URL target: papernest.it/luce-gas/compara/[slug]/

## Verdetto: READY / NOT READY
Score: XX/100
- Keyword: XX/100
- Content Quality: XX/100
- Information Gain: XX/100
- E-E-A-T: XX/100
- Humanization: XX/100

## Fix bloccanti (CRITICAL)
1. [Descrizione] → [Fix suggerito con testo concreto]

## Miglioramenti consigliati (WARNING)
1. [Descrizione] → [Fix suggerito]

## Note (INFO)
1. [Osservazione]

## Keyword Coverage
| Keyword | Volume | Sezione | Stato |
|---------|--------|---------|-------|
| ... | ... | ... | ... |

## Information Gain Assessment
[Cosa la pagina aggiunge vs competitor, cosa manca]

## Humanization Interventions
[Lista frasi da riscrivere con motivo e testo suggerito, se necessario]
```

Salvare il report come `AUDIT_REPORT.md` nella cartella della pagina.

## QA Gates

- [ ] Export GSC e Ahrefs letti e analizzati (non saltati)
- [ ] Ogni finding ha severity + fix concreto (non generico)
- [ ] Information Gain valutato contro competitor reali (non ipotizzati)
- [ ] Humanization check eseguito su INTRO e TESTO separatamente
- [ ] Score calcolato con i pesi corretti (non a occhio)
- [ ] Verdetto coerente: CRITICAL present → NOT READY, indipendentemente dallo score
- [ ] Nessun placeholder `$IT_*$` modificato o rimosso
- [ ] Report salvato come `AUDIT_REPORT.md` nella cartella pagina
