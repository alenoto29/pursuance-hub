# Input validation Octopus Energy v2 raw

- Fonte raw: `data/raw/commenti social fornitori - OCTOPUS.csv`
- Righe grezze lette: `45`
- Commenti non vuoti inclusi: `44`
- Riga vuota finale ignorata.
- Il CSV non contiene `data_commento`: per la recenza è stato applicato `r_i = 0.80` a tutti i commenti inclusi.
- Il CSV contiene una sola piattaforma utile, Reddit; il campo `SOURCE_URL` è conservato per audit e card editoriali.
- Clustering e sentiment sono stati mappati dagli audit Octopus già presenti perché i testi coincidono con il raw indicato.
- Nessun commento del raw indicato contiene il caso escluso storico `Wattene.it`; quindi non ci sono esclusioni obbligatorie oltre alla riga vuota.

Overall calcolato: `8.19/10`.
