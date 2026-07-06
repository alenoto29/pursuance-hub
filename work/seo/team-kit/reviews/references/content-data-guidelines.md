# Content And Data Guidelines

Linee guida generiche per generare pagine recensioni da template Papernest.

## Input Minimi

- Nome fornitore e slug pagina.
- File Excel o Markdown con commenti, anche non clusterizzati.
- Numero commenti da dichiarare nella pagina HTML.

Prima di generare la pagina, i commenti devono passare dalla pipeline:

```text
commenti grezzi
→ export clustering
→ export sentiment
→ score cluster + overall
```

L'export clustering è la fonte per posizionare i commenti negli H2 corretti.

Il numero commenti dichiarato in pagina serve solo al testo editoriale. Per scoring, report e audit usa sempre i commenti reali validi dell'Excel/export. Quando il numero dichiarato è diverso dal conteggio reale, distribuiscilo nelle categorie in modo casuale controllato e plausibile, senza cambiare `n_k`, `Score_k` o overall.

Vincoli della distribuzione editoriale:
- somma esatta uguale al totale dichiarato;
- almeno 1 commento dichiarato per categoria;
- valori plausibili e non eccessivamente sbilanciati;
- distribuzione variata tra fornitori, ma riproducibile quando possibile;
- nel testo puoi usare `circa`, `più di`, `quasi` o arrotondamenti leggeri per naturalezza, ma i numeri non devono far percepire un totale molto diverso;
- uso limitato al copy visibile, mai alla formula.

Da recuperare autonomamente, non da chiedere come input salvo blocco:

- logo o asset immagine da `references/loghi_fornitori_wordpress.md` / `references/provider-assets.md`
- offerte principali e link Papernest seguendo `references/offers-source-guidelines.md`
- rating, ranking, score cluster e overall dalla pipeline commenti e `references/scoring-method.md`
- 13 competitor da confrontare, usando il set default in `references/provider-assets.md`

## Fonti Preferite

- Sito ufficiale del fornitore per contatti, condizioni, servizi e app.
- Pagine Papernest già pubblicate per link interni e naming coerente.
- Trustpilot, Google review, app store o community solo se il dato è verificabile e datato.
- ARERA o fonti istituzionali per dati regolatori, mercato energia, condizioni generali.
- Database interno link Papernest: `assets/data/internal-linking-database.md`.
- `assets/data/export nrj0 17-04.xlsx` non è fonte di internal linking; usalo solo come fallback per esempi di card/markup offerte se non riesci a replicare dal template o dalle pagine Papernest.

## Metodo Recensioni

- Non mescolare recensioni di periodi o Paesi diversi senza indicarlo.
- Non trasformare una singola recensione in un trend.
- Per ogni cluster, separare segnali positivi, segnali critici e sintesi editoriale.
- Ogni commento mostrato nella pagina deve provenire dall'export clustering o da un file già validato con la guida clustering.
- Gli H2 commenti devono usare `cluster_consigliato`, non il cluster storico se è stato corretto in audit.
- Mostrare idealmente almeno 4 commenti per categoria. Se non ci sono abbastanza commenti primari, usare commenti con quella categoria in `cluster_secondario`; 3 card è il minimo obbligatorio solo quando il dataset non consente di arrivare a 4.
- Non mostrare lo stesso commento in più H2: se un commento secondario viene usato per riempire una categoria povera, non va riusato nella categoria principale.
- Se tutti i cluster sono poveri o non ci sono secondari sufficienti, dichiarare il limite nel report invece di duplicare commenti.
- Gli score dell'intro devono usare `Score_k` calcolato per cluster, non stime editoriali parallele.
- Se usi commenti reali, conserva:
  - piattaforma
  - autore o canale quando consentito
  - data o periodo
  - URL/fonte nel source log
- Non parafrasare i commenti usati nelle card: il testo deve restare identico alla fonte. Usa parafrasi solo nelle sezioni editoriali di analisi, mai dentro le card commento.

## Cluster Standard

Usa questi 5 cluster come struttura fissa. Puoi adattare il copy interno ai dati del fornitore, ma non cambiare ordine o anchor senza conferma esplicita.

| Cluster | Quando usarlo | Esempi segnali |
|---|---|---|
| Tariffe e risparmio | sempre per energia | prezzo, PUN, prezzo fisso, sconti, confronti |
| Assistenza e cambio tariffa | sempre | tempi risposta, chiarezza operatori, reclami |
| App, bolletta e digitale | se esiste area/app | UX app, bolletta digitale, autolettura |
| Attivazione e cambio fornitore | sempre | onboarding, switch, voltura/subentro |
| Reputazione e trasparenza | sempre | fiducia, comunicazione, sorpresa in bolletta |

## Rating E Coerenza Numerica

- Una scala deve restare coerente in tutta la pagina.
- Se il voto è `7,4/10`, barre e categorie non devono suggerire un ranking diverso senza spiegazione.
- Le barre voto categoria vanno calcolate dalla scala 0-10, non scelte a occhio.
- Nel body non usare barre percentuali positivi/neutri/negativi per categoria; mostra invece il voto della categoria subito prima dell'H3 `Analisi`.
- Colori consigliati:
  - alto: verde
  - medio: arancione
  - basso/critico: rosso
- Evitare decimali falsamente precisi se la fonte non supporta quella granularità.

## Competitor

Il comparatore deve avere sempre 14 provider totali:

- fornitore principale
- 13 competitor

Il fornitore principale resta sempre visibile nel confronto. L'utente può selezionare fino a 4 competitor, quindi il confronto massimo è principale + 4 altri provider.

Scegli competitor comparabili per almeno uno di questi criteri:
- stesso segmento energia luce/gas
- stesso posizionamento prezzo/digitale
- stesso livello notorietà
- stessa tipologia cliente target
- competitor che rankano nella SERP o nel mercato Papernest

Non scegliere competitor solo per riempire la tabella. Aggiungi una nota breve sul perché sono comparabili se il confronto non è ovvio.

## Internal Linking

- Usa come fonte primaria `assets/data/internal-linking-database.md` seguendo `references/internal-linking-guidelines.md`.
- Preferisci link interni naturali su bisogni reali: numero verde, voltura, subentro, cambio fornitore, bolletta, offerte luce/gas.
- Non forzare internal linking: se il link non aggiunge valore, privilegia la qualità della frase e ometti il link.
- Non forzare link in ogni paragrafo.
- Non riusare sempre la stessa anchor, la stessa frase di ingresso o la stessa formula sintattica tra pagine diverse.
- Controlla che gli URL siano aggiornati e coerenti con la sezione.

## QA Editoriale

- Ogni H2 deve essere breve, utile e non spammy.
- Evita titoli tutti con la stessa struttura.
- Il testo deve aiutare a decidere, non solo descrivere.
- Per tono, varietà delle frasi, uso dei due punti e formule non ripetitive, applica `references/editorial-writing-guidelines.md`.
- Nel testo visibile evita inglesismi e parole tecniche non necessarie: `cluster`, `score`, `overall`, `rating` e `scoring` vanno sostituiti con alternative italiane quando non sono dentro codice, report o dati.
- Segnala dati non verificati invece di renderli assertivi.
- Rimuovi placeholder tecnici prima dell'output finale se non gestiti da WordPress.
