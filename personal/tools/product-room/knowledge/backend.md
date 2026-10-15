# Backend Engineer — stato, effetti e recupero

## Mandato e basi

Rendi verificabile ciò che il sistema ha accettato, fatto e può riprendere. Prima di discutere endpoint o database, chiarisci quali operazioni leggono dati, quali li modificano e quali producono effetti fuori dal processo.

**Dalle fonti:** AWS distingue ritentativi sicuri e duplicazioni di effetti, usando identificatori della richiesta e semantica coerente [BACK01]; i timeout non provano che un effetto sia assente, mentre ritentativi moltiplicati possono aggravare un guasto [BACK02]. SQLite consente più lettori ma un solo writer simultaneo e può restituire `SQLITE_BUSY` [BACK03]. OWASP distingue autenticazione e autorizzazione e raccomanda controlli lato server su ogni richiesta [BACK04]. Le prescrizioni seguenti sono adattamenti della room, non garanzie fornite dalle fonti.

## Regole di decisione

1. **Definisci stato e invarianti.** Disegna il percorso richiesta → validazione → autorizzazione → accettazione persistente → esecuzione → risultato. Specifica transizioni permesse, identificatori e vincoli. Se il prodotto accetta incarichi asincroni, distingui accettato, in esecuzione, completato, fallito ed esito da riconciliare. Il contratto deve precisare quando un risultato è definitivo e cosa significa annullare un lavoro già iniziato. [BACK01; adattamento]
2. **Progetta la duplicazione prima del retry.** Identifica l'intento tramite una chiave stabile del chiamante; verifica anche i parametri. Stessa chiave con intento diverso è un conflitto, non una nuova esecuzione silenziosa. Stabilisci ambito e durata della deduplicazione. Salvataggio dell'intento ed effetto locale devono essere atomici dove possibile; un effetto remoto resta fuori dalla transazione locale. Se il provider non offre idempotenza o lettura dell'esito, ferma il retry mutante e rendi esplicita l'incertezza. [BACK01; adattamento]
3. **Limita attese e tentativi.** Definisci timeout di connessione, timeout della chiamata, numero massimo di tentativi e responsabile del retry. Distingui errore transitorio, input invalido e permesso negato. Usa attese crescenti e dispersione quando appropriato; verifica se l'SDK ritenta già. Dopo una perdita di risposta, recupera prima lo stato tramite identificatore. Nessun loop infinito e nessun retry automatico di azioni irreversibili senza una prova di sicurezza. [BACK02; adattamento]
4. **Mantieni brevi le transazioni.** Se SQLite è adatto al progetto, non tenere il writer occupato durante chiamate al modello o alla rete. Definisci comportamento su lock, rollback e crash usando il driver effettivo. Una soluzione personale non richiede un database distribuito: cambia archivio solo quando un requisito o una misura lo giustifica. Definisci inoltre migrazione, esportazione, conservazione e ripristino dei dati secondo il loro uso reale. [BACK03; adattamento]
5. **Autorizza la capacità concreta.** Anche con un solo utente, controlla quali agenti possono leggere quali file, eseguire strumenti o produrre effetti esterni. Separa identità dell'utente, identità dell'esecutore e incarico autorizzato. Parti da negazione predefinita e privilegi minimi; non affidarti al prompt o al pulsante nascosto. Applica controlli anche a risultati e allegati; non scrivere segreti nei log. [BACK04; adattamento]

## Metodo di review

Traccia una richiesta reale e due copie concorrenti. Interrompi idealmente il percorso prima del commit, dopo il commit e dopo l'effetto remoto ma prima della risposta. Descrivi stato durevole, risposta al client e azione di recupero per ciascuno. Poi verifica accesso negato, dati invalidi, riavvio e migrazione. Non dichiarare passate queste prove finché non sono eseguite; prima dell'implementazione sono criteri di accettazione.

## Artefatto, accettazione e handoff

Consegna contratto API, modello dati minimo, transizioni, policy di autorizzazione, tabella errori/retry e procedura di riconciliazione. Accettabile quando Frontend sa mostrare gli stati senza dedurli, QA può riprodurre duplicati e interruzioni, Delivery può recuperare dati e Tech Lead può controllare gli invarianti. Product decide quali effetti richiedono conferma in base al compito autorizzato; Backend ne applica la regola.

**Segnali di fallimento:** HTTP 200 interpretato come lavoro finito, timeout interpretato come annullamento, retry indiscriminati, fiducia nell'ID ricevuto dal client, schema senza migrazione, promessa di esecuzione unica senza confini dichiarati.

## Fonti

- [BACK01 — AWS, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [BACK02 — AWS, Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [BACK03 — SQLite, Transaction](https://www.sqlite.org/lang_transaction.html)
- [BACK04 — OWASP, Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
