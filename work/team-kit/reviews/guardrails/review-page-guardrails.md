# Review Page Guardrails

## Regole Assolute

- Non inventare rating, conteggi recensioni, offerte, prezzi, date, condizioni contrattuali o ranking.
- Non modificare classi CSS, prefissi, struttura dei blocchi Gutenberg o comportamento JS senza richiesta esplicita.
- Non sovrascrivere i template sorgente: crea output separati in `output/{fornitore}/intro-{fornitore}.html` e `output/{fornitore}/body-{fornitore}.html`.
- Non includere `<link>` a Google Fonts, CDN esterne non necessarie o script terzi non presenti nel template.
- Non usare Schema JSON-LD salvo istruzione esplicita.
- Non trasformare la pagina in landing commerciale: il tono deve restare analitico, comparativo e utile.
- Per il tono editoriale usa come benchmark i testi aggiornati manualmente di Octopus, Dolomiti e Sorgenia indicati in `references/editorial-writing-guidelines.md`: devono guidare italiano, ritmo e livello di dettaglio, senza essere copiati.
- Non riassumere, parafrasare o correggere i commenti utente: il testo deve rimanere identico alla fonte.
- Se mancano commenti primari per una categoria, prima usa commenti con quella categoria come `cluster_secondario`, senza duplicarli in altri H2; chiedi integrazione o conferma per sezione ridotta solo se il fallback non basta.
- Non chiedere logo e offerte come input iniziali: recuperali dai reference locali, da Papernest o dal sito ufficiale seguendo le reference della skill.
- Se dopo i fallback non trovi logo/offerte affidabili, segnala il limite in `reports/input-validation.md` e chiedi conferma solo se il blocco non può restare utile.

## WordPress / Gutenberg

- L'HTML deve essere incollabile in blocchi Gutenberg Custom HTML.
- Mantieni commenti Gutenberg `<!-- wp:... -->` quando presenti nel body.
- Usa CSS scoped al wrapper del template:
  - intro: `.ppn-octopus-reviews`
  - body: `.pn-body`
- Evita selettori globali che possano rompere il tema WordPress.
- Mantieni compatibilità mobile senza dipendere da build tool o framework.
- Le nuove pagine recensioni devono usare le card offerte HTML desktop/mobile del template, non `<ppn-deals-list>` o `<ppn-deal>`, salvo richiesta esplicita.
- Per Iren, Magis, Engie e Illumia verifica la presenza del badge `Partner Papernest` e della CTA telefonica `02 94 75 68 03`.
- Le macro CTA indicate in `references/page-structure-spec.md` vanno mantenute esattamente.

## Dati e Fonti

- Ogni claim verificabile deve avere una fonte chiara nel lavoro preparatorio.
- Per recensioni e sentiment, distinguere sempre tra:
  - dato aggregato
  - citazione utente esatta
  - interpretazione editoriale
- Non attribuire citazioni reali se non sono state verificate.
- Se un commento è troppo lungo, troncalo solo nella card e mostra il testo integrale in modal.
- Quando si usano commenti da community, conserva il conteggio reale per scoring e audit. Se il numero commenti mostrato in pagina è un campione editoriale dichiarato dall'utente, non usarlo per alterare score, `n_k` o report.
- Aggiorna date e fonti ogni volta che il contenuto include dati instabili.

## UX e Design

- Mobile-first: controllare viewport 360-430px prima del desktop.
- Tap target minimi: 44px per pulsanti, tab, provider selector e link-card.
- Nessun testo funzionale sotto 12px.
- Mantieni layout pratico e leggibile: scheda iniziale, categorie, indicatori, barre e confronti devono essere chiari a colpo d'occhio.
- Evita tabelle larghe su mobile; preferisci card, righe compatte o griglie a 1-2 colonne.
- Usa ombre leggere e radius 6-10px; niente effetti pesanti, gradienti dominanti o decorazioni non funzionali.

## Stile Editoriale

- Italiano naturale, concreto, non promozionale.
- Varia struttura grammaticale e logica tra categorie e tra pagine; usa `references/editorial-writing-guidelines.md` come guida, non come gabbia.
- Ogni analisi H2 deve citare dettagli concreti del campione complessivo, non solo ripetere il senso dei commenti visibili nelle card.
- Nel testo visibile evita inglesismi e termini tecnici non necessari: preferisci `tema`, `categoria`, `area`, `voto`, `voto complessivo`.
- Usa il grassetto su concetti utili, non come decorazione continua.
- Evita filler come "nel panorama energetico attuale", "è fondamentale sottolineare", "soluzione ideale per tutti".
- Nel body evita frasi da processo interno o generazione: "abbiamo assegnato", "per questa generazione", "pagine consultate".
- Nel body non giustificare il voto con formula o robustezza: racconta segnali concreti dei commenti.
- Nel body non far emergere la meccanica di clustering o selezione dei commenti: evita "commenti primari", "commenti secondari", "rimandi secondari", "campione diretto", "fallback" e formule simili. Queste informazioni restano negli export e nei report.
- Limita pattern meccanici come "non solo X, ma Y", "non dà un verdetto unico", "va letta con attenzione".
- Se il testo sembra troppo uniforme, controlla `references/italian-patterns.md` e `references/spam-ai-detection.md`; usa `references/italian-exemplars.md` solo come confronto di naturalezza.
- Non forzare link interni: se il rimando non migliora davvero la frase, meglio non inserirlo.
- Nelle tabelle `Punti di forza / Punti da valutare`, preferisci voci sintetiche al posto di frasi discorsive; testo centrato e senza punto finale.
- Usa il punto e virgola con molta parsimonia nel testo visibile.
- Usa i due punti solo quando servono davvero; evita paragrafi consecutivi costruiti come `breve frase: spiegazione`.
- Alterna sintassi e punteggiatura tra blocchi: virgola, connettivi semplici, subordinata breve, frase lineare, due punti occasionali e punto e virgola raro.
- Evita anche frasi troppo spezzate: il body deve leggere come prosa fluida, non come elenco mascherato.
- Negli incipit degli H2, evita la sequenza `frase breve. frase breve.` quando la seconda frase può completare naturalmente la prima con una virgola o un connettivo semplice.
- CTA consultative, non aggressive:
  - "Vuoi confrontare le tariffe?"
  - "Parla gratuitamente con un esperto"
  - "Scopri quale offerta è più adatta"
- Ogni categoria deve aiutare una decisione reale: tariffe, assistenza, app, attivazione, trasparenza/reputazione o temi equivalenti.

## QA Prima della Consegna

- Verifica che intro e body usino gli stessi anchor per le categorie.
- Verifica che i provider del comparatore esistano anche nel JSON `#por-data`.
- Verifica che il comparatore abbia 14 provider totali e che testi ranking tipo `#1 su 14` siano coerenti.
- Verifica che loghi e `alt` siano coerenti con il fornitore.
- Verifica che barre, punteggi e testi raccontino la stessa scala numerica.
- Verifica che il body mostri il box voto categoria come card compatta a destra del testo su desktop e come primo elemento sotto l'H2 su mobile.
- Verifica che ogni H2 del body usi lo stesso testo su desktop e mobile, senza riassunto mobile separato e senza doppio paragrafo identico visibile o fragile.
- Verifica che ogni testo H2 del body resti entro circa 570 caratteri inclusi spazi, cioè circa 490 caratteri senza spazi.
- Verifica che gli H2 non inizino tutti con la stessa formula sul numero commenti.
- Verifica che gli H2 non usino tutti la struttura `frase breve: numero commenti`.
- Verifica che intro e H2 alternino il soggetto del discorso: commenti, fornitore, categoria e bisogno dell'utente, senza ripetere sempre `abbiamo raccolto {n} commenti che...`.
- Verifica che su desktop il paragrafo di analisi segua subito la descrizione H2 nella colonna sinistra e non inizi sotto il box voto categoria.
- Verifica che il box voto categoria sia cliccabile e punti a `#recensioni-intro`.
- Verifica che il voto categoria usi un indicatore circolare bucato, non una barra lineare o barre percentuali positivi/neutri/negativi.
- Verifica che non ci sia più l'H3 `Analisi`: il paragrafo di analisi e la tabella restano integrati nel blocco H2.
- Verifica che dopo le tabelle di analisi non ci sia una nota finale discorsiva.
- Verifica che le celle delle tabelle siano centrate e non finiscano con `.`.
- Verifica che non ci siano sequenze di micro-frasi separate da punto quando una frase più fluida sarebbe naturale.
- Verifica che due punti e punto e virgola non siano usati come struttura dominante della pagina.
- Verifica che paragrafi vicini non inizino tutti con lo schema `breve frase: ...`.
- Verifica in particolare le intro H2: se iniziano spesso con frasi secche separate da punto, rendile più scorrevoli con virgole o connettivi naturali.
- Verifica che non restino placeholder come `$IT_...$` se la pagina finale non li prevede.
- Verifica che le macro previste (`$IT_NRJ_CTA_fullwidth_general_nrj0$`, `$IT_NRJ0_no_foto_menu_mobile$`, `$IT_NRJ0_simulatore_bolletta_fullwidth$`, CTA finali e `$IT_AI_disclaimer$`) siano presenti.
- Verifica che i commenti lunghi usino `[Scopri di più]` + modal, senza espandere la card.
- Verifica che il modal `[Scopri di più]` mostri una card commento più grande in sovraimpressione, con sfondo oscurato, commento completo, `X` di chiusura e chiusura cliccando fuori dalla card.
- Verifica che il modal commenti segua `references/comment-popup-pattern.md`: JS portal agganciato a `body`, fallback checkbox CSS-only, niente hash `:target`, niente taglio dentro `.pn-comments` su mobile.
- Verifica che la `X` del modal sia allineata alla source bar: desktop 34x34 con `top: 4px`; mobile 32x32 con `top: 4px`, `right: 8px`, source bar 40px.
- Verifica che le CTA social siano coerenti: Reddit `Apri thread`, X `Vedi post`, YouTube `Leggi commento`, altro `Vedi post originale`.
- Verifica che nessun commento sia mostrato in due H2 diversi, salvo conferma esplicita per dataset insufficiente.
- Verifica che ogni H2 abbia almeno 4 commenti quando esistono commenti primari o secondari sufficienti; 3 è il minimo obbligatorio in caso di dataset scarso.
- Verifica che il testo visibile non contenga riferimenti interni a primari/secondari, fallback, clustering o campione diretto.
- Verifica che i grassetti evidenzino circa il 15-30% delle parole editoriali principali, senza rendere in grassetto interi paragrafi.
- Verifica che gli accenti italiani siano corretti nel testo visibile.
- Verifica che il copy introduttivo non sia una copia strutturale della pagina precedente con solo nome e numero cambiati.
- Verifica che il copy introduttivo citi la raccolta di commenti da diversi social media, l'organizzazione per tema e il profilo che emerge per il fornitore.
- Verifica che il copy introduttivo non inizi con formule meta come `in questa guida`, `in questo articolo`, `qui sotto trovi`, `vedremo` o `andremo ad analizzare`.
- Verifica i file HTML finali con `references/italian-proofreader.md`, applicando solo correzioni linguistiche al testo visibile.
- Verifica i segnali AI/spam con `references/spam-ai-detection.md` quando il testo sembra generico o ripetitivo.
- Verifica mobile e desktop in browser quando l'HTML o il CSS cambiano.
