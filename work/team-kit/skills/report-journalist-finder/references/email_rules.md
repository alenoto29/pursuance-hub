# email_rules — solo email 100% reali

Questa skill scrive in CSV SOLO email realmente presenti nel DOM di una pagina
(author page o pagina contatti). Mai email dedotte da pattern. ADR:
`vault/decisions/2026-06-08_report-journalist-finder-real-emails-only.md`.

## Regole ferree

1. **Mai inventare / mai pattern**: niente `nome.cognome@dominio` dedotto. Se l'email
   non è scraped dal DOM → `email = "not_found"`.
2. **email_source_url obbligatorio**: ogni email reale ha l'URL da cui è stata estratta
   (la prova). Il QA gate (`02_write_csv.py`) blocca email senza source_url.
3. **Personale > generica**: se la pagina ha sia `m.rossi@rcs.it` che `redazione@corriere.it`,
   si scrive la personale. La generica (redazione/info/contatti) è fallback.
4. **not_found resta nel CSV**: una riga senza email è un target valido — il team cerca
   l'email a mano (LinkedIn). Non si scarta.

## Yield atteso

Basso. Le testate big (corriere, lemonde, elpais) raramente pubblicano l'email autore.
Il valore è la lista curata in-target + le poche email reali. Normale avere molti `not_found`.
