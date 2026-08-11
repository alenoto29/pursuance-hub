## Context

`work/seo/serp-ranking/` risponde a "dove sta papernest.it": un dominio noto, geo IT hardcoded, paginazione fino a rank 100 per inseguire *noi*, storia longitudinale in `data/runs/`. Qui l'obiettivo è invertito: dato un keyword-set di un verticale (76 kw ES sul mercato "alarmas para casa"), scoprire **chi sono i main actor** e uscire con URL e keyword pronte da incollare in Ahrefs, dove Alessandro leggerà manualmente traffico, volumi e traffic value.

Vincoli noti:
- Serper.dev è già la fonte SERP scelta e pagata (ADR-equivalente in `openspec/changes/add-serp-ranking-report/`; DIY scraping e Firecrawl già scartati — non si ri-discute).
- 1 credito = 1 pagina SERP (~10 organici).
- Ahrefs non ha API disponibile in questo setup: il passaggio volumi/traffico è **manuale via UI**. Il tool deve ottimizzare per il copia-incolla, non per l'integrazione.
- Il working tree ha `serp-ranking/keywords.txt` sovrascritto con le kw ES: va ripristinato prima di qualsiasi commit, altrimenti la serie storica IT si spezza.

## Goals / Non-Goals

**Goals:**
- Da un file di keyword → snapshot SERP immutabile datato, geo/lingua configurabili.
- Leaderboard domini deterministica: chi domina, su quante kw, con che posizione mediana, con che visibility score.
- Vista URL-level: ogni URL, le kw che si prende, la posizione — con copia singola e copia bulk.
- Export su file (`urls.txt`, `keywords.txt`) dimensionati per i limiti di incolla di Ahrefs.
- Separare gli attori per tipo, così "chi domina" non mescola Securitas Direct con Amazon con un comparatore.
- Report un-file, apribile da `file://`, condivisibile.

**Non-Goals:**
- Tracking settimanale / trend: è analisi one-shot rieseguibile, non un tracker (quello è `serp-ranking`).
- Trattare papernest.es come "noi": nessun dominio privilegiato.
- Chiamare API Ahrefs o scrapare Ahrefs.
- Volumi da fonti terze (DataForSEO, Keywords Everywhere): numeri diversi da quelli Ahrefs che userà dopo, costo extra, confusione.
- Clustering semantico LLM delle keyword: v1 usa il `Parent Keyword` di Ahrefs e il raggruppamento per URL, entrambi deterministici.
- Traffico e traffic value per URL: restano lettura manuale in Ahrefs, alimentata dagli export.
- Catturare AI Overview / SERP feature non organiche.

## Decisions

### 1. Progetto separato, codice copiato non importato
`work/seo/serp-landscape/` autonomo. La logica Serper (`fetch_page`, retry, `domain_of`) viene **copiata** da `serp-ranking/run.py` e adattata, non importata.
*Perché:* i due divergono su geo, profondità di paginazione, obiettivo e forma dello snapshot. Un modulo condiviso creerebbe accoppiamento su ~40 righe di HTTP wrapper e imporrebbe modifiche a un tracker che gira in produzione settimanale. Costo del duplicato: se cambia l'API Serper vanno toccati due file — accettabile e annotato nel CLAUDE.md locale.
*Alternativa scartata:* keyword-set multipli dentro `serp-ranking` → avrebbe richiesto refactor di un progetto funzionante e mischiato due modelli dati (longitudinale vs one-shot).

### 2. Profondità: 2 pagine fisse (top-20), niente inseguimento
Senza un dominio da trovare non c'è motivo di paginare fino a 100: chi sta a pagina 4 non è un main actor. 2 pagine × 76 kw = 152 crediti ≈ $0.05 per run.
*Trade-off:* si perde chi sta rank 21-100. Accettato: è esattamente il segnale che non serve.

### 3. Visibility score = CTR-weighted **e** pesato per volume; value share come seconda metrica
I volumi Ahrefs esistono già per l'intero set (76/76 match), quindi il peso per volume è v1, non un'estensione futura.
```
weight(pos) = CTR curve:  1→0.28  2→0.15  3→0.10  4→0.07  5→0.05
                          6→0.04  7→0.03  8→0.025 9→0.02 10→0.018
                          11-20 → 0.01 lineare decrescente a 0.004

traffic_share(domain) = Σ  weight(pos) × volume(kw)          → traffico stimato presidiato
value_share(domain)   = Σ  weight(pos) × volume(kw) × cpc(kw) → valore commerciale presidiato
presence(domain)      = Σ  weight(pos)                        → presidio grezzo, kw-count-driven
```
Tutte e tre normalizzate a 100 sul leader. La curva CTR è una costante nominata in `analyze.py`, non configurabile (fine-tuning arbitrario renderebbe i run incomparabili).

**`traffic_share` è la metrica primaria del report**; `presence` resta visibile accanto perché il *delta* fra le due è diagnostico: chi ha `presence` alta e `traffic_share` bassa vive di coda lunga, chi ha l'opposto possiede le teste. `value_share` esiste perché il CPC nel set varia 4× (`alarmas hogar` 6,00 € su 2.500 vol vs `alarmas para casa` 2,50 € su 7.900): il dominio che porta più traffico non è necessariamente quello che presidia il traffico che vale.

*Distribuzione reale del set:* 36.700 ricerche/mese totali, la prima kw da sola vale il 21,5%, le prime 12 il 58%, e 13 kw stanno sotto 50/mese. Senza pesatura, quelle 13 code (fra cui `alarmas para casa amazon`, `alarmas tuya`, il typo `alarmas para cas`) avrebbero contato quanto la testa.

### 3b. Import volumi: CSV Ahrefs come input di primo livello
`data/volumes/<set>__ahrefs-<YYYY-MM-DD>.csv`, export Keywords Explorer in **UTF-16 LE, tab-separated, campi quotati** (va letto con `encoding="utf-16"` e `delimiter="\t"`; con l'encoding sbagliato non fallisce, produce mojibake — vedi Gotchas). Colonne consumate: `Keyword`, `Volume`, `CPC`, `Difficulty`, `Parent Keyword`, `Traffic potential`, `Intents`, `SERP Features`. Il resto è ignorato.

Join sul testo esatto della keyword. `keywords.txt` resta la fonte di verità di *cosa interrogare*; il CSV arricchisce. Ogni mismatch in entrambe le direzioni è un **errore bloccante con la lista delle keyword orfane**, non un warning: una kw senza volume peserebbe 0 e sparirebbe silenziosamente dall'aggregato.

### 3c. Clustering per Parent Keyword, non semantico
Ahrefs fornisce `Parent Keyword` già calcolato: raggruppamento deterministico, gratuito, coerente con lo strumento in cui Alessandro guarderà i dati dopo. Sostituisce il clustering semantico scartato nei Non-Goals. Il report mostra i topic per volume aggregato di cluster e chi li presidia.

`Traffic potential` **non è sommabile**: è una proprietà del parent, ripetuta su ogni kw figlia. Va deduplicata per `Parent Keyword` prima di qualsiasi somma, altrimenti si gonfia di un fattore pari alla dimensione del cluster.

### 4. Tre livelli di aggregazione, tutti nello stesso report
- **Dominio**: visibility, coverage (`kw dove compare / kw totali`), posizione mediana, n° di #1, tipo attore.
- **URL**: URL normalizzato, dominio, n° kw, posizione migliore/mediana, lista kw servite, visibility della singola pagina.
- **Keyword**: per ogni kw i top-10 con dominio+URL, per ispezione puntuale.

### 5. Normalizzazione URL per la deduplicazione
`scheme://host/path` in minuscolo, `www.` rimosso dall'host per il **dominio** ma mantenuto nell'URL copiabile (Ahrefs accetta entrambi), query string e fragment **rimossi**, trailing slash rimosso salvo root.
*Perché:* senza questo, `/alarmas?utm=x` e `/alarmas/` diventano due "pagine" e il conteggio kw per URL si sbriciola proprio dove serve preciso.
*Rischio residuo:* siti che usano la query string come routing reale (`?page=`). Raro nel verticale; se emerge, eccezione esplicita in config.

### 6. Tipizzazione attori: lista curata + fallback, mai indovinata a runtime
`references/actor-types.json` mappa dominio → `vendor | comparator | marketplace | media | installer | other`. Domini non mappati → `unclassified`, e il report li elenca in un blocco "da classificare" ordinato per visibility, così la lista si arricchisce dove conta.
*Perché non euristiche/LLM:* la classificazione entra in decisioni strategiche ("chi posso attaccare"); deve essere stabile tra run e ispezionabile, non probabilistica.

### 7. Copia URL: `navigator.clipboard` con fallback obbligatorio
Il report gira da `file://`, che **non è secure context**: `navigator.clipboard` non è garantito. Ogni bottone copia prova `navigator.clipboard.writeText`, e in caso di fallimento/assenza usa una `<textarea>` nascosta + `document.execCommand('copy')`; se anche quello fallisce, mostra il testo selezionato in un box pronto per Cmd+C.
Bulk copy chunkato in **blocchi da 200 URL** (limite pratico Ahrefs Batch Analysis), con etichetta "blocco 1/N".

### 8. Export su file oltre ai bottoni
`exports/<YYYY-MM-DD>/urls.txt` (uno per riga, ordinati per visibility discendente) e `exports/<YYYY-MM-DD>/keywords.txt` (il keyword-set pulito, per Keywords Explorer). I bottoni servono il flusso veloce; i file servono quando Ahrefs vuole un upload o quando il report è chiuso.

### 9. Segmentazione per intento di query
Il keyword-set contiene query brand/retailer (`alarmas para casa amazon`, `... leroy merlin`, `alarmas tuya`) che tirano dentro marketplace. `config.json` porta una lista `brand_terms`; ogni kw viene taggata `brand_bearing: true/false` e il report offre la leaderboard su **tutte le kw** e su **sole kw generiche**. Nessuna kw viene esclusa dalla raccolta.
*Nota post-volumi:* tutte e tre queste kw stanno sotto 50 ricerche/mese, quindi con la pesatura per volume la distorsione è già quasi annullata. La segmentazione resta perché costa nulla e perché il tag va comunque calcolato per set futuri dove la coda brand potrebbe essere pesante.

### 10. Snapshot immutabile, analisi rigenerabile
`data/runs/<YYYY-MM-DD>__<set-name>.json` è la sola fonte di verità e non si edita. `analyze.py` legge uno snapshot e rigenera report ed export **senza consumare crediti**: si può iterare su score, tipizzazione e segmentazione a costo zero.

## Risks / Trade-offs

- **[Risolto: leaderboard senza volumi]** Rischio originale — un dominio che presidia 40 code lunghe avrebbe battuto chi possiede le teste. I volumi Ahrefs sono arrivati prima del run e la pesatura è in v1 (Decisione 3). Resta l'obbligo di mostrare `presence` accanto a `traffic_share`: il delta fra le due è il segnale, non un dettaglio.
- **[Ora il rischio #1: join volumi silenziosamente parziale]** Una keyword presente in `keywords.txt` ma assente dal CSV pesa 0 e sparisce dall'aggregato senza rumore — proprio come la vecchia leaderboard non pesata, ma peggio perché sembra pesata. Basta un accento (`alarma hogareña`, `cámaras y alarmas`) o uno spazio doppio per rompere il join. → *Mitigazione:* mismatch = errore bloccante con lista delle orfane in entrambe le direzioni, mai warning. Oggi il match è 76/76: va ri-verificato a ogni cambio di keyword-set.
- **[Volumi datati]** I volumi Ahrefs sono una media a 12 mesi con `Last Update` del 09/08/2026, e le alarmas hanno stagionalità (il campo `SV trend` mostra oscillazioni ~6.700–9.300 sulla testa). Un run di gennaio pesato su volumi di agosto sbaglia i pesi relativi. → *Mitigazione:* il CSV volumi porta la data nel nome, il report la stampa, e un delta > 90 giorni fra volumi e snapshot SERP genera un avviso in testa.
- **[`Traffic potential` sommato = numero inventato]** È una proprietà del `Parent Keyword` replicata su ogni figlia: sommarla sulle 76 righe gonfia di un fattore pari alla dimensione media dei cluster. → *Mitigazione:* dedup obbligatoria per parent prima di ogni somma, con test dedicato.
- **[Traffic value di Ahrefs ≠ valore di questa opportunità]** Il traffic value di una pagina somma il CPC di **tutte** le kw per cui ranka, incluse quelle fuori dal nostro set. Una pagina pilastro può mostrare €40k di valore di cui il nostro verticale è una frazione. → *Mitigazione:* nel `CLAUDE.md` locale la lettura corretta è documentata: incrociare sempre traffic value con il n° di kw *del nostro set* servite da quell'URL (che il report fornisce).
- **[Uno snapshot = un momento]** SERP volatile, personalizzata, con variazione geografica interna alla Spagna. Un singolo run non distingue posizione stabile da rumore. → *Mitigazione:* run rieseguibile e datato; se una decisione dipende da un dominio borderline, si rilancia a distanza di giorni e si confrontano due snapshot (il formato lo permette, il tool non lo automatizza in v1).
- **[Stesso gruppo, domini diversi]** Nel verticale alarmas ES esistono marchi con più proprietà web e brand co-owned. La leaderboard per dominio li conta separati e sottostima i gruppi. → *Mitigazione:* `actor-types.json` porta un campo opzionale `group`; il report mostra il rollup di gruppo quando presente. Popolarlo è lavoro manuale incrementale.
- **[`unclassified` che resta vuoto di senso]** Se nessuno cura `actor-types.json`, la vista per tipo diventa inutile. → *Mitigazione:* il blocco "da classificare" è ordinato per visibility: bastano i primi 10-15 domini per coprire quasi tutto il segnale.
- **[Duplicazione codice Serper]** Due copie di `fetch_page` divergeranno. → *Mitigazione:* accettato per disaccoppiamento (Decisione 1), annotato in `serp-landscape/CLAUDE.md` § Gotchas.
- **[Ripristino keywords.txt dimenticato]** Se si committa il working tree com'è, `serp-ranking` perde le 107 kw IT e la storia in `data/runs/` diventa incomparabile. → *Mitigazione:* è il **task 1** di `tasks.md`, prima di qualsiasi codice nuovo.

## Migration Plan

1. `git show HEAD:work/seo/serp-ranking/keywords.txt > work/seo/serp-ranking/keywords.txt` — ripristino IT.
2. Le 76 kw ES vanno in `work/seo/serp-landscape/keywords/es-alarmas.txt`.
2b. L'export Ahrefs da `~/Downloads/google_es_alarma-casa-alarma-casa-si_overview_2026-08-11_13-00-04.csv` va copiato in `data/volumes/es-alarmas__ahrefs-2026-08-11.csv` (resta UTF-16, non riconvertire: il loader lo gestisce).
3. Nessuna migrazione dati: progetto nuovo, nessuno snapshot pregresso da convertire.
4. Rollback: il progetto è isolato in una cartella nuova: `rm -rf work/seo/serp-landscape` non tocca nulla d'altro.

## Open Questions

- Il rollup di gruppo (marchi con più domini) serve da subito o si popola solo se emerge dai primi run? — v1 lo implementa come campo opzionale, non lo popola.
- Il set ES "alarmas" resterà l'unico o il tool servirà altri verticali/mercati? — il design lo assume riutilizzabile (keyword-set nominati, geo in config), ma non aggiunge multi-set nello stesso run.
