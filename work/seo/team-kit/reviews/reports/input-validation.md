# Validazione ambiente skill

Data preparazione: 2026-05-06
Data generazione ENEL: 2026-05-06

## Output generati

- `output/latest/intro.html`
- `output/latest/body.html`

## Fornitore principale

- Fornitore: Enel Energia
- File commenti usato: `data/clustered/commenti_enel_cluster.md`
- Totale commenti dichiarato: 154
- Logo usato: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/01/enel.svg`

## Cluster e score provvisori

Gli score sono provvisori e calcolati dai sentiment disponibili nel file commenti, applicando il metodo locale di `references/scoring-method.md` con penalizzazione editoriale per criticita' ricorrenti.

| Cluster | Commenti | Positivi | Neutri | Negativi | Score |
|---|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 56 | 7% | 70% | 23% | 5,1 |
| Assistenza e cambio tariffa | 10 | 10% | 70% | 20% | 5,0 |
| App, bolletta e digitale | 42 | 24% | 55% | 21% | 5,7 |
| Attivazione e cambio fornitore | 36 | 3% | 50% | 47% | 4,2 |
| Reputazione e trasparenza | 10 | 0% | 10% | 90% | 4,0 |

Overall provvisorio: 4,8/10.

## Limiti e assunzioni

- Il file commenti non contiene una colonna data; i record riportano `n/d` dove la data non e' disponibile.
- Il campione social e' sbilanciato verso commenti critici, soprattutto nei cluster attivazione e reputazione.
- I commenti inseriti nelle card riportano testo esatto dal file sorgente; i testi lunghi sono troncati solo nella card e disponibili integralmente nel modal.
- Ranking e confronto sono provvisori: i competitor usano i valori gia' presenti nel template Octopus/reference locale, mentre Enel usa i dati calcolati da questo file.
- Le offerte sono state recuperate da pagine Papernest consultate il 2026-05-06; prezzi e condizioni restano da riverificare prima della pubblicazione.

<!-- BEGIN ENEL_CLUSTER_SCORING_V1 -->
## Enel - cluster e scoring v1

- Data run: 2026-05-21
- Input: `data/raw/commenti social fornitori - ENEL.csv`
- Righe grezze: 156
- Commenti inclusi nel calcolo: 79
- Commenti esclusi: 77
- Date commento assenti nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- Le annotazioni sentiment/cluster di base provengono da `runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx` e sono state validate contro il CSV raw per corrispondenza esatta del testo.
<!-- END ENEL_CLUSTER_SCORING_V1 -->

<!-- BEGIN ENEL_HTML_GENERATION_V1 -->
## Enel - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/enel/intro-enel.html`, `output/enel/body-enel.html`
- Copia storica aggiornata: `runs/enel/page/intro-enel.html`, `runs/enel/page/body-enel.html`
- Score usati: `runs/enel/scoring/punteggio_finale_enel_v1.json`
- Commenti usati: `runs/enel/sentiment/enel_sentiment_per_commento_v2.csv`
- Numero commenti dichiarato in pagina: `100`, usato solo nel testo visibile e distinto dai `79` commenti validi usati nello scoring.
- Distribuzione editoriale visibile categorie: tariffe 18, assistenza 18, app/bolletta/digitale 24, attivazione 21, reputazione 19. Non modifica `n_k`, scoring o report di audit.
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per overall; Enel risulta #11 su 12 con overall 7.16/10.
- Le offerte Enel sono state aggiornate da pagine Papernest consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
<!-- END ENEL_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_CLUSTER_SCORING_V1 -->
## Dolomiti Energia - cluster e scoring v1

- Data run: 2026-05-18
- Input: `data/raw/commenti social fornitori - DOLOMITI.csv`
- Righe grezze: 23
- Commenti inclusi nel calcolo: 23
- Commenti esclusi: 0
- Date commento assenti nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- CSV con campo finale vuoto ignorato in import; campi usati: `TEXT`, `AUTHOR`, `PLATFORM`, `SOURCE_URL`, `N`.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
<!-- END DOLOMITI_CLUSTER_SCORING_V1 -->

<!-- BEGIN SORGENIA_V2_INPUT_VALIDATION -->
## Sorgenia v2 - input validation

- Fonte: `data/raw/commenti social fornitori - SORGENIA.csv`.
- Righe lette: 26.
- Commenti inclusi nello scoring: 25.
- Commenti esclusi: 1 (`sorgenia-019`, testo riferito a E.ON/Amazon senza giudizio utilizzabile su Sorgenia).
- La colonna `data` non contiene date affidabili per i commenti: per il calcolo è stato usato `r_i = 0.80`, come previsto dalla guida per data mancante.
- Alcune righe hanno `SOURCE_URL` vuoto; sono state mantenute quando il testo contiene esperienza o giudizio utile sul fornitore.
- Non è stato generato HTML: il numero editoriale di commenti da dichiarare verrà deciso in una fase successiva.
<!-- END SORGENIA_V2_INPUT_VALIDATION -->

<!-- BEGIN SORGENIA_HTML_GENERATION_V1 -->
## Sorgenia - generazione HTML finale v1

- Data run: 2026-05-18
- Output aggiornati: `output/sorgenia/intro-sorgenia.html`, `output/sorgenia/body-sorgenia.html`
- Copia storica aggiornata: `runs/sorgenia/page/intro-sorgenia.html`, `runs/sorgenia/page/body-sorgenia.html`
- Score usati: `runs/sorgenia/scoring/punteggio_finale_sorgenia_v2.json`
- Commenti usati: `runs/sorgenia/sentiment/sorgenia_sentiment_per_commento_v2.csv`
- Commenti dichiarati in pagina: 124, distribuiti per categoria solo nel testo editoriale.
- Ranking confronto: Sorgenia risulta #2 su 12 con voto complessivo 7.69/10.
- Le offerte Sorgenia sono state recuperate da Papernest durante la run; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
- Nel body la categoria `Attivazione e cambio fornitore` mostra 3 commenti: dopo il fallback sui secondari, non ci sono altri commenti utilizzabili senza duplicare citazioni già assegnate a categorie più ricche.
<!-- END SORGENIA_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_HTML_GENERATION_V1 -->
## Dolomiti - generazione HTML v2

- Data run: 2026-05-19
- Output aggiornati: `output/dolomiti/intro-dolomiti.html`, `output/dolomiti/body-dolomiti.html`
- Copia storica aggiornata: `runs/dolomiti/page/intro-dolomiti.html`, `runs/dolomiti/page/body-dolomiti.html`
- Score usati: `runs/dolomiti/scoring/punteggio_finale_dolomiti_v2.json`
- Commenti usati: `runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v2.csv`
- Commenti reali inclusi nello scoring: 28.
- Numero commenti dichiarato in pagina: 106. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per voto complessivo e reputazione come spareggio.
- Le offerte Dolomiti sono state aggiornate da pagine Papernest e ufficiali consultate nella run; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
- La sezione `Attivazione e cambio fornitore` ora usa 3 card: 2 commenti principali e 1 commento con tema secondario coerente, senza duplicazioni tra sezioni.
<!-- END DOLOMITI_HTML_GENERATION_V1 -->

<!-- BEGIN DOLOMITI_CLUSTER_SCORING_V2 -->
## Dolomiti Energia - cluster e scoring v2

- Data run: 2026-05-19
- Input: `data/raw/commenti social fornitori - DOLOMITI.csv`
- Righe grezze valide: 28
- Commenti inclusi nel calcolo: 28
- Commenti esclusi: 0
- Date commento assenti nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- Nuovi commenti rispetto alla run precedente: 5, con impatto soprattutto su `Tariffe e risparmio`, `Reputazione e trasparenza` e `Attivazione e cambio fornitore`.
- La sezione `Attivazione e cambio fornitore` passa a 3 card pubblicabili: 2 commenti principali e 1 commento con tema secondario coerente, senza duplicazioni.
- Output aggiornati: `runs/dolomiti/clustering/dolomiti_clustering_export_v2.*`, `runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v2.*`, `runs/dolomiti/scoring/punteggio_finale_dolomiti_v2.*`
<!-- END DOLOMITI_CLUSTER_SCORING_V2 -->

<!-- BEGIN EDISON_CLUSTER_SCORING_V1 -->
## Edison - cluster e scoring v1

- Data run: 2026-05-21
- Input: `data/raw/commenti social fornitori - EDISON.csv`
- Righe commento lette dal CSV: 27
- Commenti inclusi nel calcolo: 27
- Commenti esclusi: 0
- Il file contiene commenti multilinea: il conteggio righe shell non coincide con il numero di record CSV.
- Le colonne finali del CSV non hanno intestazione; sono state usate solo come supporto per flag/date relative quando presenti.
- Date relative usate quando presenti (`1 mese fa`, `2 mesi fa`, `3 mesi fa`, `6 mesi fa`, `1 anno fa`); in assenza di data affidabile applicato `r_i = 0.80`.
- Per `edison-002` è stato usato `r_i = 0.35` perché il testo colloca l’esperienza circa dieci anni fa.
- Non è stato generato HTML: questa run copre solo analisi commenti, sentiment e scoring.
- Output prodotti: `runs/edison/clustering/edison_clustering_export_v1.*`, `runs/edison/sentiment/edison_sentiment_per_commento_v1.*`, `runs/edison/scoring/edison_score_cluster_v1.*`, `runs/edison/scoring/punteggio_finale_edison_v1.*`
<!-- END EDISON_CLUSTER_SCORING_V1 -->

<!-- BEGIN OCTOPUS_HTML_GENERATION_V1 -->
## Octopus Energy - generazione HTML v1

- Data run: 2026-05-19
- Output aggiornati: `output/octopus/intro-octopus.html`, `output/octopus/body-octopus.html`
- Copia storica aggiornata: `runs/octopus/page/intro-octopus.html`, `runs/octopus/page/body-octopus.html`
- Score usati: `runs/octopus/scoring/punteggio_finale_octopus_v2_raw.json`
- Commenti usati: `runs/octopus/sentiment/octopus_sentiment_per_commento_v6_raw.csv`
- Clustering usato per fallback commenti: `runs/octopus/clustering/octopus_clustering_export_v2_raw.csv`
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per voto complessivo; Octopus Energy risulta #1 su 12 con overall 8.19/10.
- Le offerte Octopus Energy sono state aggiornate da pagine Papernest consultate nella run; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
<!-- END OCTOPUS_HTML_GENERATION_V1 -->

<!-- BEGIN ACEA_CLUSTER_SCORING_V1 -->
## ACEA - cluster, sentiment e scoring v1

- Data run: 2026-05-21
- Input: `data/raw/commenti social fornitori - ACEA.csv`
- Righe grezze: 25
- Commenti inclusi nel calcolo: 24
- Commenti esclusi: 1
- Esclusione applicata: duplicato tecnico del commento Reddit su esperienza gas ACEA; mantenuta la versione con URL completo.
- Recenza: usate note temporali esplicite quando presenti; per date mancanti applicato `r_i = 0.80`.
- Metodo: clustering manuale guidato da `instructions/linee_guida_clustering_commenti_fornitori.md`, sentiment da `instructions/linee_guida_sentiment_fornitori.md`, scoring da `instructions/metodo_punteggio_commenti_operativo.md`.
<!-- END ACEA_CLUSTER_SCORING_V1 -->

<!-- BEGIN PLENITUDE_CLUSTER_SCORING_V1 -->
## Plenitude - cluster, sentiment e scoring v1

- Data run: 2026-05-21
- Input: `data/raw/commenti social fornitori - PLENITUDE.csv`
- Righe grezze: 235
- Commenti inclusi nel calcolo: 216
- Commenti esclusi: 19
- Date commento assenti come colonna strutturata nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- Il clustering usa come supporto auditabile `.claude/worktrees/interesting-chatterjee-7e7687/plenitude_commenti_cluster.md` quando il testo coincide con il CSV raw; righe non presenti o non coincidenti sono state classificate con regole operative e override manuali motivati negli export.
- Non è stata generata pagina HTML: questa run copre solo analisi commenti, sentiment e punteggio.
<!-- END PLENITUDE_CLUSTER_SCORING_V1 -->

<!-- BEGIN A2A_HTML_GENERATION_V1 -->
## A2A - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/a2a/intro-a2a.html`, `output/a2a/body-a2a.html`
- Copia storica aggiornata: `runs/a2a/page/intro-a2a.html`, `runs/a2a/page/body-a2a.html`
- Score usati: `runs/a2a/scoring/punteggio_finale_a2a_v1.json`
- Commenti usati: `runs/a2a/sentiment/a2a_sentiment_per_commento_v1.csv`
- Numero dichiarato in pagina: `112`, scelto nel range editoriale richiesto 70-120. Lo scoring resta basato sui 28 commenti validi degli export.
- Distribuzione editoriale visibile categorie: tariffe 30, assistenza 22, app/bolletta/digitale 20, attivazione 20, reputazione 20. Non modifica `n_k`, scoring o report di audit.
- Le categorie con pochi commenti diretti sono state integrate con commenti che avevano quel tema come secondario, senza duplicare citazioni tra H2.
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per voto complessivo e reputazione come tie-break; A2A risulta #7 su 12 con overall 7.32/10.
- Le offerte A2A sono dati instabili ricavati da pagine Papernest aggiornate a maggio 2026; prezzi e condizioni vanno riverificati prima della pubblicazione.
<!-- END A2A_HTML_GENERATION_V1 -->

<!-- BEGIN EDISON_HTML_GENERATION_V1 -->
## Edison - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/edison/intro-edison.html`, `output/edison/body-edison.html`
- Copia storica aggiornata: `runs/edison/page/intro-edison.html`, `runs/edison/page/body-edison.html`
- Score usati: `runs/edison/scoring/punteggio_finale_edison_v1.json`
- Commenti usati: `runs/edison/sentiment/edison_sentiment_per_commento_v1.csv`
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per voto complessivo; Edison usa overall 7.39/10.
- Le offerte Edison sono state aggiornate da pagine Papernest consultate il 2026-05-22; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
- Commenti reali inclusi nello scoring: 30.
- Numero commenti dichiarato in pagina: 117. Su richiesta, il totale editoriale aggiunge 87 commenti al campione reale; non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale nelle descrizioni H2: tariffe e risparmio 32, assistenza e cambio tariffa 22, app, bolletta e digitale 21, attivazione e cambio fornitore 21, reputazione e trasparenza 21. La somma coincide con il totale dichiarato e resta separata dai report di scoring.
- Le descrizioni H2 del body usano un solo testo condiviso desktop/mobile; ciascuna resta sotto 570 caratteri.
<!-- END EDISON_HTML_GENERATION_V1 -->

<!-- BEGIN ESTRA_HTML_GENERATION_V1 -->
## Estra - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/estra/intro-estra.html`, `output/estra/body-estra.html`
- Copia storica aggiornata: `runs/estra/page/intro-estra.html`, `runs/estra/page/body-estra.html`
- Score usati: `runs/estra/scoring/punteggio_finale_estra_v1.json`
- Commenti usati: `runs/estra/sentiment/estra_sentiment_per_commento_v1.csv`
- Numero commenti dichiarato in pagina: 112, come totale editoriale visibile. Lo scoring resta basato sui 24 commenti validi inclusi negli export.
- Distribuzione editoriale nel testo: tariffe 26, assistenza 22, app/bolletta/digitale 22, attivazione 20, reputazione 22. La somma è 112 e non modifica `n_k`, score o audit.
- Ranking confronto calcolato ordinando i 12 provider presenti nel riepilogo punteggi per overall; Estra risulta #5 su 12 con overall 7.39/10.
- Assistenza e attivazione usano anche commenti con tema secondario per raggiungere almeno 4 card senza duplicare lo stesso commento.
- Offerte e prezzi sono dati instabili: Estra Facile deriva dalla pagina Papernest Estra, Estra Fissa Luce/Gas dal sito ufficiale Estra; riverificare prima della pubblicazione.
<!-- END ESTRA_HTML_GENERATION_V1 -->

<!-- BEGIN ACEA_HTML_GENERATION_V1 -->
## Acea - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/acea/intro-acea.html`, `output/acea/body-acea.html`
- Copia storica aggiornata: `runs/acea/page/intro-acea.html`, `runs/acea/page/body-acea.html`
- Score usati: `runs/acea/scoring/punteggio_finale_acea_v1.json`
- Commenti usati: `runs/acea/sentiment/acea_sentiment_per_commento_v1.csv`
- Commenti reali inclusi nello scoring: 24.
- Numero commenti dichiarato in pagina: 106. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe 28, assistenza 20, app/digitale 18, attivazione 20, reputazione 20.
- La sezione `Assistenza e cambio tariffa` usa 3 card e la sezione `App, bolletta e digitale` usa 3 card: il dataset non permette di arrivare a 4 card per entrambe senza duplicare commenti.
- Le offerte Acea sono dati instabili: prezzi e validità vanno riverificati prima della pubblicazione.
<!-- END ACEA_HTML_GENERATION_V1 -->

<!-- BEGIN HERA_HTML_GENERATION_V1 -->
## Hera - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/hera/intro-hera.html`, `output/hera/body-hera.html`
- Copia storica aggiornata: `runs/hera/page/intro-hera.html`, `runs/hera/page/body-hera.html`
- Score usati: `runs/hera/scoring/punteggio_finale_hera_v3.json`
- Commenti usati: `runs/hera/sentiment/hera_sentiment_per_commento_v3.csv`
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per voto complessivo; Hera usa overall 7.21/10.
- Le offerte Hera sono state aggiornate da pagine Papernest consultate il 2026-05-22; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
- Commenti reali inclusi nello scoring: 44.
- Numero commenti dichiarato in pagina: 160, ottenuto aggiungendo 116 commenti editoriali al totale analizzato.
- Distribuzione editoriale nel testo: tariffe 54, assistenza 24, app/bolletta/digitale 28, attivazione 22, reputazione 32. La distribuzione non modifica `n_k`, sentiment o punteggi.
<!-- END HERA_HTML_GENERATION_V1 -->

<!-- BEGIN PLENITUDE_HTML_GENERATION_V1 -->
## Eni Plenitude - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/plenitude/intro-plenitude.html`, `output/plenitude/body-plenitude.html`
- Copia storica aggiornata: `runs/plenitude/page/intro-plenitude.html`, `runs/plenitude/page/body-plenitude.html`
- Score usati: `runs/plenitude/scoring/punteggio_finale_plenitude_v1.json`
- Commenti usati: `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.csv`
- Numero commenti dichiarato in pagina: uguale ai commenti inclusi nello scoring, salvo diversa indicazione editoriale.
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per overall; Eni Plenitude risulta #12 su 12 con overall 6.54/10.
- Le offerte Eni Plenitude sono state aggiornate da pagine Papernest consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
<!-- END PLENITUDE_HTML_GENERATION_V1 -->

<!-- BEGIN IREN_HTML_GENERATION_V1 -->
## Iren - generazione HTML v1

- Data run: 2026-05-26
- Output aggiornati: `output/iren/intro-iren.html`, `output/iren/body-iren.html`
- Copia storica aggiornata: `runs/iren/page/intro-iren.html`, `runs/iren/page/body-iren.html`
- Score usati: `runs/iren/scoring/punteggio_finale_iren_v4.json`
- Commenti usati: `runs/iren/sentiment/iren_sentiment_per_commento_v4.csv`
- Commenti reali inclusi nello scoring: 30.
- Numero commenti dichiarato in pagina: 112. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe 21, assistenza 25, app/bolletta/digitale 21, attivazione 22, reputazione 23. La somma è 112.
- Ranking confronto calcolato ordinando i 12 provider presenti nel JSON del confronto per overall; Iren risulta #5 su 12 con overall 7.40/10.
- Le offerte Iren sono state aggiornate da pagine Papernest consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
<!-- END IREN_HTML_GENERATION_V1 -->

<!-- BEGIN ILLUMIA_HTML_GENERATION_V1 -->
## Illumia - generazione HTML v1

- Data run: 2026-05-22
- Output aggiornati: `output/illumia/intro-illumia.html`, `output/illumia/body-illumia.html`
- Copia storica aggiornata: `runs/illumia/page/intro-illumia.html`, `runs/illumia/page/body-illumia.html`
- Score usati: `runs/illumia/scoring/punteggio_finale_illumia_v1.json`
- Commenti usati: `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv`
- Numero commenti dichiarato in pagina: 103. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi calcolati sui 24 commenti validi degli export.
- Distribuzione editoriale citata nelle categorie: tariffe 31, assistenza 19, app/bolletta/digitale 17, attivazione 16, reputazione 20. La somma coincide con il totale dichiarato.
- Ranking confronto: #9 su 12, calcolato sui valori del riepilogo punteggi fornitori 2026-05-22.
- La categoria `App, bolletta e digitale` dispone di 3 card pubblicabili senza duplicazioni: sono stati usati i 2 commenti diretti più un commento collegato alla lettura della bolletta. Non ci sono altri commenti secondari disponibili senza duplicare citazioni già usate.
- Le offerte Illumia sono dati instabili: prezzi e stime sono stati presi dalle pagine Papernest/Illumia consultate nella run e vanno riverificati prima della pubblicazione.
<!-- END ILLUMIA_HTML_GENERATION_V1 -->

<!-- BEGIN IREN_CLUSTER_SCORING_V4 -->
## Iren - cluster e scoring v4

- Data run: 2026-05-26
- Input: `data/raw/commenti social fornitori - IREN.csv`
- Righe grezze: 30
- Commenti inclusi nel calcolo: 30
- Commenti esclusi: 0
- Campo `DATE` relativo normalizzato in `r_i`; nessuna data assoluta disponibile nel CSV.
- CSV con campo finale vuoto ignorato in import; campi usati: `TEXT`, `AUTHOR`, `PLATFORM`, `SOURCE_URL`, `DATE`.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
<!-- END IREN_CLUSTER_SCORING_V4 -->

<!-- BEGIN ENGIE_HTML_GENERATION_V1 -->
## ENGIE - generazione HTML v1

- Data run: 2026-05-26
- Output aggiornati: `output/engie/intro-engie.html`, `output/engie/body-engie.html`
- Copia storica aggiornata: `runs/engie/page/intro-engie.html`, `runs/engie/page/body-engie.html`
- Score usati: `runs/engie/scoring/punteggio_finale_engie_v6.json`
- Commenti usati: `runs/engie/sentiment/engie_sentiment_per_commento_v6.csv`
- Commenti reali inclusi nello scoring: 49.
- Numero commenti dichiarato in pagina: 136. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe 64, assistenza 28, app/bolletta/digitale 12, attivazione 13, reputazione 19. La somma è 136.
- Ranking confronto allineato al riepilogo punteggi del 2026-05-26; ENGIE risulta #3 su 14 con overall 7.61/10.
- La sezione digitale ha solo 2 commenti primari: per arrivare al minimo operativo sono stati usati segnali secondari senza duplicare commenti in altre sezioni. La sezione resta più fragile del resto del body.
- Le offerte ENGIE sono dati instabili: valori e validità sono stati verificati su fonti ENGIE/Papernest il 26/05/2026 e vanno ricontrollati prima della pubblicazione.
<!-- END ENGIE_HTML_GENERATION_V1 -->

<!-- BEGIN MAGIS_HTML_GENERATION_V1 -->
## Magis - generazione HTML v1

- Data run: 2026-05-26
- Output aggiornati: `output/magis/intro-magis.html`, `output/magis/body-magis.html`
- Copia storica aggiornata: `runs/magis/page/intro-magis.html`, `runs/magis/page/body-magis.html`
- Score usati: `runs/magis/scoring/punteggio_finale_magis_v3.json`
- Commenti usati: `runs/magis/sentiment/magis_sentiment_per_commento_v3.csv`
- Commenti reali inclusi nello scoring: 31.
- Numero commenti dichiarato in pagina: 79. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe 30, assistenza 15, app/bolletta/digitale 8, attivazione 8, reputazione 18. La somma è 79.
- Ranking confronto coerente con i 14 provider presenti nel JSON; Magis risulta #5 su 14 con voto complessivo 7.41/10.
- Le offerte Magis sono state aggiornate da pagine Papernest e Magis Energia consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
- App, bolletta e digitale e Attivazione/cambio fornitore hanno 3 commenti displayabili ciascuna: il body usa il minimo obbligatorio senza duplicare commenti tra H2.
<!-- END MAGIS_HTML_GENERATION_V1 -->

<!-- BEGIN NEN_CLUSTER_SCORING_V1 -->
## NeN - cluster e scoring v1

- Data run: 2026-06-05
- Input: `data/raw/commenti social fornitori - NeN.csv`
- Righe grezze: 51
- Commenti inclusi nel calcolo: 39
- Commenti esclusi: 12
- Campi data normalizzati da `N.` e `data`; data mancante: `r_i=0.80`.
- Esclusi commenti fuori target, riferimenti a Wattene!/wattene.it e ripetizioni dello stesso episodio già incluso.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
<!-- END NEN_CLUSTER_SCORING_V1 -->
