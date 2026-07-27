# Spec: simulator-page-embed

## ADDED Requirements

### Requirement: Deliverable intro — comparatore headless
Un deliverable `deliverable-intro.html` SHALL contenere: un `<p>` di massimo 2 righe che spiega cosa fa la pagina, seguito dal comparatore intero in variante headless — senza `<h1>` né sottotitolo proprio (la pagina WP fornisce l'H1) — che parte direttamente dal blocco CAP. La variante headless MUST essere generata dalla stessa sorgente build delle altre varianti.

#### Scenario: Nessun titolo proprio
- **WHEN** si ispeziona deliverable-intro.html
- **THEN** non contiene tag `<h1>` né il sottotitolo della schermata intake; il primo elemento interattivo è il campo CAP

#### Scenario: Descrizione breve
- **WHEN** la pagina viene renderizzata
- **THEN** prima del comparatore appare un solo paragrafo descrittivo di massimo 2 righe

### Requirement: Deliverable testo — H2 show-your-work + contenuto live
Un deliverable `deliverable-testo.html` SHALL iniziare con H2 «Cosa rende unico il comparatore di Papernest» seguito da un paragrafo che dimostra il lavoro fatto (confronto offerte in pagina, rating costruiti da commenti raccolti da noi con fonte, pentagoni di confronto fornitori) con tono fattuale, non autocelebrativo. A seguire SHALL contenere il contenuto esistente della pagina live `/luce-gas/compara/simulatore-bolletta-luce-gas/` a partire dall'H2 «Mercato libero e mercato tutelato: cosa cambia nel 2026» fino alla fine (accordion fornitori, mappa, sezione costo medio, torta, CTA finale), con il JS necessario a quelle sezioni e senza il JS del quiz rimosso. Il contenuto MUST partire dalla versione live (diff contro `codice_testo.html` per rilevare drift).

#### Scenario: Struttura heading
- **WHEN** si ispeziona deliverable-testo.html
- **THEN** il primo heading è l'H2 «Cosa rende unico il comparatore di Papernest» e gli H2 successivi sono quelli della pagina live da «Mercato libero…» in poi

#### Scenario: Quiz rimosso
- **WHEN** si cerca il markup del quiz check-up (classi `.ckq-`) e del grafico barre nel deliverable
- **THEN** non esiste alcuna occorrenza e le sezioni conservate (mappa, torta) funzionano

### Requirement: Nessun riferimento interno nei deliverable
Tutti i deliverable per la pagina live MUST NOT citare fonti o processi interni (O&R, Ops, Google Sheet, nomi di file). Le note metodologiche visibili citano solo fonti pubbliche (ARERA, GME, Snam) e la dicitura papernest.

#### Scenario: Grep pulito
- **WHEN** si cerca "O&R", "Ops" o "Sheet" nei deliverable
- **THEN** zero occorrenze nel testo visibile all'utente

### Requirement: Gate linguistico pre-publish
I testi nuovi (paragrafo intro, H2 + paragrafo show-your-work) MUST passare il gate italian-proofreader prima della consegna per WP.

#### Scenario: Proofread eseguito
- **WHEN** i deliverable sono dichiarati pronti
- **THEN** la skill italian-proofreader è stata eseguita sui testi nuovi e le correzioni applicate
