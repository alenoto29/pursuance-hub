# Page Structure Spec

Spec strutturale vincolante per replicare la pagina recensioni Octopus Energy su un nuovo fornitore.

## Intro

La struttura visuale va mantenuta sempre.

### Desktop

Hero/dashboard:
- logo e nome fornitore in alto a sinistra
- overall rating a sinistra
- numero commenti analizzati vicino al rating
- box bianco a destra con posizione nel ranking recensioni

Cluster:
- mostra i cluster recensioni con label cliccabile
- click su cluster porta all'H2 corrispondente nel body
- a destra di ogni cluster: score numerico e barra colorata
- barra colorata in base allo score: rosso, arancione o verde

Metodo:
- accordion `<details>` con criterio di calcolo punteggio

Comparatore:
- box con loghi e nomi fornitori in scorrimento
- 9 fornitori totali: fornitore principale + 8 competitor
- selezione fino a 4 altri fornitori
- confronto massimo visibile: principale + 4 competitor = 5 box
- mostra overall rating di ogni provider selezionato
- sotto, tab/cluster selezionabili per confrontare gli score dei singoli cluster

Descrizione:
- breve descrizione intro solo desktop, dopo comparatore/metodo secondo template.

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

Cluster:
- label cluster cliccabile verso H2
- barra colorata sotto la label
- score cluster a destra
- colori score: verde alto, arancione medio, rosso basso

Metodo:
- accordion compatto per calcolo punteggio

Comparatore:
- mantenere provider selector e tab confronto mobile-friendly
- niente testo desktop-only che appesantisce mobile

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
  - desktop leggermente piu' lunga
  - mobile piu' compatta, come nel template
  - menziona numero commenti analizzati e cosa emerge dall'analisi
- `H3 Analisi`
- `H3 Commenti`

### H3 Analisi

Contiene:
- breve frase introduttiva
- tabella punti di forza / da valutare
  - intestazione viola
  - sfondo verdino per punti di forza
  - sfondo rosso tenue per punti da valutare
- barre per percentuale commenti positivi, neutri e negativi
- breve frase finale
- su mobile, barre e frase finale devono restare in layout compatto come nel template

### H3 Commenti

Contiene:
- display di card commenti
- 4-5 commenti quando disponibili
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
  - altre fonti: usare stile coerente e non dominante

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
- mostrare al centro dello schermo una card piu' grande, con lo stesso stile della card commento originale
- mantenere social/piattaforma, provenienza, autore e link originale
- mostrare il commento integrale senza tagli nella card grande
- chiudersi con una `X` in alto a destra della card grande
- chiudersi cliccando fuori dalla card grande, sul background oscurato
- non rompere la griglia delle card sottostanti

Implementazione:

- se il template non contiene gia' un modal commenti, aggiungere il pattern completo di `references/comment-popup-pattern.md`
- non usare librerie esterne
- non usare hash URL, anchor `#...` o CSS `:target` per i popup commenti
- preservare accessibilita' base: `Scopri di più` attivabile da tastiera, focus gestibile, `aria-modal="true"` nel modal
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
- nome offerta
- prezzo o testo prezzo
- bottone/link verso pagina offerta Papernest

Preserva i componenti Papernest del template se presenti, in particolare `<ppn-deals-list>` e `<ppn-deal>`.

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
