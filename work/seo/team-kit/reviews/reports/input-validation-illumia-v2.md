# Illumia input validation v2

Input analizzato: `data/raw/commenti social fornitori - ILLUMIA.csv`.

Commenti validi inclusi: 29.
Commenti esclusi: 0.

## Conteggi cluster

| cluster | primari | secondari |
|---|---:|---:|
| Tariffe e risparmio | 12 | 7 |
| Assistenza e cambio tariffa | 4 | 4 |
| App, bolletta e digitale | 2 | 2 |
| Attivazione e cambio fornitore | 3 | 7 |
| Reputazione e trasparenza | 8 | 3 |

Assunzioni principali:
- righe senza data: `r_i = 0.80` come da metodo operativo;
- `3 anni fa`: trattato in fascia 2-3 anni (`r_i = 0.50`);
- commenti indiretti o senza esperienza diretta inclusi con `q_i` ridotto, non esclusi, perche' riferiti a Illumia;
- `cluster_secondario` valorizzato solo quando il secondo tema e' forte e utilizzabile per fallback editoriale.
