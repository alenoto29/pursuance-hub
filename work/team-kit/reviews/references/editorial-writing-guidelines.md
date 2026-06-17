# Editorial Writing Guidelines

Linee guida leggere per scrivere le pagine recensioni Papernest senza rendere il copy meccanico. Usale quando generi o revisioni testi di intro, descrizioni delle categorie, analisi e interlinking.

## Obiettivo

Il contenuto delle pagine recensioni ha una struttura ricorrente: stesse categorie, stesso tipo di dati, stesso ruolo editoriale. La varietà deve quindi venire da:

- struttura grammaticale delle frasi;
- ordine logico delle informazioni;
- scelta dei verbi;
- modo in cui colleghi dati, commenti e indicazioni pratiche;
- internal linking naturale, non ripetitivo.

Non forzare originalità artificiale: il testo deve restare chiaro, sobrio e utile.

Per controlli più approfonditi:

- usa `references/italian-patterns.md` per ritmo, lunghezza frasi, connettivi e varietà;
- usa `references/spam-ai-detection.md` per intercettare frasi AI, SEO-spam e pattern troppo uniformi;
- usa `references/italian-exemplars.md` solo come benchmark di naturalezza dell'italiano, non come testo da imitare o copiare.

## Benchmark Locali

Quando generi nuove pagine recensioni, usa come riferimento editoriale i testi aggiornati manualmente in:

- `output/octopus/intro-octopus.html` e `output/octopus/body-octopus.html`;
- `output/dolomiti/intro-dolomiti.html` e `output/dolomiti/body-dolomiti.html`;
- `output/sorgenia/intro-sorgenia.html` e `output/sorgenia/body-sorgenia.html`.

Non copiarne le frasi. Usali per calibrare italiano, ritmo, livello di dettaglio e modo di collegare commenti, esperienza utente e indicazioni pratiche. Prima di scrivere una nuova pagina, leggi almeno:

- il copy introduttivo dell'intro di 2 pagine diverse;
- 2 categorie del body, scegliendole tra fornitori diversi;
- una sezione offerte già corretta, se devi scrivere anche offerte.

Pattern da assorbire dai benchmark:

- L'intro deve dare subito un profilo del fornitore, non solo dire che sono stati analizzati commenti. Esempio di logica: apprezzato per app o prezzo fisso, più debole su pratiche complesse o offerte diventate meno competitive.
- Ogni H2 deve far capire che il testo sintetizza il campione complessivo, mentre i commenti mostrati sotto sono esempi. Non scrivere come se l'analisi derivasse solo dalle card visibili.
- Il numero di commenti va integrato nel discorso, non appoggiato sempre all'inizio. Può comparire come `nei 22 commenti`, `in più di 30 commenti`, `nella ventina di commenti`, `dai 124 commenti`, `circa 34 commenti`.
- Dopo il dato numerico servono dettagli concreti: prezzo fisso, bollette stabili, promozione scaduta, call center, reclamo, voltura, lettura del contatore, area clienti, consumi, quota fissa, costi amministrativi.
- Il paragrafo deve avere una lettura utile per l'utente: cosa controllare prima di scegliere, dove il fornitore convince, dove il giudizio cambia, quale parte dell'esperienza pesa davvero.
- Usa contrasti naturali con `mentre`, `ma`, `quando`, `se`, `perché`, senza ripetere il pattern `non solo X, ma Y`.
- Alterna frasi descrittive e frasi interpretative. Una buona sequenza è: cosa dicono i commenti -> perché conta -> cosa controllare.
- Le tabelle devono restare asciutte: nomi del punto forte o del rischio, non frasi complete introdotte da `alcuni utenti`.
- La sezione offerte deve parlare del catalogo con formule semplici come `Tra le offerte disponibili...`, `Prima di attivare...`, `Vale la pena verificare...`, senza nominare Papernest nel body se non è necessario.

Segnali positivi di tono:

- concreto ma non commerciale;
- critico quando serve, senza drammatizzare;
- vicino alle parole degli utenti, ma senza parafrasare le card commento;
- capace di distinguere tra esperienza del servizio e convenienza economica;
- attento alle condizioni contrattuali reali, non solo al prezzo unitario.

## Tono

- Italiano naturale, concreto, professionale.
- Tono analitico e comparativo, non promozionale.
- Scrivi per un utente che deve capire se fidarsi del fornitore, non per vendere a ogni costo.
- Nel testo visibile evita parole non comuni in italiano, inglesismi non necessari e linguaggio da marketing.
- Usa termini semplici: `tema`, `categoria`, `area` o `sezione` invece di `cluster`; `voto` invece di `score`; `voto complessivo` invece di `overall rating`.
- Termini tecnici come `cluster`, `score`, `overall`, `ranking`, `lead`, `copy`, `CTA`, `scoring` possono restare in codice, JSON, nomi file, reference tecniche e report, ma non nel testo rivolto all'utente se esiste un'alternativa naturale.
- Evita formule meta come `in questa guida`, `in questo articolo`, `qui sotto trovi`.
- Evita frasi da prompt o revisione, come `questa sezione spiega` o `il contenuto evidenzia`.
- Evita riferimenti al processo interno, come `abbiamo assegnato`, `per questa generazione`, `pagine consultate`, `output`, `template`, `prompt`.
- Evita riferimenti alla meccanica editoriale o tecnica della selezione commenti: `commenti primari`, `commenti secondari`, `rimandi secondari`, `campione diretto`, `fallback`, `clusterizzato`. Nel testo utente descrivi solo cosa dicono le recensioni e quanto il segnale è ampio o ricorrente.
- Evita riempitivi colloquiali: `in pratica`, `senza intoppi`, `a 360 gradi`, `nel panorama energetico attuale`.
- Evita formule promozionali o vaghe: `soluzione ideale`, `offerta imperdibile`, `esperienza premium`, `servizio smart`, `massima convenienza`.
- Nel body non parlare della formula di calcolo, della robustezza o del motivo tecnico del voto: il metodo è già spiegato nell'accordion `Come calcoliamo il punteggio`.

## Intro Della Pagina

Il copy introduttivo deve fare tre cose, in modo naturale e senza sembrare una formula fissa:

- dire che abbiamo raccolto e analizzato `{totale}` commenti di clienti ed ex clienti da diversi social media;
- spiegare che i commenti sono stati divisi per tema, ad esempio tariffe, assistenza, app, attivazione e reputazione;
- chiudere con una sintesi breve di cosa emerge per quel fornitore, citando i punti forti e le cautele principali.

Non aprire con frasi meta o da articolo SEO: evita `in questa guida`, `in questo articolo`, `qui sotto trovi`, `vedremo`, `andremo ad analizzare`. Parti direttamente dall'analisi o dal profilo del fornitore.

Forme accettabili, da variare e non copiare in serie:

- `Abbiamo raccolto e analizzato {totale} commenti di clienti ed ex clienti di {fornitore} da diversi social media, organizzandoli per tema. Ne emerge un profilo...`
- `Dai {totale} commenti di clienti ed ex clienti raccolti sui social emerge un profilo...`
- `Per valutare {fornitore} abbiamo letto {totale} commenti pubblicati sui social e li abbiamo divisi tra tariffe, assistenza, digitale, attivazione e reputazione. Il quadro che esce...`
- `{Fornitore} viene raccontato nei {totale} commenti raccolti sui social come...`

La chiusura dell'intro deve essere specifica, non generica. Meglio citare 2-3 segnali concreti: `app apprezzata`, `prezzo fisso`, `bollette stabili`, `call center`, `reclami`, `pratiche complesse`, `offerte più basse altrove`, `trasparenza del contratto`. Evita chiusure vaghe come `il fornitore presenta punti di forza e aree di miglioramento`.

## Varietà Nelle Frasi

Non iniziare sempre le sezioni con la stessa formula. Varia tra:

- dato iniziale -> tema -> lettura editoriale;
- tema iniziale -> dato -> cosa emerge;
- confronto tra segnali positivi e critici;
- contesto pratico per l'utente -> supporto dai commenti;
- categoria come punto decisionale -> numero commenti -> indicazione di cautela.

Varia anche la sintassi, non solo le parole. In una stessa pagina alterna:

- frase lineare con virgola;
- frase che parte dal dato;
- frase che parte dal tema;
- periodo con subordinata breve (`quando`, `se`, `mentre`, `perché`);
- inciso leggero;
- due punti solo quando introducono davvero una spiegazione o un elenco;
- punto e virgola solo quando collega due parti autonome e sarebbe più naturale di due frasi separate.

Evita di aprire molti paragrafi con lo schema `breve frase: resto della frase`. Funziona ogni tanto, ma se ricorre in più blocchi dà un ritmo robotico. Lo stesso vale per `;`: può restare, ma non deve diventare il modo abituale per collegare concetti.

Esempi di aperture possibili, da adattare e non copiare in modo seriale:

- `Abbiamo analizzato {x} commenti su {tema}, concentrandoci su {aspetto principale}.`
- `Su oltre {x} commenti analizzati, circa {y} parlano di {tema}.`
- `Circa {x} citazioni riguardano {tema}, con segnali soprattutto {positivi/critici/misti}.`
- `Su {x} commenti dedicati a {tema}, il punto più ricorrente è {segnale}.`
- `Dalle conversazioni emergono circa {x} interventi su {tema}.`
- `{Tema} pesa in {x} commenti e gli utenti citano soprattutto {segnale 1} e {segnale 2}.`
- `In questa categoria, i {x} commenti raccolti mostrano un quadro {positivo/misto/critico}.`
- `Il tema {tema} compare in {x} commenti e aiuta a capire {implicazione pratica}.`
- `Le recensioni su {tema} non dicono tutte la stessa cosa, nei {x} commenti analizzati emergono {contrasto}.`
- `Per {tema}, il campione è più {compatto/polarizzato} e {x} commenti insistono su {segnale}.`

Questi esempi sono un repertorio, non una lista chiusa. Se una formula è già stata usata in una pagina o nella categoria precedente, riscrivila.

## Frasi Da Evitare

Evita frasi che suonano come riassunti astratti o formule da AI. Non basta sostituire una parola: riscrivi il punto in modo più concreto.

Pattern da limitare:

- `non X, ma Y` e `non solo X, ma Y`, soprattutto se usati più volte nella stessa pagina;
- `la categoria va letta con attenzione`;
- `non dà un verdetto unico`;
- `il voto beneficia della formula/robustezza`;
- `il voto riflette...` quando non aggiunge un'informazione concreta;
- `abbiamo assegnato X commenti`;
- frasi che condensano troppi concetti in sequenza, ad esempio prezzo + processo + voltura + link interno nello stesso periodo.

Preferisci formulazioni più dirette:

- `Nei commenti su {tema} ricorrono soprattutto {segnale 1} e {segnale 2}.`
- `Il punto da controllare prima della scelta è {aspetto concreto}.`
- `I casi positivi parlano di {esperienza}, mentre le critiche riguardano {problema}.`
- `Su {x} commenti raccolti per {tema}, la parte più utile riguarda {implicazione pratica}.`
- `Ci sono {x} commenti su {tema} e la maggior parte cita {segnale}, mentre pochi casi segnalano {criticità}.`

Quando inserisci un link interno, non comprimere troppe informazioni nella stessa frase. Prima spiega il segnale dei commenti; poi collega il tema alla pagina interna più naturale.

## Desktop E Mobile

- La descrizione generale dell'intro resta sopra la CTA su desktop; su mobile va mostrata solo dopo la CTA finale dell'intro.
- Se il template usa un solo testo condiviso per desktop e mobile, resta entro circa 570 caratteri inclusi spazi, cioè circa 490 caratteri senza spazi.
- Se il template ha copy desktop e mobile separati, la versione mobile deve essere una compressione fedele del desktop: stesso numero commenti, stesso segnale principale, stessa cautela essenziale, ma in una frase più breve.
- Non introdurre su mobile un'interpretazione diversa da quella desktop e non eliminare il punto critico solo per accorciare.
- Varia l'inizio degli H2: alterna formule come `Nei {n} commenti...`, `Quando si parla di...`, `Questo è uno dei temi...`, `Abbiamo raccolto {n} commenti su...`. Non aprire tutte le sezioni con il numero, ma non trasformarle nemmeno tutte in `frase breve: numero commenti`.
- Il copy introduttivo deve dire che sono stati raccolti commenti di clienti ed ex clienti da diversi social media, organizzati per tema, e deve spiegare in poche parole cosa emerge per quel fornitore. Cambia ordine e formula da pagina a pagina.
- Il copy introduttivo deve nascere dal profilo specifico del fornitore; evita formule riutilizzate da altre pagine come semplice cambio di nome e numero.
- Alterna il soggetto del discorso: non fare sempre riferimento ai commenti come punto di partenza. Usa anche formulazioni dirette sul fornitore, ad esempio `{fornitore} viene percepito come...`, `{fornitore} convince quando...`, `sul tema X il fornitore appare...`, poi collega il segnale ai commenti.
- Evita di ripetere la struttura `abbiamo raccolto {n} commenti che descrivono...`; usala solo ogni tanto, insieme a formule più naturali centrate su fornitore, categoria o bisogno dell'utente.

## Ordine Logico

Ogni blocco editoriale dovrebbe fare almeno una di queste cose:

- spiegare cosa dicono i commenti;
- collegare il segnale a una decisione concreta;
- chiarire un limite del campione;
- distinguere esperienza diretta, dato aggregato e interpretazione editoriale.

Evita paragrafi che ripetono solo: `gli utenti parlano di X e Y`. Aggiungi sempre il perché è utile per chi legge.

Nel body resta vicino al contenuto dei commenti:

- cita temi, problemi, vantaggi e casi ricorrenti;
- fai capire che la lettura riguarda il campione complessivo analizzato, non solo i commenti visibili nelle card;
- non limitarti a dire `i commenti sono positivi/negativi`: aggiungi almeno uno o due dettagli concreti che spiegano perché, come prezzo fisso, promozione scaduta, call center, voltura, app, bolletta o reclamo;
- i commenti mostrati servono come esempi, mentre il testo editoriale deve sintetizzare anche ciò che non viene mostrato sotto forma di card;
- non giustificare il voto con la formula;
- se i commenti sono pochi, dillo in modo editoriale (`i commenti diretti sono pochi`) senza spiegare la correzione tecnica del punteggio;
- non usare il voto come soggetto principale di ogni paragrafo.

## Morfosintassi

- Usa articoli e preposizioni naturali: `il cambio del fornitore`, non `cambio fornitore` ovunque.
- Evita keyword exact match rigide se rendono la frase artificiale.
- Preferisci frasi complete a formule telegrafiche.
- Se una frase supera circa 30 parole, valuta se spezzarla.
- Preferisci connettivi semplici: `ma`, `per questo`, `quando`, `se`, `mentre`.
- Usa poco il punto e virgola. Nelle pagine recensioni deve essere raro: se una frase funziona con punto, virgola o due frasi separate, evita `;`.
- Non usare `;` come scorciatoia per condensare molte informazioni nello stesso periodo.
- Usa i due punti con misura. Evita la ripetizione seriale di aperture come `Assistenza: ...`, `Digitale: ...`, `Prezzi: ...` o `Il punto è: ...` nei paragrafi consecutivi.
- Se hai già usato i due punti in un blocco vicino, prova una struttura diversa: virgola, frase con `quando`, frase con `mentre`, oppure una frase diretta senza segno forte.
- Evita anche l'effetto opposto: troppe frasi brevi separate da punto rendono il testo a spezzatino.
- Fai attenzione soprattutto agli incipit degli H2: non aprire spesso con una frase breve chiusa da punto se la frase successiva completa lo stesso ragionamento.
- Se due frasi consecutive sono brevi e la seconda sviluppa direttamente la prima, valuta di unirle con una virgola o con un connettivo semplice come `perché`, `mentre`, `quando`, `se` o `ma`.
- Non trasformare i paragrafi in una sequenza di micro-frasi. Il discorso deve restare fluido e naturale.

Esempi di ritmo più naturale:

```text
Meno naturale: Le tariffe sono il punto più discusso. In circa 34 commenti si alternano risparmio reale e critiche nette.
Meglio: Le tariffe sono il punto più discusso, in circa 34 commenti si alternano risparmio reale e critiche nette.

Meno naturale: Per valutare il fornitore, il dato più utile non è il prezzo unitario preso da solo. Contano anche quota fissa, durata del blocco e costi di commercializzazione.
Meglio: Per valutare il fornitore, il dato più utile non è il prezzo unitario preso da solo, contano anche quota fissa, durata del blocco e costi di commercializzazione.
```

## Due Punti

Usa `:` solo in due casi:

- per introdurre un elenco;
- nello schema `termine: spiegazione`.

Dopo i due punti non usare la maiuscola, salvo nomi propri, sigle o denominazioni ufficiali.

Esempio ok:

```text
La categoria mostra due segnali: prezzi percepiti come alti e richiesta di maggiore chiarezza.
```

Esempio da evitare:

```text
Per scegliere il fornitore: Controlla prezzo, quota fissa e durata dell'offerta.
```

Meglio:

```text
Per scegliere il fornitore, controlla prezzo, quota fissa e durata dell'offerta.
```

## Grassetto

- Usa il grassetto su nuclei informativi utili: voti, categorie, azioni, rischi, segnali forti.
- Nei blocchi editoriali principali punta a circa il 15-30% di parole evidenziate: abbastanza da guidare la scansione, non così tanto da rendere il testo urlato.
- Non mettere in grassetto frasi intere troppo lunghe.
- Se tutto è evidenziato, nulla è davvero evidenziato.

## Internal Linking Nel Copy

Quando inserisci link interni, segui `references/internal-linking-guidelines.md` e usa `assets/data/internal-linking-database.md`.

Regole di scrittura:

- Non forzare link interni: una frase fluida senza link è meglio di un rimando poco necessario.
- Inserisci il link dentro una frase utile, non come rimando isolato.
- Varia la frase che introduce il link tra pagine diverse.
- Non usare sempre `consulta la guida su...`, `scopri di più su...`, `leggi anche...`.
- Preferisci anchor tecniche quando sono naturali: `bolletta luce e gas`, `cambio fornitore`, `voltura`, `subentro`, `domiciliazione bancaria`.
- Evita link nell'intro, salvo richiesta esplicita.
- Linka solo quando il rimando aggiunge un passaggio utile alla decisione dell'utente.

Esempi di inserimento variato:

- `Se il problema riguarda importi o voci poco chiare, può essere utile partire dalla lettura della <a href="...">bolletta luce e gas</a>.`
- `Quando il tema è il passaggio a un altro operatore, collega il ragionamento alla pagina sul <a href="...">cambio fornitore</a>.`
- `Nei casi legati a intestazione e dati del contratto, il rimando più naturale può essere la <a href="...">voltura</a>.`

## QA Rapido

Prima di consegnare, verifica:

- due categorie consecutive non iniziano con la stessa struttura;
- non ricorrono sempre gli stessi verbi (`emerge`, `segnala`, `parla di`);
- nel testo visibile non restano inglesismi evitabili o parole tecniche come `cluster`, `score`, `overall rating`, `scoring`;
- il body non contiene riferimenti a `formula`, `robustezza`, `sovrastimare`, `abbiamo assegnato`, `per questa generazione`, `pagine Papernest consultate`;
- il body non contiene riferimenti a logiche interne di selezione, come `commenti primari`, `commenti secondari`, `rimandi secondari`, `campione diretto`, `fallback`;
- pattern come `non solo`, `non dà un verdetto unico`, `va letta con attenzione` non ricorrono come formule automatiche;
- la pagina non attiva più segnali AI/spam nella checklist di `references/spam-ai-detection.md`;
- il ritmo rispetta almeno in modo qualitativo `references/italian-patterns.md`: frasi non tutte uguali, connettivi vari, punteggiatura naturale;
- il punto e virgola non è usato in modo ricorrente nel testo visibile;
- non ci sono sequenze di micro-frasi che fanno sembrare il testo un elenco mascherato;
- i link interni non usano formule ripetute e non sono inseriti solo perché esiste una keyword linkabile;
- i grassetti sono presenti sui punti importanti, con densità indicativa 15-30% nei blocchi editoriali principali;
- gli accenti sono corretti;
- il testo non contiene forme ASCII come `e'`, `perche'`, `piu'`, `qualita'`;
- nessun commento utente è stato corretto o riscritto.
