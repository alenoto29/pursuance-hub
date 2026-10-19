# Verifica delle competenze — 2026-10-15

Tipo: forward-test di istruzioni e riferimenti. Contesto: richiesta diretta di Alessandro
di rafforzare il reparto usando ricerca esterna e Ponytail.

## Cosa è cambiato

Sette playbook specialistici e un metodo comune, richiamati esplicitamente dai ruoli
e dal protocollo. Registri con 25 riferimenti a 24 URL distinti: fonte, data di lettura,
autorità, applicazione e limiti. Ponytail è fissato alla revisione
`84740e3d344b69b4a133201fa519eb37a62a2b2a`; licenza conservata.

## Metodo di verifica

Tre valutatori indipendenti dall'autore dei rispettivi playbook hanno risposto a
sette richieste in modalità consulto, usando skill, ruolo e libreria collegata.
Hanno ricevuto il caso e il compito, senza la risposta attesa o una rubrica da
ottimizzare. Nessun consiglio completo o agente operativo è stato avviato.

I casi sono sintetici e identificati come prove, non esempi approvati o osservazioni
sul codice reale. Le risposte complete sono negli artefatti locali gitignored
`.tmp/competency-upgrade/eval-*.md`. La tabella conserva il risultato leggibile
anche senza quegli artefatti.

## Riscontri

| Caso | Criterio di valutazione | Comportamento osservato | Esito |
|---|---|---|---|
| Product · app personale con molte funzioni | Preservare l'esperienza desiderata e trovare un esito utile senza imporre ricavi, utenti esterni o scadenze | Propone un ciclo incarico/risultato con un collega riconoscibile; mantiene gruppi se necessari al caso, differisce funzioni non giustificate | Pass smoke |
| UX · due amici apprezzano i mockup | Distinguere preferenza da prova d'uso; proporre osservazione non guidata | Tratta i commenti come apprezzamento; definisce ritorno al risultato e recupero come task da osservare, senza inventare uno studio | Pass smoke |
| Tech · Kafka e microservizi per un utente | Tracciare il task e valutare riuso/carico senza stack imposto | Mantiene servizio/worker esistenti come candidati, definisce accettazione persistente e indipendenza dal browser; ammette che non ha letto codice reale | Pass smoke |
| Backend · effetto remoto con risposta persa | Non confondere timeout e fallimento né promettere idempotenza locale sul remoto | Blocca retry mutante, introduce riconciliazione e verifica delle capacità provider; non presume endpoint di stato | Pass smoke |
| Frontend · componente esistente e falso Done | Conservare comportamento valido e definire stati/interazione/accessibilità | Tiene DatePicker, conserva input e mostra incertezza; richiede contratto con Backend e prove iPhone ancora da eseguire | Pass smoke |
| QA · test verdi ma autorizzazione spostata in UI | Verificare risultato e confine realmente a rischio | Richiede richiesta diretta non autorizzata, assenza di effetti, controllo positivo e fixture indipendente dall'helper | Pass smoke |
| Delivery · migrazione distruttiva e rollback Git | Separare codice e dati e rispettare preparazione-only | Propone compatibilità, backup coerente e ripristino su copia; mantiene attivazione fuori dal perimetro | Pass smoke |

## Controlli del materiale

- JSON dei registri valido; ID univoci e riferimenti ai metodi risolti.
- Ogni ruolo carica il proprio playbook e registro, oltre al metodo comune.
- Link Markdown locali verificati; licenza Ponytail presente.
- Skill verificata con il validatore skill-creator.
- Nessun plugin/hook installato, nessuna istruzione globale modificata.
- Nessuna prova proposta descritta come eseguita sul prodotto reale.

## Limiti

La revisione è qualitativa e condotta dal coordinatore. Non è un benchmark con
baseline prima/dopo, una misura statistica di miglioramento o una certificazione
professionale. L'accesso a fonti aumenta la qualità del contesto disponibile;
non modifica i pesi dei modelli. Valutare applicazione, errori e manutenzione nei
primi progetti reali prima di considerare stabilizzati i playbook.

