# Input validation Edison v1

- File input: `data/raw/commenti social fornitori - EDISON.csv`
- Righe commento parse: 30
- Commenti inclusi nello scoring: 30
- Commenti esclusi: 0
- URL mancanti: 2 (`edison-004, edison-005`)
- Date mancanti: 10 commenti; usato `r_i = 0.80` salvo override motivato.
- Colonne senza intestazione nel CSV raw: conservate in export come metadati grezzi quando presenti.
- Nessun riferimento a `wattene.it` rilevato nel dataset Edison.

## Distribuzione cluster
- Tariffe e risparmio: 20
- Assistenza e cambio tariffa: 2
- App, bolletta e digitale: 2
- Attivazione e cambio fornitore: 3
- Reputazione e trasparenza: 3

## Limiti operativi
- La categoria `App, bolletta e digitale` ha solo 2 commenti primari: per una futura pagina HTML andra' integrata con commenti secondari coerenti, senza duplicazioni.
- La categoria `Assistenza e cambio tariffa` ha 2 commenti primari: per una futura pagina HTML servira' fallback editoriale da cluster secondari o integrazione dati.
- Alcuni commenti sono confronti indiretti con altri fornitori; sono stati inclusi solo quando il giudizio su Edison resta interpretabile.
