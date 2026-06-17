# Input validation - Estra v1

## Input

- File: `data/raw/commenti social fornitori - ESTRA.csv`
- Righe dati lette: 25
- Commenti inclusi nel clustering: 24
- Commenti esclusi: 1

## Esclusioni

- `estra-002`: commento non attribuibile a Estra; parla di Enel/Engie e di mercato in generale, senza esperienza o offerta Estra.

## Assunzioni

- La colonna `TEXT` è stata usata come testo esatto del commento; non sono state normalizzate grammatica, punteggiatura o maiuscole.
- La colonna `data` contiene date relative quando disponibili; in questa fase non sono state usate per calcolo di recenza o punteggio.
- I cluster secondari sono usati per audit/editoriale e non sostituiscono il cluster primario.
- I commenti multi-tema con confidenza media sono marcati con `review_cluster = true` per facilitare una revisione editoriale prima di eventuale pagina HTML.
