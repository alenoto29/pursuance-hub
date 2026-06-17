# Review Pages Pipeline

Questa cartella contiene la skill e i file di lavoro per creare pagine recensioni Papernest basate su commenti social reali.

## Obiettivo

Le pagine recensioni devono mostrare feedback autentici e verificabili da fonti social/community, organizzati per categorie tematiche e collegati a un punteggio calcolato in modo coerente.

## Pipeline

Il processo è diviso in due fasi separate.

1. Analisi commenti
   - input Excel o Markdown in `data/raw/` oppure `data/clustered/`
   - clustering con `instructions/linee_guida_clustering_commenti_fornitori.md`
   - sentiment con `instructions/linee_guida_sentiment_fornitori.md`
   - scoring con `instructions/metodo_punteggio_commenti_operativo.md`
   - export in `runs/{fornitore}/`

2. Generazione pagina HTML
   - avviene solo dopo richiesta esplicita
   - usa template canonici in `assets/templates/`
   - usa clustering, sentiment e score già prodotti in `runs/{fornitore}/`
   - produce `output/{fornitore}/intro-{fornitore}.html` e `output/{fornitore}/body-{fornitore}.html`

## Struttura Cartelle

```text
reviews/
  SKILL.md                       # istruzioni principali della skill
  instructions/                  # linee guida operative della pipeline
  references/                    # specifiche pagina, dati, scoring, template
  guardrails/                    # controlli e divieti di generazione
  assets/templates/              # template HTML canonici
  data/raw/                      # input grezzi Excel/Markdown
  data/clustered/                # input già clusterizzati o backup cluster
  runs/{fornitore}/clustering/   # export clustering e audit
  runs/{fornitore}/sentiment/    # export sentiment per commento
  runs/{fornitore}/scoring/      # score cluster e overall per provider
  runs/{fornitore}/page/         # HTML completo storico del fornitore
  runs/_combined/scoring/        # confronti multi-provider e latest score
  output/{fornitore}/            # HTML generato per singolo fornitore
  experiments/                   # prove formula/modelli non operative
  archive/legacy-templates/      # vecchie copie template non canoniche
  vendor/                        # librerie o repo terzi scaricati
  tmp/                           # script e file temporanei di lavoro
```

## Dove Prendere Le Informazioni

| Cosa serve | Dove cercare prima | Note operative |
|---|---|---|
| Template HTML intro/body | `assets/templates/intro-recensioni.html`, `assets/templates/body-recensioni.html` | Sono i template canonici. Copiarli in `output/{fornitore}/` solo quando si genera la pagina. |
| Commenti grezzi | `data/raw/` | Excel o Markdown non clusterizzati. Devono passare da clustering, sentiment e scoring. |
| Commenti già clusterizzati | `data/clustered/` | Da validare con la guida clustering prima dell'uso editoriale. |
| Export clustering per pagina | `runs/{fornitore}/clustering/` | Fonte per decidere in quale H2 mostrare ogni commento. |
| Export sentiment | `runs/{fornitore}/sentiment/` | Fonte per score per commento, label e motivazioni. |
| Score categorie e overall | `runs/{fornitore}/scoring/` oppure `runs/_combined/scoring/` | Fonte per voto intro, barre categoria e confronto tra fornitori. |
| Pagina HTML completa del fornitore | `runs/{fornitore}/page/intro-{fornitore}.html`, `runs/{fornitore}/page/body-{fornitore}.html` | Storico stabile della pagina per quel provider. |
| Screenshot e QA visuale | `runs/{fornitore}/page/screenshots/` | Verifiche browser o immagini di controllo della pagina. |
| Revisione italiano finale | `references/italian-proofreader.md` | Controllo pre-pubblicazione su testo visibile dei file HTML finali. |
| Formula punteggio | `instructions/metodo_punteggio_commenti_operativo.md` | Fonte di verità per il calcolo. |
| Regole clustering | `instructions/linee_guida_clustering_commenti_fornitori.md` | Fonte di verità per assegnare cluster primario/secondario. |
| Regole sentiment | `instructions/linee_guida_sentiment_fornitori.md` | Fonte di verità per assegnare `s_i`. |
| Loghi e competitor | `references/provider-assets.md`, `references/loghi_fornitori_wordpress.md` | Il comparatore deve arrivare a 14 provider totali. |
| Offerte e CTA | `references/offers-source-guidelines.md` | Usare Papernest/sito ufficiale secondo guida. |
| Scrittura editoriale | `references/editorial-writing-guidelines.md` | Tono, varietà frasi, uso dei due punti e anti-ripetizione. |
| Controllo stile italiano | `references/italian-patterns.md`, `references/italian-exemplars.md` | Benchmark di ritmo, connettivi, lunghezza frasi e naturalezza. |
| Controllo AI/spam | `references/spam-ai-detection.md` | Checklist per frasi AI, SEO-spam e pattern troppo uniformi. |
| Pagina generata | `output/{fornitore}/intro-{fornitore}.html`, `output/{fornitore}/body-{fornitore}.html` | Non è input analisi: è deliverable HTML. |
| Link interni | `assets/data/internal-linking-database.md` | Fonte canonica per URL e anchor text interni. |

## Regole Chiave

- Non modificare `assets/templates/` salvo richiesta esplicita.
- Non generare HTML se l'utente ha chiesto solo analisi commenti o scoring.
- Quando generi HTML, aggiorna `output/{fornitore}/` e salva anche una copia nominata in `runs/{fornitore}/page/`.
- Ogni pagina deve usare `14` provider totali nel comparatore: principale + 13 competitor.
- Ogni H2 deve usare commenti dalla categoria corretta; se ha meno di 4 commenti primari, si possono usare commenti con quella categoria come `cluster_secondario`.
- Lo stesso commento non deve comparire in due H2 diversi, salvo dataset insufficiente e conferma esplicita.
- Il rating non è una media semplice: voto complessivo e score categoria seguono la formula operativa in `instructions/metodo_punteggio_commenti_operativo.md`.

## File Principali

- `SKILL.md`: workflow operativo principale.
- `references/page-structure-spec.md`: struttura intro/body e regole commenti per H2.
- `references/comments-input-format.md`: formato input commenti ed export clustering/sentiment.
- `references/scoring-method.md`: riepilogo formula e output scoring richiesti.
- `references/template-map.md`: mappa tecnica dei template HTML.
