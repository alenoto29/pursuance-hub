# Prova telefono P1 · in corso

Owner richiede di vedere e testare l’app dal telefono prima del prompt nuova chat. Preview temporanea autorizzata, senza modifica dei sorgenti P1: runner ignorato `.tmp/agent-workspace-phone-preview.py`, DB separato `personal/tools/agent-workspace/data/mobile-preview/`, sole fixture. Credenziali escluse da git e output.

Serve foreground privato verso loopback 4736, configurazione precedente Serve/Funnel vuota. Waitress considera X-Forwarded-Proto solo da loopback; Host/Origin esatti, cookie Secure/HttpOnly/SameSite Strict, login token e CSRF della app conservati. Nessuna fiducia in header identità. Stato e URL machine-specific nel file ignorato `.tmp/agent-workspace-phone-state.json`.

Verifiche HTTPS dal Mac: pagina 200 con TLS verificato, lettura anonima 401, login 200, bootstrap 200 con 8 worker, cookie Secure/HttpOnly verificati, logout 200. Token della sola preview copiato negli appunti Mac senza stamparlo.

**Prova fisica app: in attesa del riscontro owner**, non ancora PASS. P0 acquisita senza ripetere spike, fasi 7.1–7.5 non dichiarate completate. Al termine registrare riscontri, dati dispositivo se forniti, eventuali difetti; fermare i due processi foreground e verificare stop, salvo richiesta esplicita di tenere aperto. Poi consegnare prompt per nuova chat dal task 3.1.

## Esito owner e chiusura

Owner: «ok funziona tutto», dopo accesso alla preview fisica e istruzioni per messaggio, cambio DM/bozza e chiusura/riapertura. Conferma generale positiva; non sono stati raccolti risultati separati per ogni azione, versione iOS/Safari o prova fuori Wi-Fi. Gruppo e brief sul telefono non osservati separatamente. Non trasformare questa accettazione in completamento dei gate remoti 7.1–7.5.

Processi preview e Serve foreground fermati. Serve status `{}`, porta loopback 4736 chiusa. DB di prova conservato nella directory ignorata per eventuale riscontro; nessuna cancellazione dei dati owner. Appunti e finestra TextEdit possono contenere ancora il token della preview fermata. Nessuna modifica dei sorgenti P1, nessuna modifica DuoCodex. Prossimo task 3.1.
