# Review Page Guardrails

## Regole Assolute

- Non inventare rating, conteggi recensioni, offerte, prezzi, date, condizioni contrattuali o ranking.
- Non modificare classi CSS, prefissi, struttura dei blocchi Gutenberg o comportamento JS senza richiesta esplicita.
- Non sovrascrivere i template sorgente: crea output separati, di norma `intro.html` e `body.html`.
- Non includere `<link>` a Google Fonts, CDN esterne non necessarie o script terzi non presenti nel template.
- Non usare Schema JSON-LD salvo istruzione esplicita.
- Non trasformare la pagina in landing commerciale: il tono deve restare analitico, comparativo e utile.
- Non riassumere, parafrasare o correggere i commenti utente: il testo deve rimanere identico alla fonte.
- Se mancano commenti per un cluster, fermati e chiedi integrazione o conferma per una sezione ridotta.
- Non chiedere logo e offerte come input iniziali: recuperali dai reference locali, da Papernest o dal sito ufficiale seguendo le reference della skill.
- Se dopo i fallback non trovi logo/offerte affidabili, segnala il limite in `reports/input-validation.md` e chiedi conferma solo se il blocco non puo' restare utile.

## WordPress / Gutenberg

- L'HTML deve essere incollabile in blocchi Gutenberg Custom HTML.
- Mantieni commenti Gutenberg `<!-- wp:... -->` quando presenti nel body.
- Usa CSS scoped al wrapper del template:
  - intro: `.ppn-octopus-reviews`
  - body: `.pn-body`
- Evita selettori globali che possano rompere il tema WordPress.
- Mantieni compatibilita' mobile senza dipendere da build tool o framework.
- I componenti custom Papernest come `<ppn-deals-list>` e `<ppn-deal>` vanno preservati se presenti.
- Le macro CTA indicate in `references/page-structure-spec.md` vanno mantenute esattamente.

## Dati e Fonti

- Ogni claim verificabile deve avere una fonte chiara nel lavoro preparatorio.
- Per recensioni e sentiment, distinguere sempre tra:
  - dato aggregato
  - citazione utente esatta
  - interpretazione editoriale
- Non attribuire citazioni reali se non sono state verificate.
- Se un commento e' troppo lungo, troncalo solo nella card e mostra il testo integrale in modal.
- Quando si usano commenti da community, non gonfiare il campione: dichiara o conserva il conteggio reale.
- Aggiorna date e fonti ogni volta che il contenuto include dati instabili.

## UX e Design

- Mobile-first: controllare viewport 360-430px prima del desktop.
- Tap target minimi: 44px per pulsanti, tab, provider selector e link-card.
- Nessun testo funzionale sotto 12px.
- Mantieni layout utility-first: dashboard, cluster, KPI, barre e comparazioni devono essere leggibili a colpo d'occhio.
- Evita tabelle larghe su mobile; preferisci card, righe compatte o griglie a 1-2 colonne.
- Usa ombre leggere e radius 6-10px; niente effetti pesanti, gradienti dominanti o decorazioni non funzionali.

## Stile Editoriale

- Italiano naturale, concreto, non promozionale.
- Usa il grassetto su concetti utili, non come decorazione continua.
- Evita filler come "nel panorama energetico attuale", "e' fondamentale sottolineare", "soluzione ideale per tutti".
- CTA consultative, non aggressive:
  - "Vuoi confrontare le tariffe?"
  - "Parla gratuitamente con un esperto"
  - "Scopri quale offerta e' piu' adatta"
- Ogni cluster deve aiutare una decisione reale: tariffe, assistenza, app, attivazione, trasparenza/reputazione o temi equivalenti.

## QA Prima della Consegna

- Verifica che intro e body usino gli stessi anchor per i cluster.
- Verifica che i provider del comparatore esistano anche nel JSON `#por-data`.
- Verifica che loghi e `alt` siano coerenti con il fornitore.
- Verifica che barre, punteggi e testi raccontino la stessa scala numerica.
- Verifica che non restino placeholder come `$IT_...$` se la pagina finale non li prevede.
- Verifica che le macro previste (`$IT_NRJ_CTA_fullwidth_general_nrj0$`, `$IT_NRJ0_no_foto_menu_mobile$`, `$IT_NRJ0_simulatore_bolletta_fullwidth$`, CTA finali e `$IT_AI_disclaimer$`) siano presenti.
- Verifica che i commenti lunghi usino `[Scopri di più]` + modal, senza espandere la card.
- Verifica che il modal `[Scopri di più]` mostri una card commento piu' grande in sovraimpressione, con sfondo oscurato, commento completo, `X` di chiusura e chiusura cliccando fuori dalla card.
- Verifica che il modal commenti segua `references/comment-popup-pattern.md`: JS portal agganciato a `body`, fallback checkbox CSS-only, niente hash `:target`, niente taglio dentro `.pn-comments` su mobile.
- Verifica che la `X` del modal sia allineata alla source bar: desktop 34x34 con `top: 4px`; mobile 32x32 con `top: 4px`, `right: 8px`, source bar 40px.
- Verifica che le CTA social siano coerenti: Reddit `Apri thread`, X `Vedi post`, YouTube `Leggi commento`, altro `Vedi post originale`.
- Verifica mobile e desktop in browser quando l'HTML o il CSS cambiano.
