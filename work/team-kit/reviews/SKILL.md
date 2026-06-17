---
name: papernest-review-page-builder
description: Crea o adatta pagine recensioni Papernest per fornitori energia in HTML/Gutenberg replicando il template Octopus Energy, mantenendo struttura, design, cluster, comparatore, CTA e blocchi WordPress.
---

# Papernest Review Page Builder

Usa questa skill quando devi creare, rigenerare o adattare una pagina recensioni Papernest per un nuovo fornitore energia partendo dai template:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`

La missione è replicare la struttura Octopus Energy con un altro fornitore, cambiando contenuti, dati, commenti, offerte, loghi e comparatore senza alterare il design.

## Principio Core

Mantieni il template originale come fonte di verità per layout, proporzioni, classi CSS, responsive behavior e blocchi Gutenberg. Non ricostruire il template da zero: copia i template in output e modifica solo i punti necessari.

La pipeline commenti e la generazione HTML sono due fasi separate:
- se l'utente chiede analisi commenti, produci clustering, sentiment e scoring in `runs/{fornitore}/`;
- genera o aggiorna `output/{fornitore}/intro-{fornitore}.html` e `output/{fornitore}/body-{fornitore}.html` solo quando l'utente lo chiede esplicitamente.

## Input Obbligatori

Prima di generare, verifica di avere:

- nome fornitore principale
- file Excel o Markdown con commenti
- numero di commenti da dichiarare nella pagina HTML come campione editoriale analizzato

Il file commenti può essere:
- non clusterizzato: lista commenti grezzi da processare;
- già clusterizzato: da validare e correggere prima dell'uso editoriale.

Il numero commenti dichiarato nella pagina non modifica scoring e audit: per il punteggio usa sempre il numero reale di commenti validi nell'Excel/export. Distribuisci il numero dichiarato nelle 5 categorie in modo casuale controllato e plausibile, senza cambiare gli score calcolati.

Regole per la distribuzione editoriale del numero dichiarato:
- la somma dei conteggi categoria deve essere esattamente uguale al totale dichiarato dall'utente;
- nessuna categoria deve ricevere `0` commenti;
- evita distribuzioni estreme se non sono motivate dai dati, ad esempio una categoria con quasi tutto il campione e le altre vuote;
- varia leggermente la distribuzione tra fornitori, ma rendila riproducibile quando possibile usando fornitore + totale come base stabile;
- nel testo puoi usare `circa`, `più di`, `quasi` o arrotondamenti leggeri per naturalezza, ma i numeri devono restare coerenti con il totale dichiarato;
- usa questi conteggi solo nel testo visibile della pagina, non in `n_k`, formule, report di punteggio o audit.

Non richiedere come input logo e offerte: recuperali tu usando `references/loghi_fornitori_wordpress.md`, `references/provider-assets.md` e `references/offers-source-guidelines.md`.

Se una categoria ha pochi commenti dopo il clustering, applica prima il fallback editoriale: usa commenti che hanno quella categoria come `cluster_secondario`, senza duplicare lo stesso commento in altri H2. Chiedi integrazione o conferma per procedere con una sezione ridotta solo se il fallback non basta.

## Mappa Fonti Operative

| Dato o asset | Fonte primaria |
|---|---|
| Template HTML intro | `assets/templates/intro-recensioni.html` |
| Template HTML body | `assets/templates/body-recensioni.html` |
| Commenti grezzi ricevuti dall'utente | `data/raw/` |
| Commenti già clusterizzati o backup | `data/clustered/` |
| Export clustering da usare per H2/commenti | `runs/{fornitore}/clustering/` |
| Export sentiment per commento | `runs/{fornitore}/sentiment/` |
| Score categorie e overall provider | `runs/{fornitore}/scoring/` |
| Score multi-provider/latest | `runs/_combined/scoring/` |
| Pagina HTML completa per fornitore | `runs/{fornitore}/page/` |
| Screenshot/verifiche pagina | `runs/{fornitore}/page/screenshots/` |
| Formula punteggio | `instructions/metodo_punteggio_commenti_operativo.md` |
| Guida clustering | `instructions/linee_guida_clustering_commenti_fornitori.md` |
| Guida sentiment | `instructions/linee_guida_sentiment_fornitori.md` |
| Loghi e competitor | `references/provider-assets.md` e `references/loghi_fornitori_wordpress.md` |
| Offerte e link Papernest | `references/offers-source-guidelines.md` |
| Internal linking | `references/internal-linking-guidelines.md` + `assets/data/internal-linking-database.md` |
| HTML generato | `output/{fornitore}/intro-{fornitore}.html` e `output/{fornitore}/body-{fornitore}.html` |

## Reference Da Leggere

Leggi sempre:

1. `guardrails/review-page-guardrails.md`
2. `references/page-structure-spec.md`
3. `references/template-map.md`
4. `references/comments-input-format.md`
5. `references/scoring-method.md`
6. `references/offers-source-guidelines.md`
7. `references/internal-linking-guidelines.md`
8. `references/editorial-writing-guidelines.md`
9. `instructions/linee_guida_clustering_commenti_fornitori.md`
10. `instructions/linee_guida_sentiment_fornitori.md`
11. `instructions/metodo_punteggio_commenti_operativo.md`

Leggi quando serve:

- `references/design-system.md` se tocchi CSS, colori, responsive o componenti visuali.
- `references/loghi_fornitori_wordpress.md` e `references/provider-assets.md` se servono loghi o competitor.
- `references/content-data-guidelines.md` se devi valutare fonti, competitor, commenti, link interni o offerte.
- `references/comment-popup-pattern.md` se inserisci, rigeneri o correggi commenti lunghi con `Scopri di più` e modal.
- `references/italian-proofreader.md` come ultimo controllo sui file HTML già pronti, prima della consegna o pubblicazione.
- `references/editorial-writing-guidelines.md` prima di scrivere intro/body: contiene anche i benchmark locali aggiornati manualmente per Octopus, Dolomiti e Sorgenia.
- `references/italian-patterns.md` e `references/spam-ai-detection.md` quando il testo sembra meccanico, ripetitivo, SEO-spam o troppo generico.
- `references/italian-exemplars.md` solo per confronto stilistico mirato: è lungo, quindi non leggerlo integralmente se basta il riepilogo in `italian-patterns.md`.

## Workflow

1. Valida input e crea una breve lista dei dati mancanti.
   - Preflight minimo prima della generazione HTML: fornitore, file commenti, numero commenti da dichiarare, score disponibili, loghi, 14 provider del confronto, offerte, database link interni e almeno 4 commenti pubblicabili per categoria quando il dataset lo consente.
2. Se i commenti non sono già clusterizzati, assegna ogni commento a uno dei 5 cluster usando `instructions/linee_guida_clustering_commenti_fornitori.md`.
3. Salva sempre un export clustering auditabile:
   - `runs/{fornitore}/clustering/{fornitore}_clustering_export_v1_readable.xlsx`
   - `runs/{fornitore}/clustering/{fornitore}_clustering_export_v1.md` o `.csv`
4. Esegui la sentiment analysis sui commenti inclusi usando `instructions/linee_guida_sentiment_fornitori.md`.
5. Calcola `q_i`, `r_i`, score di ogni cluster e overall usando `instructions/metodo_punteggio_commenti_operativo.md`.
6. Salva sempre:
   - export commenti con sentiment e motivazioni in `runs/{fornitore}/sentiment/`
   - tabella score cluster in `runs/{fornitore}/scoring/`
   - summary overall in `runs/{fornitore}/scoring/` o `runs/_combined/scoring/`
7. Fermati qui se l'utente ha chiesto solo analisi commenti o calcolo punteggio.
8. Se l'utente chiede esplicitamente la pagina HTML, conferma prima il numero di commenti da dichiarare nel testo e copia i template in:
   - `output/{fornitore}/intro-{fornitore}.html`
   - `output/{fornitore}/body-{fornitore}.html`
9. Aggiorna l'intro:
   - nome e logo fornitore
   - voto complessivo, posizionamento e numero commenti
   - ranking coerente con 14 fornitori, es. `#1 su 14`
   - punteggio per ognuna delle 5 categorie
   - 5 categorie recensioni con anchor verso il body
   - accordion metodo punteggio
   - comparatore con 14 fornitori totali: principale + 13 competitor
   - CTA classifica fornitori subito dopo il comparatore e prima della descrizione intro, con link `https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/`
   - JSON `#por-data` coerente con bottoni provider, score e categorie
   - descrizione breve desktop sopra la CTA fullwidth generale e versione mobile visibile solo dopo la CTA finale dell'intro
   - copy introduttivo scritto in italiano naturale, con strutture diverse da pagine già generate
   - prima di scrivere il copy, usa i benchmark locali in `references/editorial-writing-guidelines.md`: confronta tono, ritmo e livello di dettaglio con intro/body aggiornati di Octopus, Dolomiti e Sorgenia, senza copiarne le frasi
   - il copy introduttivo deve spiegare, con ordine e formule variate, che sono stati raccolti commenti di clienti ed ex clienti da diversi social media, organizzati per tema, e deve dire in poche parole cosa si evince per quel fornitore
   - non usare aperture meta o da articolo SEO nel copy introduttivo: vietati `in questa guida`, `in questo articolo`, `qui sotto trovi`, `vedremo`, `andremo ad analizzare`; parti direttamente da commenti raccolti, metodo di lettura e profilo emerso
   - nel copy introduttivo e nel body alterna il punto di vista: non parlare sempre solo dei commenti raccolti, ma anche del fornitore direttamente, ad esempio `{fornitore} viene percepito come...`, `{fornitore} convince quando...`, `i commenti dicono che...`
   - il copy introduttivo deve essere specifico del fornitore e non una formula copia-incolla da altre pagine: confrontalo con almeno l'ultima pagina generata se disponibile
   - testo visibile senza inglesismi evitabili: usa `categoria/tema/area` invece di `cluster`, `voto` invece di `score`, `voto complessivo` invece di `overall rating`
   - CTA finali richieste
10. Aggiorna il body:
   - 5 H2 categoria nello stesso ordine del template
   - per ogni categoria: descrizione, analisi e tabella integrate nel blocco H2, poi H3 Commenti
   - per ogni H2, se il template usa un solo testo condiviso desktop/mobile, resta entro circa 570 caratteri inclusi spazi; se invece esistono varianti desktop/mobile separate, scrivi su mobile una compressione fedele del desktop con stesso numero commenti, stesso segnale principale e stessa cautela essenziale
   - varia davvero l'attacco delle descrizioni H2: alterna formule come `Nei {n} commenti...`, `Quando si parla di...`, `Questo è uno dei temi...`, `Abbiamo raccolto {n} commenti su...`; non usare per tutte la struttura `frase breve: numero commenti`
   - alterna anche il soggetto delle frasi: a volte parti dai commenti, a volte dal fornitore, a volte dalla categoria o dal bisogno dell'utente; evita di appoggiare ogni blocco su `abbiamo raccolto {n} commenti che...`
   - nel layout desktop, il paragrafo di analisi deve stare subito sotto la descrizione nella colonna sinistra del blocco H2, senza scendere sotto il box voto categoria; la tabella può restare sotto il blocco
   - usa l'export clustering per inserire ogni commento nell'H2 corretto
   - mostra idealmente almeno 4 commenti per cluster; 3 è il minimo obbligatorio solo se non ci sono abbastanza commenti primari o secondari
   - se una categoria ha meno di 4 commenti primari, integra con commenti dove quella categoria appare come `cluster_secondario`
   - non mostrare mai lo stesso commento in due H2 diversi, salvo dataset totale insufficiente e conferma esplicita
   - inserisci il box con voto della categoria dentro il blocco H2: su desktop card quadrata a destra del testo, su mobile primo elemento sotto l'H2
   - il voto categoria deve usare un indicatore circolare bucato riempito in base al voto; non usare barre percentuali positivi/neutri/negativi
   - nel body non spiegare la formula, la robustezza o il motivo tecnico del voto: parla di cosa dicono i commenti e rimanda implicitamente all'accordion metodo dell'intro
   - non usare wording interno come `abbiamo assegnato`, `per questa generazione`, `pagine consultate`; preferisci `ci sono`, `abbiamo raccolto`, `dal catalogo offerte`, `nelle offerte disponibili`
   - non citare nel testo visibile la logica interna di clustering o selezione commenti: evita `commenti primari`, `commenti secondari`, `rimandi secondari`, `campione diretto`, `fallback`, `clusterizzato`; usa invece formulazioni editoriali su cosa emerge dai commenti
   - nei commenti, mantieni il testo esatto della fonte e usa troncatura + modal per testi lunghi seguendo `references/comment-popup-pattern.md`
   - assegna il colore corretto alla fonte: Reddit arancione, YouTube rosso, X nero, Facebook blu
   - inserisci link interni solo se aggiungono valore reale; se il link indebolisce la frase o sembra forzato, non inserirlo
   - quando inserisci link interni, usa solo `assets/data/internal-linking-database.md`, variando anchor e frase di inserimento tra pagine diverse
   - applica grassetti nel testo visibile su concetti davvero utili, in modo che circa il 15-30% delle parole editoriali principali risulti evidenziato; usa il grassetto per numeri, segnali forti, rischi, azioni e condizioni da verificare, non per intere frasi decorative
   - nelle tabelle `Punti di forza / Punti da valutare`, usa punti sintetici e concreti, non frasi tipo `alcuni utenti citano...`; centra il testo delle celle e non mettere il punto finale
   - dopo la tabella non aggiungere una nota finale: eventuali indicazioni vanno nel testo prima della tabella o nell'intro dell'H2
   - varia struttura grammaticale e logica delle frasi seguendo `references/editorial-writing-guidelines.md`, usando i benchmark locali aggiornati manualmente come riferimento di tono e italiano naturale
   - inserisci `$IT_NRJ0_simulatore_bolletta_fullwidth$` tra App/Bolletta/Digitale e Attivazione/Cambio fornitore
   - H2 finale offerte disponibili del fornitore
   - nella sezione offerte, il blocco testuale introduttivo deve usare `class="pn-cluster pn-offers-intro"` per far arrivare il testo fino alla fine a destra della pagina
   - recupera e compila le offerte principali seguendo `references/offers-source-guidelines.md`
   - usa sempre le card offerte HTML desktop/mobile del template, non `<ppn-deal>`: ogni offerta deve avere versione `.desktop-card` e `.mobile-card`, logo, rating se disponibile, nome fornitore, nome offerta, prezzo materia prima, CCV, descrizione, punti sintetici, stima mensile e link/CTA
   - per Iren, Magis, Engie e Illumia usa la variante partner: badge `Partner Papernest` e CTA telefonica `02 94 75 68 03` con `href="tel:0294756803"`; per gli altri fornitori usa bottone `Scopri di più` verso la pagina offerta o fornitore
   - se mancano dati offerta affidabili, logo, rating, numero voti o immagine, non inventarli: usa testo prudente nella card dove possibile e segnala il limite in chat dopo la generazione
   - CTA doppia finale e `$IT_AI_disclaimer$`
11. Aggiorna score e barre usando gli score cluster e overall calcolati dalla pipeline commenti.
   - se rigeneri tramite uno script legacy in `scripts/generate_*_html.py`, controlla prima che il blocco offerte non usi ancora `<ppn-deals-list>` o `<ppn-deal>`; in caso contrario aggiorna lo script alla nuova card HTML desktop/mobile prima di usarlo.
12. Salva una copia storica della pagina completa in:
   - `runs/{fornitore}/page/intro-{fornitore}.html`
   - `runs/{fornitore}/page/body-{fornitore}.html`
13. Verifica anchor, placeholder, loghi, JSON e responsive.
14. Esegui il controllo finale di italiano su intro e body seguendo `references/italian-proofreader.md`; correggi solo testo visibile, senza cambiare HTML, CSS, JS, link, prezzi o numeri.
15. Se la pagina suona ripetitiva o artificiale, fai un controllo stile con `references/editorial-writing-guidelines.md`, `references/italian-patterns.md` e `references/spam-ai-detection.md`; usa `references/italian-exemplars.md` solo come benchmark di ritmo e varietà, non come fonte da imitare o copiare.
16. Se fai screenshot o test browser, salvali in `runs/{fornitore}/page/screenshots/`.
17. Se hai generato da dati non perfetti, scrivi `reports/input-validation.md` con limiti e assunzioni.

## Output

Consegna sempre:

- `output/{fornitore}/intro-{fornitore}.html`
- `output/{fornitore}/body-{fornitore}.html`

Consegna anche, quando rilevante:

- export clustering commenti
- export sentiment commenti
- report punteggio cluster + overall
- copia provider della pagina in `runs/{fornitore}/page/`
- `reports/input-validation.md`
- `reports/source-log.md`

Non modificare i template canonici in `assets/templates/` salvo richiesta esplicita.

## QA Finale

Prima di concludere controlla:

- intro e body hanno gli stessi anchor categoria
- il comparatore permette fino a 4 competitor oltre al fornitore principale
- ci sono 14 provider totali nel comparatore
- testi ranking tipo `#1 su 14` sono coerenti con il totale provider
- la CTA classifica fornitori è presente subito dopo il comparatore, punta alla pagina classifica fornitori luce e su mobile mostra solo il bottone
- ogni provider selezionabile ha dati nel JSON
- i colori barra sono coerenti con gli score
- ogni H2 categoria integra analisi e tabella senza H3 `Analisi`, poi mostra `Commenti`
- l'intro testuale generale è visibile su desktop sopra la CTA e su mobile solo dopo la CTA finale
- ogni H2 ha un testo condiviso entro circa 570 caratteri oppure, se il template separa desktop/mobile, una versione mobile più breve ma fedele al desktop
- ogni commento mostrato nel body proviene dall'export clustering e sta nell'H2 coerente
- se un H2 usa commenti da `cluster_secondario`, questi commenti non sono duplicati in altri H2
- ogni H2 ha almeno 4 commenti quando il dataset ha abbastanza commenti e cluster secondari disponibili; 3 resta il minimo obbligatorio
- i conteggi citati nelle 5 categorie tornano al totale dichiarato, oppure usano `circa/più di/quasi` senza creare una somma percepita molto diversa
- l'intro mostra voto complessivo e voto per ognuna delle 5 categorie
- gli score categoria dell'intro coincidono con il report di calcolo
- il body mostra barre voto categoria, non distribuzioni percentuali positivi/neutri/negativi
- ogni sezione commenti ha 4-5 card se il file input le fornisce
- nessun commento è stato riassunto, parafrasato o corretto
- gli accenti italiani sono corretti nel testo visibile; non usare forme ASCII come `e'`, `piu'`, `qualita'`
- i grassetti nel testo editoriale evidenziano circa il 15-30% delle parole utili, senza trasformare interi paragrafi in grassetto
- il controllo `references/italian-proofreader.md` è stato eseguito sui file HTML finali
- il copy introduttivo dice chiaramente totale commenti, provenienza social, divisione per tema e sintesi del profilo emerso
- le frasi usate per internal linking e intro non ripetono formule già usate in altre pagine generate
- i link interni sono utili e naturali; non ci sono link messi solo perché esiste una keyword linkabile
- il body non contiene riferimenti alla formula o alla robustezza del voto fuori dall'accordion metodo
- il body non contiene frasi interne come `abbiamo assegnato`, `per questa generazione`, `pagine consultate`
- il body non contiene riferimenti interni a clustering o selezione commenti come `primari`, `secondari`, `fallback`, `campione diretto`
- il testo non presenta segnali AI/spam ricorrenti indicati in `references/spam-ai-detection.md`
- il ritmo delle frasi è variato secondo `references/italian-patterns.md`, senza trasformare la pagina in prosa artificiosamente letteraria
- il testo non ha effetto spezzatino: evita sequenze di frasi molto brevi separate da punto quando un periodo più fluido è naturale
- le intro H2 non iniziano in modo ricorrente con `frase breve. frase breve.`: quando il secondo periodo completa il primo, usa virgola o un connettivo semplice
- due punti e punto e virgola non sono la struttura dominante: alterna virgole, connettivi, frasi lineari e subordinazioni brevi
- paragrafi vicini non iniziano ripetutamente con `breve frase: spiegazione`
- i commenti lunghi sono troncati in card e aprono una card più grande in sovraimpressione con testo integrale
- il popup commenti usa portal JS + fallback CSS, non hash `:target`, e non viene tagliato dal carosello mobile
- la sezione offerte usa `pn-offers-intro` sul blocco introduttivo, così il testo non resta stretto nella griglia dei cluster
- le CTA social rispettano la piattaforma di provenienza
- le macro CTA richieste sono presenti nel punto giusto
- non restano riferimenti Octopus non voluti
- non restano placeholder tecnici non previsti
