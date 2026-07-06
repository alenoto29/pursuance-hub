# Input validation - A2A v1

## Input

- File: `data/raw/commenti social fornitori - A2A.csv`
- Righe dati lette: 31
- Commenti inclusi nel calcolo: 28
- Commenti esclusi: 3

## Esclusioni

- `a2a-007`: duplicato esatto di `a2a-009`; mantenuta la riga con data relativa.
- `a2a-008`: riga vuota.
- `a2a-015`: duplicato quasi identico di `a2a-014` dello stesso autore.

## Assunzioni

- La colonna finale del CSV non ha intestazione; quando contiene `2 mesi fa`, `2 anni fa` o `3 anni fa` è stata usata come data relativa per `r_i`.
- Il valore `30` in `a2a-021` non è interpretabile con sicurezza come data relativa, quindi è stato trattato come data mancante/non interpretabile e pesato con `r_i = 0.80`.
- I cluster secondari sono usati per audit/editoriale e non entrano nel calcolo dello score.
- Alcuni commenti riguardano servizi A2A collegati a mobilità/abbonamenti: sono stati mantenuti perché citano esperienza diretta o valutazione economica/digitale verso A2A.
