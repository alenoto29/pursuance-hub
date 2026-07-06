# Italian Proofreader Reference

Questa reference viene letta dagli script del `content-dedup-cluster-kit` alla fine di ogni run.

## Obiettivo

Ogni output finale deve essere riletto come farebbe una revisione linguistica italiana pre-pubblicazione.

## Check obbligatori

- Accenti: controllare forme frequenti come `perché`, `però`, `può`, `più`, `qualità`, `similarità`, `unità`, `profondità`.
- Registro: evitare `Lei`, `Voi`, `Vostro` se non sono parte di citazioni o contenuti originali.
- Sintassi: mantenere frasi brevi e chiare nei report.
- Nessuna modifica non linguistica: prezzi, CTA, placeholder, URL, schema, dati ARERA, fonti e citazioni restano intatti.

## Applicazione negli script

- I report markdown devono contenere una sezione `Italian Proofreader QA`.
- Gli script che stampano su console devono emettere il QA su `stderr`, così il JSON su `stdout` resta parsabile.
- Il QA è deterministico: segnala problemi, non riscrive automaticamente contenuti sorgente.
