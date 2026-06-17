# Source log

Data generazione: 2026-05-06

## Fonti locali consultate

- `SKILL.md`
- `guardrails/review-page-guardrails.md`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comments-input-format.md`
- `references/scoring-method.md`
- `references/offers-source-guidelines.md`
- `references/loghi_fornitori_wordpress.md`
- `references/provider-assets.md`
- `references/content-data-guidelines.md`
- `data/clustered/commenti_enel_cluster.md`

## Fonti web consultate

- Papernest, pagina offerte Enel: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/
- Papernest, Enel Fix Luce e Gas: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/fix-luce-gas/
- Papernest, Enel Fix Web Luce e Gas: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/fix-web-luce-gas/

## Note

- Papernest dichiara che non e' partner di Enel nella pagina offerte consultata.
- Le condizioni economiche sono dati instabili: verificare nuovamente le schede offerta prima della messa online.

## Run Enel cluster e scoring - 2026-05-21

Fonti locali usate:

- `data/raw/commenti social fornitori - ENEL.csv`
- `runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx`
- `instructions/linee_guida_clustering_commenti_fornitori.md`
- `instructions/linee_guida_sentiment_fornitori.md`
- `instructions/metodo_punteggio_commenti_operativo.md`
- `references/comments-input-format.md`
- `references/scoring-method.md`

Output prodotti:

- `runs/enel/clustering/enel_clustering_export_v1.*`
- `runs/enel/sentiment/enel_sentiment_per_commento_v2.*`
- `runs/enel/scoring/enel_score_cluster_v1.*`
- `runs/enel/scoring/punteggio_finale_enel_v1.*`

Note:

- Nessuna fonte web e' stata consultata per questa run.
- Il CSV non contiene date commento: recenza impostata a `r_i = 0.80`.
- I commenti con riferimento a Wattene sono stati esclusi dal calcolo come previsto dalla guida sentiment.

<!-- BEGIN ENEL_HTML_GENERATION_V1 -->
## Run Enel HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/enel/scoring/punteggio_finale_enel_v1.json`
- `runs/enel/sentiment/enel_sentiment_per_commento_v2.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/fix-luce-gas/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/fix-web-luce-gas/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/flex-luce/

Note:

- Le offerte e i prezzi sono dati instabili: le schede Papernest aperte nella run indicano consultazione prezzi al 20/05/2026 e validità condizioni fino al 27/05/2026 dove specificato.
- Il comparatore conserva 12 provider totali e usa Enel come provider principale.
<!-- END ENEL_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_CLUSTER_SCORING_V1 -->
## Dolomiti Energia - analisi commenti v1

- Data run: 2026-05-18
- Fonte commenti: `data/raw/commenti social fornitori - DOLOMITI.csv`
- Export clustering: `runs/dolomiti/clustering/dolomiti_clustering_export_v1_readable.xlsx`
- Export sentiment: `runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v1_readable.xlsx`
- Export scoring: `runs/dolomiti/scoring/dolomiti_score_cluster_v1_readable.xlsx`
- Summary finale: `runs/dolomiti/scoring/punteggio_finale_dolomiti_v1.json`
<!-- END DOLOMITI_CLUSTER_SCORING_V1 -->

<!-- BEGIN SORGENIA_V2_SOURCE_LOG -->
## Sorgenia v2 - source log

- Input commenti: `data/raw/commenti social fornitori - SORGENIA.csv`.
- Export clustering: `runs/sorgenia/clustering/sorgenia_clustering_export_v2.*`.
- Export sentiment: `runs/sorgenia/sentiment/sorgenia_sentiment_per_commento_v2.*`.
- Export scoring: `runs/sorgenia/scoring/sorgenia_score_cluster_v2.*` e `runs/sorgenia/scoring/punteggio_finale_sorgenia_v2.*`.
- Template HTML non copiati o modificati in questa fase.
<!-- END SORGENIA_V2_SOURCE_LOG -->

<!-- BEGIN SORGENIA_HTML_GENERATION_V1 -->
## Run Sorgenia HTML - 2026-05-18

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/sorgenia/scoring/punteggio_finale_sorgenia_v2.json`
- `runs/sorgenia/sentiment/sorgenia_sentiment_per_commento_v2.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `assets/data/internal-linking-database.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/sorgenia/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/sorgenia/offerte/next-energy-sunlight/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa Sorgenia come provider principale.
<!-- END SORGENIA_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_HTML_GENERATION_V1 -->
## Run Dolomiti HTML - 2026-05-19

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/dolomiti/scoring/punteggio_finale_dolomiti_v2.json`
- `runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v2.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/dolomiti-energia/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/dolomiti-energia/flex-24-gas/
- https://www.dolomitienergia.it/offerte-casa.html
- https://www.dolomitienergia.it/offerte-casa/luce/placet-fisso.html

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa Dolomiti come provider principale.
- Il logo Dolomiti usa l'asset WordPress/Papernest `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/36/2024/12/img-src-4.png`.
<!-- END DOLOMITI_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_CLUSTER_SCORING_V2 -->
## Dolomiti Energia - analisi commenti v2

- Data run: 2026-05-19
- Fonte commenti: `data/raw/commenti social fornitori - DOLOMITI.csv`
- Export clustering: `runs/dolomiti/clustering/dolomiti_clustering_export_v2_readable.xlsx`
- Export sentiment: `runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v2_readable.xlsx`
- Export scoring: `runs/dolomiti/scoring/dolomiti_score_cluster_v2_readable.xlsx`
- Summary finale: `runs/dolomiti/scoring/punteggio_finale_dolomiti_v2.json`
- Note: nessuna fonte web consultata per la nuova analisi commenti; le fonti web offerte restano quelle già loggate nella sezione HTML Dolomiti.
<!-- END DOLOMITI_CLUSTER_SCORING_V2 -->

<!-- BEGIN EDISON_CLUSTER_SCORING_V1 -->
## Edison - analisi commenti v1

- Data run: 2026-05-21
- Fonte commenti: `data/raw/commenti social fornitori - EDISON.csv`
- Export clustering: `runs/edison/clustering/edison_clustering_export_v1_readable.xlsx`
- Export sentiment: `runs/edison/sentiment/edison_sentiment_per_commento_v1_readable.xlsx`
- Export scoring: `runs/edison/scoring/edison_score_cluster_v1_readable.xlsx`
- Summary finale: `runs/edison/scoring/punteggio_finale_edison_v1.json`
- Fonti locali consultate: `SKILL.md`, `guardrails/review-page-guardrails.md`, `references/comments-input-format.md`, `references/scoring-method.md`, `instructions/linee_guida_clustering_commenti_fornitori.md`, `instructions/linee_guida_sentiment_fornitori.md`, `instructions/metodo_punteggio_commenti_operativo.md`.
- Note: nessuna fonte web consultata; template HTML non copiati o modificati.
<!-- END EDISON_CLUSTER_SCORING_V1 -->

<!-- BEGIN OCTOPUS_HTML_GENERATION_V1 -->
## Run Octopus Energy HTML - 2026-05-19

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/octopus/scoring/punteggio_finale_octopus_v2_raw.json`
- `runs/octopus/sentiment/octopus_sentiment_per_commento_v6_raw.csv`
- `runs/octopus/clustering/octopus_clustering_export_v2_raw.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `references/italian-proofreader.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/fissa-12m/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/octopus-flex/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/octopus-energy/recensioni/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa Octopus Energy come provider principale.
<!-- END OCTOPUS_HTML_GENERATION_V1 -->

<!-- BEGIN PLENITUDE_CLUSTER_SCORING_V1 -->
## Plenitude - analisi commenti v1

- Input raw: `data/raw/commenti social fornitori - PLENITUDE.csv`
- Supporto clustering legacy: `.claude/worktrees/interesting-chatterjee-7e7687/plenitude_commenti_cluster.md`
- Output clustering: `runs/plenitude/clustering/plenitude_clustering_export_v1.*`
- Output sentiment: `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.*`
- Output scoring: `runs/plenitude/scoring/plenitude_score_cluster_v1.*` e `runs/plenitude/scoring/punteggio_finale_plenitude_v1.*`
<!-- END PLENITUDE_CLUSTER_SCORING_V1 -->

<!-- BEGIN A2A_HTML_GENERATION_V1 -->
## Run A2A HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/a2a/scoring/punteggio_finale_a2a_v1.json`
- `runs/a2a/sentiment/a2a_sentiment_per_commento_v1.csv`
- `runs/a2a/clustering/a2a_clustering_export_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `references/editorial-writing-guidelines.md`
- `references/italian-proofreader.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/click/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/start-luce/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/smart-casa/

Note:

- A2A non è partner Papernest nelle pagine consultate: le card usano CTA `Scopri di più`, non CTA telefonica partner.
- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa A2A come provider principale.
<!-- END A2A_HTML_GENERATION_V1 -->

<!-- BEGIN EDISON_HTML_GENERATION_V1 -->
## Run Edison HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/edison/scoring/punteggio_finale_edison_v1.json`
- `runs/edison/sentiment/edison_sentiment_per_commento_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/world-plus/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/dynamic-luce/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/web-gas/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Papernest dichiara nella pagina offerte che non è partner di Edison.
- Il comparatore conserva 12 provider totali e usa Edison come provider principale.
<!-- END EDISON_HTML_GENERATION_V1 -->

<!-- BEGIN ESTRA_HTML_GENERATION_V1 -->
## Run Estra HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/estra/scoring/punteggio_finale_estra_v1.json`
- `runs/estra/sentiment/estra_sentiment_per_commento_v1.csv`
- `runs/estra/clustering/estra_clustering_export_v1.csv`
- `reports/riepilogo_punteggi_fornitori_2026-05-22.md`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/estra/
- https://www.estra.it/offerte-luce-gas-casa/fissa-luce/
- https://www.estra.it/offerte-luce-gas-casa/fissa-gas/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa Estra come provider principale.
<!-- END ESTRA_HTML_GENERATION_V1 -->

<!-- BEGIN ACEA_HTML_GENERATION_V1 -->
## Run Acea HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/acea/scoring/punteggio_finale_acea_v1.json`
- `runs/acea/sentiment/acea_sentiment_per_commento_v1.csv`
- `runs/acea/clustering/acea_clustering_export_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/energia-fix/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/sprint-web/
- https://www.aceaenergia.it/offerte-casa/acea-energia-sprint-web
- https://www.aceaenergia.it/offerte-casa/acea-fix

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 12 provider totali e usa Acea come provider principale.
- Il logo Acea usa l'asset WordPress/Papernest `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/05/acea_logo.svg.png`.
<!-- END ACEA_HTML_GENERATION_V1 -->

<!-- BEGIN HERA_HTML_GENERATION_V1 -->
## Run Hera HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/hera/scoring/punteggio_finale_hera_v3.json`
- `runs/hera/sentiment/hera_sentiment_per_commento_v3.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/hera/offerte/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Papernest dichiara nella pagina offerte che non è partner di Hera.
- Il comparatore conserva 12 provider totali e usa Hera come provider principale.
<!-- END HERA_HTML_GENERATION_V1 -->

<!-- BEGIN PLENITUDE_HTML_GENERATION_V1 -->
## Run Eni Plenitude HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/plenitude/scoring/punteggio_finale_plenitude_v1.json`
- `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-smart/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/trend-casa/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/

Note:

- Le offerte e i prezzi sono dati instabili: le schede Papernest consultate nella run riportano prezzi e stime visibili al 22/05/2026, da riverificare prima della pubblicazione.
- Il comparatore conserva 12 provider totali e usa Eni Plenitude come provider principale.
<!-- END PLENITUDE_HTML_GENERATION_V1 -->

<!-- BEGIN IREN_HTML_GENERATION_V1 -->
## Run Iren HTML - 2026-05-26

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/iren/scoring/punteggio_finale_iren_v4.json`
- `runs/iren/sentiment/iren_sentiment_per_commento_v4.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/no-stress-luce/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/10x3-luce-variabile/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/web-self-luce/

Note:

- Le offerte e i prezzi sono dati instabili: la pagina Papernest consultata nella run pubblica le offerte Iren di maggio 2026 e riporta ultima modifica 27 aprile 2026.
- Il comparatore conserva 12 provider totali e usa Iren come provider principale.
<!-- END IREN_HTML_GENERATION_V1 -->

<!-- BEGIN ILLUMIA_HTML_GENERATION_V1 -->
## Run Illumia HTML - 2026-05-22

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/illumia/scoring/punteggio_finale_illumia_v1.json`
- `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `reports/riepilogo_punteggi_fornitori_2026-05-22.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/luce-flex/
- https://www.illumia.it/wp-content/uploads/2026/04/CE-ILLUMIA-PREZZO-GARANTITO-LUCE-36.pdf

Note:

- Illumia usa la variante partner: badge `Partner Papernest` e CTA telefonica `02 94 75 68 03`.
- Il comparatore conserva 12 provider totali e usa Illumia come provider principale.
<!-- END ILLUMIA_HTML_GENERATION_V1 -->

<!-- BEGIN IREN_CLUSTER_SCORING_V4 -->
## Iren - analisi commenti v4

- Data run: 2026-05-26
- Fonte commenti: `data/raw/commenti social fornitori - IREN.csv`
- Export clustering: `runs/iren/clustering/iren_clustering_export_v4_readable.xlsx`
- Export sentiment: `runs/iren/sentiment/iren_sentiment_per_commento_v4_readable.xlsx`
- Export scoring: `runs/iren/scoring/iren_score_cluster_v4_readable.xlsx`
- Summary finale: `runs/iren/scoring/punteggio_finale_iren_v4.json`
<!-- END IREN_CLUSTER_SCORING_V4 -->

<!-- BEGIN ENGIE_HTML_GENERATION_V1 -->
## Run ENGIE HTML - 2026-05-26

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/engie/scoring/punteggio_finale_engie_v6.json`
- `runs/engie/clustering/engie_clustering_export_v6.csv`
- `runs/engie/sentiment/engie_sentiment_per_commento_v6.csv`
- `data/raw/commenti social fornitori - ENGIE.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `references/internal-linking-guidelines.md`

Fonti web consultate per offerte:

- https://www.engie.it/casa/offerte-luce-gas/energia-puntofisso-12mesi/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/puntofisso-12m/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/vedochiaro/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/

Note:

- ENGIE usa la variante partner: badge `Partner Papernest` e CTA telefonica `02 94 75 68 03`.
- La card offerta usa Energia PuntoFisso 12 Mesi, con prezzi ufficiali ENGIE verificati il 26/05/2026 e stima mensile Papernest per confronto omogeneo.
- Il comparatore conserva 14 provider totali e usa ENGIE come provider principale.
<!-- END ENGIE_HTML_GENERATION_V1 -->

<!-- BEGIN MAGIS_HTML_GENERATION_V1 -->
## Run Magis HTML - 2026-05-26

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/magis/scoring/punteggio_finale_magis_v3.json`
- `runs/magis/sentiment/magis_sentiment_per_commento_v3.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/magis-energia/
- https://www.papernest.it/luce-gas/compara/offerte-luce/
- https://www.papernest.it/luce-gas/compara/offerte-luce-gas/
- https://www.magisenergia.it/it/casa/luce
- https://www.magisenergia.it/it/casa/gas/mia-gas-fix

Note:

- Le offerte e i prezzi sono dati instabili: le pagine Papernest consultate nella run pubblicano offerte Magis di maggio 2026.
- Il comparatore conserva 14 provider totali e usa Magis come provider principale.
<!-- END MAGIS_HTML_GENERATION_V1 -->

<!-- BEGIN NEN_CLUSTER_SCORING_V1 -->
## NeN - analisi commenti v1

- Data run: 2026-06-05
- Fonte commenti: `data/raw/commenti social fornitori - NeN.csv`
- Export clustering: `runs/nen/clustering/nen_clustering_export_v1_readable.xlsx`
- Export sentiment: `runs/nen/sentiment/nen_sentiment_per_commento_v1_readable.xlsx`
- Export scoring: `runs/nen/scoring/nen_score_cluster_v1_readable.xlsx`
- Summary finale: `runs/nen/scoring/punteggio_finale_nen_v1.json`
<!-- END NEN_CLUSTER_SCORING_V1 -->
