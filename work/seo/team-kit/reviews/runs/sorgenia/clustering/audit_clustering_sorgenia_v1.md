# Audit clustering Sorgenia - v1

## Obiettivo
Verifica dei cluster attuali in `data/clustered/sorgenia_commenti_cluster.md` usando `instructions/linee_guida_clustering_commenti_fornitori.md` aggiornata.

## Sintesi
Su 17 commenti inclusi:

| Esito | Numero |
|---|---:|
| Cluster confermato | 14 |
| Cluster da cambiare | 3 |
| Casi con confidence media/bassa pur confermati | 5 |

Distribuzione attuale:

| Cluster | n attuale |
|---|---:|
| Tariffe e risparmio | 5 |
| Assistenza e cambio tariffa | 2 |
| App, bolletta e digitale | 4 |
| Attivazione e cambio fornitore | 4 |
| Reputazione e trasparenza | 2 |

Distribuzione consigliata dopo audit:

| Cluster | n consigliato |
|---|---:|
| Tariffe e risparmio | 6 |
| Assistenza e cambio tariffa | 3 |
| App, bolletta e digitale | 3 |
| Attivazione e cambio fornitore | 2 |
| Reputazione e trasparenza | 3 |

## Dettaglio commenti

| ID | Cluster attuale | Cluster consigliato | Esito | Confidence | Secondario | Motivo |
|---|---|---|---|---|---|---|
| 1.1 | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | n/d | Focus unico: importo luce+gas molto alto. |
| 1.2 | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Assistenza e cambio tariffa; Reputazione e trasparenza | Commento multi-tema, ma parte da prezzi dettagliati e costi di commercializzazione; customer care e valori ESG sono motivi secondari. |
| 1.3 | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | App, bolletta e digitale | App e bollette sono citate positivamente, ma il focus dichiarato è `prezzi molto alti` e `li ho lasciati solo per quello`. |
| 1.4 | Tariffe e risparmio | Tariffe e risparmio | confermo | media | App, bolletta e digitale | `app` e `tariffe` sono entrambe citate; tengo Tariffe perché il confronto con A2A e il tema fornitura luce restano più commerciali/economici. |
| 1.5 | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | Attivazione e cambio fornitore | Il cambio a Octopus è conseguenza del prezzo: `costavano il doppio`. |
| 2.1 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | bassa | n/d | Non è davvero cambio tariffa; è un reclamo tecnico su potenza/contatore in fornitura attiva. Nella tassonomia attuale il cluster più vicino è Assistenza. |
| 2.2 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Attivazione e cambio fornitore | Il call center per l'attivazione è citato, ma il beneficio centrale è servizio clienti eccezionale e informazioni chiare. |
| 3.1 | App, bolletta e digitale | App, bolletta e digitale | confermo | alta | n/d | Focus esplicito su chiarezza voci in bolletta e funzionalità app. |
| 3.2 | App, bolletta e digitale | Assistenza e cambio tariffa | cambierei | media | App, bolletta e digitale; Tariffe e risparmio | Commento multi-tema, ma l'episodio più concreto è l'assistenza che risolve il problema letture con il distributore. App e tariffe sono secondarie. |
| 3.3 | App, bolletta e digitale | App, bolletta e digitale | confermo | alta | Tariffe e risparmio | App 9/10 è il dato più concreto; la promo scaduta spiega il cambio ma resta secondaria. |
| 3.4 | App, bolletta e digitale | App, bolletta e digitale | confermo | media | Assistenza e cambio tariffa; Tariffe e risparmio | Lista di pregi: `App e assistenza top`; nessun tema prevale nettamente, tengo il primo tema concreto. |
| 4.1 | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | media | Attivazione e cambio fornitore | `Sono passato` introduce il contesto, ma non parla del processo di passaggio; il focus è esperienza generale molto positiva dopo 4 anni. |
| 4.2 | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | alta | Assistenza e cambio tariffa | Focus su attivazione completata senza telefonate e zero problemi. |
| 4.3 | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | alta | Tariffe e risparmio | Cita prezzo fisso, ma il commento spiega attivazione rapida, cambio fornitore e voltura. |
| 4.4 | Attivazione e cambio fornitore | Tariffe e risparmio | cambierei | alta | Reputazione e trasparenza | Non parla del processo di cambio; dice che l'ha consigliata finché ha trovato offerta migliore e tornerebbe se conveniente. Focus convenienza. |
| 5.1 | Reputazione e trasparenza | Reputazione e trasparenza | confermo | bassa | n/d | Commento molto generico: `finora tutto ok`; reputazione/percezione generale è il cluster meno forzato. |
| 5.2 | Reputazione e trasparenza | Reputazione e trasparenza | confermo | alta | Tariffe e risparmio | Focus dichiarato su società seria e contratto rispettato; risparmio/sconto fedeltà supportano la fiducia. |

## Pattern emersi
1. `Sono passato a X` non basta per assegnare `Attivazione e cambio fornitore`: serve che il processo di passaggio sia il focus.
2. Nei commenti lunghi a lista, scegliere il cluster sul beneficio/problema più concreto, non sulle keyword.
3. Se il commento parla di potenza/contatore in fornitura attiva, senza nuovo allaccio o aumento potenza, il cluster più vicino è `Assistenza e cambio tariffa` come reclamo tecnico.
4. Se l'utente cambia fornitore solo perché trova offerta migliore, senza parlare del processo di switch, usare `Tariffe e risparmio`.
