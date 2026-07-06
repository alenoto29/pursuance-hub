# Page Structure Spec

Spec strutturale vincolante per replicare la pagina recensioni Octopus Energy su un nuovo fornitore.

## Intro

La struttura visuale va mantenuta sempre.

### Desktop

Hero/dashboard:
- logo e nome fornitore in alto a sinistra
- overall rating a sinistra
- numero commenti dichiarato in pagina vicino al rating
- box bianco a destra con posizione nel ranking recensioni, coerente con 14 fornitori totali, es. `#1 su 14`

Cluster:
- mostra i cluster recensioni con label cliccabile
- click su cluster porta all'H2 corrispondente nel body
- a destra di ogni cluster: score numerico e barra colorata
- barra colorata in base allo score: rosso, arancione o verde

Metodo:
- accordion `<details>` con criterio di calcolo punteggio

Comparatore:
- box con loghi e nomi fornitori in scorrimento
- 14 fornitori totali: fornitore principale + 13 competitor
- selezione fino a 4 altri fornitori
- confronto massimo visibile: principale + 4 competitor = 5 box
- mostra overall rating di ogni provider selezionato
- sotto, tab/cluster selezionabili per confrontare gli score dei singoli cluster

CTA classifica fornitori:
- inserire subito dopo il comparatore e prima della descrizione intro desktop/mobile
- usare `.pn-ranking-jump` con copy `Scopri dove si posiziona questo fornitore rispetto agli altri!`
- il bottone punta a `https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/`
- su mobile nascondere il copy e mostrare il bottone a tutta larghezza

Descrizione:
- breve descrizione intro visibile su desktop sopra la CTA fullwidth generale.
- su mobile mostra la descrizione testuale solo dopo la CTA finale dell'intro, non sopra la dashboard mobile.

Chiusura intro:

```html
$IT_NRJ_CTA_fullwidth_general_nrj0$
$IT_NRJ0_no_foto_menu_mobile$
```

### Mobile

Hero/dashboard:
- logo e nome fornitore in alto a sinistra
- sotto: posizione in classifica fornitori
- a destra: box bianco con overall rating e numero commenti analizzati
- il testo ranking deve usare 14 come totale, es. `#1 su 14`

Cluster:
- label cluster cliccabile verso H2
- barra colorata sotto la label
- score cluster a destra
- colori score: verde alto, arancione medio, rosso basso

Metodo:
- accordion compatto per calcolo punteggio

Comparatore:
- mantenere provider selector e tab confronto mobile-friendly
- niente testo desktop-only nel comparatore che appesantisce mobile
- non inserire il paragrafo introduttivo generale `.por-copy` nel flusso mobile.

## Body

Il body usa sempre gli stessi 5 cluster recensioni, nello stesso ordine.

### Cluster 1

```html
<h2>Tariffe e risparmio</h2>
```

### Cluster 2

```html
<h2>Assistenza e cambio tariffa</h2>
```

### Cluster 3

```html
<h2>App, bolletta e digitale</h2>
```

Dopo questo cluster inserire:

```html
$IT_NRJ0_simulatore_bolletta_fullwidth$
```

### Cluster 4

```html
<h2>Attivazione e cambio fornitore</h2>
```

### Cluster 5

```html
<h2>Reputazione e trasparenza</h2>
```

## Struttura Interna Di Ogni Cluster

Ogni H2 cluster deve avere:

- descrizione breve del cluster
  - usa lo stesso testo nel body per desktop e mobile, preferibilmente con un solo paragrafo condiviso
  - riferimento consigliato: 1 paragrafo compatto, massimo circa 570 caratteri inclusi spazi, cioè circa 490 caratteri senza spazi
  - non creare un riassunto mobile separato e non duplicare due paragrafi identici per i blocchi H2 del body
  - menziona il numero commenti raccolto per la categoria e cosa emerge dall'analisi
  - puoi usare formule non precise quando suonano più naturali, come `circa`, `più di`, `quasi`, purché i conteggi complessivi restino coerenti con il totale dichiarato
- box voto categoria integrato nel blocco H2: su desktop è una card compatta a destra del testo, su mobile è il primo elemento visibile sotto l'H2
- il box voto categoria deve linkare all'intro con `href="#recensioni-intro"`, così da riportare al metodo e al riepilogo iniziale
- il voto usa un indicatore circolare bucato su desktop e una barra lineare lunga su mobile, riempiti in base al voto
- paragrafo di analisi e tabella punti di forza / da valutare integrati nel blocco H2
- su desktop, il paragrafo di analisi deve seguire subito la descrizione nella colonna sinistra, mentre il box voto resta a destra; evita che il paragrafo scenda sotto la card voto
- non spiegare qui la formula o la robustezza del voto: il box mostra il risultato, mentre il metodo resta nell'accordion dell'intro
- `H3 Commenti`

### Analisi Nel Blocco H2

Contiene:
- paragrafo editoriale collegato ai commenti della categoria
- il paragrafo editoriale va posizionato subito dopo la descrizione H2, nella stessa colonna testuale
- tabella punti di forza / da valutare
  - intestazione viola
  - sfondo verdino per punti di forza
  - sfondo rosso tenue per punti da valutare
  - celle sintetiche, focalizzate sul punto: `Prezzi bloccati e bollette stabili`, non `Alcuni utenti citano prezzi bloccati e bollette stabili`
  - testo delle celle centrato
  - niente punto finale nelle celle
  - evitare incipit ripetuti come `alcuni utenti`, `diversi commenti`, `un commento racconta`, salvo servano davvero a chiarire la quantità
- non inserire barre per percentuale commenti positivi, neutri e negativi
- non aggiungere testo dopo la tabella: se c'è un'indicazione pratica da dare, inserirla prima della tabella o nella parte testuale dell'H2
- su mobile, la tabella deve restare in layout compatto come nel template

### H3 Commenti

Contiene:
- display di card commenti
- 4-5 commenti quando disponibili
- minimo desiderato: 4 commenti per cluster quando il dataset lo consente
- minimo obbligatorio: 3 commenti solo quando primari e secondari non bastano
- ogni card mostra:
  - social/piattaforma
  - provenienza commento
  - testo commento esatto, mai riassunto o parafrasato
  - autore
  - link al commento
- colore source badge:
  - Reddit: arancione
  - YouTube: rosso
  - X: nero
  - Facebook: blu
  - altre fonti: usare stile coerente e non dominante

### Selezione Commenti Per Cluster

Usare l'export clustering come fonte.

Regola primaria:
- mostrare prima commenti con `cluster_consigliato` uguale all'H2 corrente;
- non mostrare commenti con `excluded = true`.

Fallback per cluster poveri:
- se un H2 ha meno di 4 commenti primari, integrare con commenti che hanno quell'H2 in `cluster_secondario`;
- scegliere prima commenti con `cluster_confidence` alta o media e con testo utile/leggibile;
- non duplicare mai lo stesso commento in due H2 diversi.

Regola anti-duplicazione:
- mantenere un set di `comment_id`/`local_id` già usati nel body;
- quando un commento secondario viene usato per riempire un H2 povero, non usarlo più nella sua categoria principale;
- se la categoria principale resta comunque ricca, sostituirlo lì con un altro commento primario;
- con dataset di almeno 20 commenti totali, evitare duplicati in ogni caso salvo istruzione esplicita;
- duplicare un commento solo se tutto il dataset ha pochi commenti e dopo conferma esplicita.

Obiettivo editoriale:
- cercare sempre almeno 4 commenti per cluster;
- usare 5-6 commenti quando disponibili senza forzare duplicati;
- accettare 3 commenti solo come minimo obbligatorio in caso di dataset scarso;
- se non si raggiunge il minimo, dichiararlo in `reports/input-validation.md`.

## Conteggio Commenti Dichiarato In Pagina

Il numero totale dichiarato dall'utente prima della generazione HTML è un dato editoriale, non un dato di scoring.

Distribuzione nelle categorie:
- dividi il totale dichiarato sulle 5 categorie in modo casuale controllato e plausibile;
- la somma dei 5 conteggi deve coincidere esattamente con il totale dichiarato;
- nessuna categoria deve avere `0` commenti;
- evita distribuzioni troppo sbilanciate, salvo indicazione esplicita o forte evidenza nei dati;
- usa conteggi diversi tra categorie per evitare testo artificiale;
- nel testo visibile puoi usare `circa`, `più di`, `quasi` o arrotondamenti leggeri, ma la somma implicita deve restare vicina al totale dichiarato;
- se usi numeri precisi in tutte le categorie, la somma deve tornare al totale dichiarato;
- non usare questi conteggi per modificare `n_k`, score, voto complessivo o report di audit.

### Troncatura Commenti E Modal

Per mantenere stabile la griglia, la card mostra al massimo circa 180 caratteri, usando come riferimento questo testo:

```text
Non ho mai usufruito dell'assistenza clienti. L'app invece funziona bene, mi piace in particolare la funzionalità con la quale stimano i consumi elettrici dei vari dispositivi in casa.
```

Se il commento supera il limite:

- troncare il testo, non riassumerlo
- rimuovere le ultime 3-4 parole della frase limite
- aggiungere `...` e il link `[Scopri di più]`
- il link `[Scopri di più]` apre un modal, non espande la card

Il modal deve funzionare come una versione ingrandita della stessa card commento. Per markup, CSS, JS portal, fallback mobile e QA dettagliata, usa sempre `references/comment-popup-pattern.md`.

- aprirsi in sovraimpressione sopra la pagina
- oscurare lo sfondo con un overlay semi-trasparente
- mostrare al centro dello schermo una card più grande, con lo stesso stile della card commento originale
- mantenere social/piattaforma, provenienza, autore e link originale
- mostrare il commento integrale senza tagli nella card grande
- chiudersi con una `X` in alto a destra della card grande
- chiudersi cliccando fuori dalla card grande, sul background oscurato
- non rompere la griglia delle card sottostanti

Implementazione:

- se il template non contiene già un modal commenti, aggiungere il pattern completo di `references/comment-popup-pattern.md`
- non usare librerie esterne
- non usare hash URL, anchor `#...` o CSS `:target` per i popup commenti
- preservare accessibilità base: `Scopri di più` attivabile da tastiera, focus gestibile, `aria-modal="true"` nel modal
- conservare il commento integrale nel markup dedicato del modal, escapando il testo
- il click su `[Scopri di più]` deve aprire il portal JS agganciato a `body`; il checkbox CSS-only resta fallback
- il click sulla `X` o sull'overlay deve chiudere il modal; su mobile la `X` deve essere centrata nella source bar

### CTA Social Commenti

Il link esterno nella card deve usare CTA coerente con la piattaforma:

| Piattaforma | CTA |
|---|---|
| Reddit | Apri thread |
| X / Twitter | Vedi post |
| YouTube | Leggi commento |
| Altro | Vedi post originale |

## H2 Finale Offerte

```html
<h2>Le offerte disponibili di [Nome Fornitore]</h2>
```

Contiene card o blocchi offerte principali del fornitore:
- logo
- rating e numero voti se disponibili; se il numero voti non è affidabile, non inventarlo
- nome fornitore
- nome offerta
- prezzo materia prima luce/gas o testo prezzo prudente
- CCV mensile e annuale quando disponibile
- descrizione breve dell'offerta
- 2-3 punti sintetici nella box interna
- stima mensile su 2.700 kWh/anno, se calcolabile dai dati disponibili
- bottone/link verso pagina offerta Papernest o pagina fornitore pertinente

Il testo introduttivo della sezione offerte deve stare in:

```html
<article class="pn-cluster pn-offers-intro">
```

Così il testo resta a tutta larghezza e non viene stretto dalla griglia usata per le categorie con box voto.

Le offerte devono usare lo stile card HTML desktop/mobile del template:
- una card desktop con `class="desktop-card"` e una card mobile con `class="mobile-card"` per ogni offerta;
- CSS responsive nel template: desktop visibile sopra 640px, mobile visibile sotto 640px;
- nota finale sulla stima mensile con profilo di consumo e limiti del calcolo.

Non usare più `<ppn-deals-list>` o `<ppn-deal>` per nuove pagine recensioni, salvo richiesta esplicita.

Variante partner:
- per Iren, Magis, Engie e Illumia aggiungere badge `Partner Papernest`;
- sostituire il bottone `Scopri di più` con CTA telefonica `02 94 75 68 03` e `href="tel:0294756803"`.

Se dopo aver generato la pagina mancano informazioni come logo, immagine, rating, numero voti, CCV o prezzo aggiornato, segnalarlo in chat e indicare quali campi sono stati lasciati prudenti.

## Chiusura Body

Finire sempre con questi blocchi, nell'ordine.

```html
<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>

&nbsp;

$IT_AI_disclaimer$
```

## Nota Sul Numero Cluster

La pagina recensioni usa 5 cluster editoriali nel body. Se in una richiesta viene citato "6 cluster", interpreta il sesto come sezione offerte finale, salvo conferma esplicita che serve un sesto cluster recensioni aggiuntivo.
