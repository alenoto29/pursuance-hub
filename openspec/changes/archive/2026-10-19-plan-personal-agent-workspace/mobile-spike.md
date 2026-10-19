# Task 1.6 · preparazione prova privata iPhone · 2026-10-15

Stato: **PREPARED, NOT PASSED**. **Correzione owner: l’host è l’altro Mac. Inventario e prove qui sotto riguardano il Mac di preparazione; ripetere l’inventario sul target e non installare Tailscale qui.** Alessandro conferma telefono disponibile; propone Wi-Fi e possibile hotspot. Configurazione di prova prevista: Mac sul Wi-Fi, iPhone con Wi-Fi spento e rete mobile attiva. L’hotspot può dare connettività al Mac se manca un’altra rete, ma non sostituisce la prova della rotta privata.

## Inventario e proposta concreta

Controllati PATH e directory applicazioni standard: nessun client Tailscale, cloudflared o ngrok trovato, né app Tailscale nella directory standard. Questo non prova l’assenza di installazioni in directory personalizzate; nessun tool è stato installato automaticamente.

Proposta: **Tailscale su Mac e iPhone con lo stesso account personale**, HTTPS tramite **Serve** verso la fixture in ascolto su `127.0.0.1:4735`. Non serve aprire porte sul router. Serve è privato alla tailnet; non viene proposto né attivato Funnel. Prima di usare una configurazione esistente, controllare `tailscale serve status` e `tailscale funnel status` per evitare sovrascritture o esposizioni preesistenti.

Documentazione corrente verificata: piano Personal gratuito per uso non commerciale. Account con identità personale viene normalmente inserito nel Personal; un dominio aziendale può avviare una trial. Prima della prova verificare nel proprio account il piano effettivo e non attivare piani a pagamento. Uso lavorativo futuro e relativi costi restano da riconfermare in 7.1. Elettricità/dati mobili non misurati, non considerati zero.

L’installazione aggiunge un client VPN, autorizzazione di rete di macOS/iOS e un login a servizio esterno: richiede scelta esplicita dell’owner, non dedotta dalla disponibilità del telefono. Account/permessi VPN sono confermati dall’owner; nessuna credenziale va incollata in chat. È stata preparata la fixture prima della richiesta di installazione.

## Fixture già pronta

Directory `.tmp/workspace-mobile-spike/`, app separata dal mock e dagli agenti. Riusa soltanto il venv Flask dello spike stack, senza nuove dipendenze.

- Pagina read-only con codice fresco e orario UTC, `Cache-Control: no-store`.
- Richiede `STUDIO_OWNER_LOGIN` configurato esplicitamente; valore assente impedisce avvio.
- Accetta solo header owner corrispondente ricevuto dal proxy loopback. La garanzia di rimozione degli header client viene da Serve e va provata sulla rotta reale, non dal test locale.
- Nessun dato personale nella pagina, nessuna API AI, nessun file del repo esposto, nessuna modifica del prototipo su 4733.
- Ledger locale `requests.jsonl` registra orario, esito e codice; non registra email o token.

`check_local.py` è stato eseguito con l’ambiente Flask e dati fittizi. **Sette check locali PASS**: header mancante/owner errato negati; header simulato da IP non-loopback negato; owner corrispondente via proxy simulato accettato; codice non riusato; cache disattivata; identità omessa dalla pagina; configurazione owner vuota rifiutata. Alcuni controlli condividono un caso, elenco completo in `local-checks.json`.

Queste sono prove Flask con client simulato: **Tailscale, HTTPS e iPhone fisico non sono ancora testati**. Un processo sul Mac può simulare header loopback: il confine di fiducia è il Mac owner e Serve, non un’identità crittografica applicativa già implementata. Nessun servizio è rimasto in ascolto in attesa dell’installazione.

## Esecuzione dopo scelta esplicita

1. Installare Tailscale dalla fonte ufficiale su entrambi; owner effettua login con lo stesso account personale e approva i permessi VPN. Controllare piano effettivo, stato dispositivi e identità owner.
2. Registrare variante/versione del client Mac e percorso CLI, senza sovrascrivere eventuale configurazione Serve esistente.
3. Avviare la fixture con il login owner reale in `STUDIO_OWNER_LOGIN` (non scrivere quel valore nei documenti versionati), usando `.tmp/workspace-stack-spike/.venv/bin/python .tmp/workspace-mobile-spike/app.py`.
4. Avviare **in foreground** la rotta Serve alla porta locale 4735, dopo verifica `serve --help` della versione installata. Comando documentato da verificare: `tailscale serve 4735`. Il consenso HTTPS è completato dall’owner se richiesto. Prendere l’URL HTTPS reale emesso dalla CLI, mai inventarlo.
5. Mac resta connesso e acceso; iPhone Wi-Fi spento, dati mobili e Tailscale attivi. Aprire l’URL in Safari, leggere il codice, verificare corrispondenza col ledger e HTTPS senza errori certificato.
6. Chiudere e riaprire Safari, ricaricare: nuovo codice nel ledger. Con Tailscale spento e Wi-Fi ancora spento, l’URL privato non deve essere accessibile. Riabilitare la rete privata e riprovare. Mancanza di accesso non viene interpretata come task accettato.
7. Annotare modello/iOS/browser dichiarati dall’owner, reti utilizzate, codice/evidenza e limiti. Arrestare Serve con Ctrl+C e la fixture con Ctrl+C; confermare indisponibilità dell’URL. Non usare reset globale della configurazione di rete. Se owner desidera tenere il client per l’app, non disinstallarlo arbitrariamente.

## Ledger attuale

| Verifica | Stato |
|---|---|
| Telefono disponibile | Confermato dall’owner |
| Fonti di costo e rete | Controllate, piano effettivo account non ancora verificato |
| Fixture e dinieghi locali simulati | PASS |
| Installazione/autenticazione Tailscale | Da autorizzare e svolgere |
| HTTPS reale e owner-only da iPhone mobile | NOT RUN |
| Chiusura/riapertura e rete privata disattivata | NOT RUN |
| Stop effettivo del servizio privato | NOT RUN |

Gate 1.6 resta aperto. La fondazione 2.1 non viene avviata sulla base di questi check preparatori.

## Fonti primarie

- [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve): rete privata, HTTPS, identity headers e ascolto backend solo su localhost.
- [Prezzi Tailscale](https://tailscale.com/pricing): Personal non commerciale, iscrizione personale e trial per domini aziendali.
- [Installazione Mac](https://tailscale.com/docs/install/mac) e [iPhone](https://tailscale.com/docs/install/ios): client ufficiali e accesso dispositivi.
