# P7 · riconnessione · prova in corso · 16 ottobre 2026

**48/57,7.4 aperto.** Owner segue piano su rete mobile conWiFi spento:iPhone15/iOS18.6.2,Studiofixture. Dopo istruzioni su invioA,chiudi/riapri,disattivazioneTailscaleiPhone einvioB,risponde «offline». È riscontro della fase nonconfermata,non attestazione di tutte le prove remote.

Verifica MacDBsolalettura:marker P74-A-B6FF presenteuna volta conunica runsimulation completed;marker P74-B-B6FF assente. Nessuna runreale. UI dichiarata nonconfermata concorda conassenza B sulserver. Fonte:evidenza before-reconnect.json in implementation-evidence/2026-10-16-p7-reconnect/.

Ora richiesto recupero dellaSTESSArichiesta pending dopo riattivazioneTailscaleiPhone,senza nuovo intento. Attesa riscontrofisico econtrollo serverpostrecupero. Nessun replaydi esitiincerti/provider;0provider. Previewtemporanea mantenuta. Macoffline edesitoAckperso richiedono evidenza distinta:non attestati dal solo TailscaleiPhoneoff.

## Dopo «recuperato»

Owner riporta «recuperato». Snapshot successivo:markerA duevolte con due request_id distinti,ciascuno conuna solaresimulata completed;markerB assente. Payloadidentico perledue richieste. Nessuna prova diduplicazione dellastessachiave;potrebbe essere statoriutilizzato iltestoA come nuovoinviooffline. Non attribuire lacausa senza chiarimento. Chiesto seil messaggio pending fosse A inveceB,senza nuovoinvio. Evidenze after-reconnect.json erecovery-discrepancy.json;7.4restaaperto,48/57.0provider.

## Chiarimento acquisito

Owner: «ah si ma ok fa niente, arriva». Conferma uso del testoA anche nella richiesta pending offline. La differenzaA1→A2 corrisponde a dueintenti conchiavidiverse;nuovaintenzione primaassente epoi recuperata conunasola run. Bnonèstatousato. Ilchiarimento risolve lamappatura deltest,non autorizza reinvii ignoti. Riconnessione fisica mobile acquisita come riscontroowner +snapshotserver;resta verificaMac disconnesso. Nessunprovider.

## Chiusura7.4

**7.4 PASS,49/57,prossimo7.5.** Chiarimentoowner acquisito e recupero mobile verificato con snapshotprima/dopo:dueintenti distinti conlostessotestoA,una run ciascuno,Bnonusato. Nessuna deduplicazione pertesto promessa:contratto perchiave/intento.

Mac veramente disconnesso dalla retep privata conTailscale down:statoStopped,URLprivato nonrisolvibile/irraggiungibile,curl exit6. App eDB locali restano attivi. Prima della disconnessione nuovamarkerfixture accettata;dopo,un'altra richiestarimane pendingbrowser conUUID persistito eassenteDB. Ripristino conpreferenza accept-routespreesistente:Running,stessarouteHTTPS,anonimo401;recupero UUIDesatto una volta,reload mostra una bollaowner perintento. **6controlli Chrome suveroHTTPS PASS**,nessunset_offline/emulazione delladisconnessione. Nonè provaMacsospeso. Evidenze mac-network/ inclusecapture screenshot,risultati escript;nessunsegreto.

CasoACKpersodopocommit riusa regressione14controlliHTTP giàacquisita:intercettazione/faultinjection dichiarata,non timingsfisiciiPhone. Evento/cursor erichiestestabili recuperati senza duplicati. Nessuncodiceapplicativo modificato;106backend econtrollilocaliriusati,nientetestextra gratuiti.0provider/replay;previewfixturemantenuta temporaneamente per7.5. Gate7.5,Macsospeso epercorsoDM/gruppo/council/incaricoremoto ancoraaperti.
