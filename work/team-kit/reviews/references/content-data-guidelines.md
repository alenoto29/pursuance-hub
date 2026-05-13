# Content And Data Guidelines

Linee guida generiche per generare pagine recensioni da template Papernest.

## Input Minimi

- Nome fornitore e slug pagina.
- File Markdown con commenti divisi per cluster.

Da recuperare autonomamente, non da chiedere come input salvo blocco:

- logo o asset immagine da `references/loghi_fornitori_wordpress.md` / `references/provider-assets.md`
- offerte principali e link Papernest seguendo `references/offers-source-guidelines.md`
- rating, ranking e score cluster provvisori da commenti e `references/scoring-method.md`
- 8 competitor da confrontare, usando il set default in `references/provider-assets.md`

## Fonti Preferite

- Sito ufficiale del fornitore per contatti, condizioni, servizi e app.
- Pagine Papernest gia' pubblicate per link interni e naming coerente.
- Trustpilot, Google review, app store o community solo se il dato e' verificabile e datato.
- ARERA o fonti istituzionali per dati regolatori, mercato energia, condizioni generali.
- Database interno link Papernest quando disponibile.
- `assets/data/export nrj0 17-04.xlsx` come fallback per esempi di card/markup offerte se non riesci a replicare dal template o dalle pagine Papernest.

## Metodo Recensioni

- Non mescolare recensioni di periodi o Paesi diversi senza indicarlo.
- Non trasformare una singola recensione in un trend.
- Per ogni cluster, separare segnali positivi, segnali critici e sintesi editoriale.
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
- Se il voto e' `7,4/10`, barre e categorie non devono suggerire un ranking diverso senza spiegazione.
- Le percentuali barra vanno calcolate dalla scala, non scelte a occhio.
- Colori consigliati:
  - alto: verde
  - medio: arancione
  - basso/critico: rosso
- Evitare decimali falsamente precisi se la fonte non supporta quella granularita'.

## Competitor

Il comparatore deve avere sempre 9 provider totali:

- fornitore principale
- 8 competitor

Il fornitore principale resta sempre visibile nel confronto. L'utente puo' selezionare fino a 4 competitor, quindi il confronto massimo e' principale + 4 altri provider.

Scegli competitor comparabili per almeno uno di questi criteri:
- stesso segmento energia luce/gas
- stesso posizionamento prezzo/digitale
- stesso livello notorieta'
- stessa tipologia cliente target
- competitor che rankano nella SERP o nel mercato Papernest

Non scegliere competitor solo per riempire la tabella. Aggiungi una nota breve sul perche' sono comparabili se il confronto non e' ovvio.

## Internal Linking

- Preferisci link interni naturali su bisogni reali: numero verde, voltura, subentro, cambio fornitore, bolletta, offerte luce/gas.
- Non forzare link in ogni paragrafo.
- Non riusare sempre la stessa anchor.
- Controlla che gli URL siano aggiornati e coerenti con la sezione.
- Se esiste un database link interni, usalo come fonte primaria.

## QA Editoriale

- Ogni H2 deve essere breve, utile e non spammy.
- Evita titoli tutti con la stessa struttura.
- Il testo deve aiutare a decidere, non solo descrivere.
- Segnala dati non verificati invece di renderli assertivi.
- Rimuovi placeholder tecnici prima dell'output finale se non gestiti da WordPress.
