# Input validation - Pulsee v1

## Input

- File: `data/raw/commenti social fornitori - Pulsee.csv`
- Righe dati lette: 28
- Commenti inclusi nel calcolo: 27
- Commenti esclusi: 1

## Esclusioni

- `pulsee-001`: duplicato esatto di `pulsee-028`; mantenuta la riga con data assoluta `2026-03-05`.

## Assunzioni

- La colonna `N.` contiene la data o una data relativa; per `3 mesi fa` sarebbe stato usato `r_i = 1.00`, ma la riga e' esclusa come duplicato.
- Le righe domanda non off-topic sono incluse con sentiment neutro o quasi neutro e qualita' ridotta, perche' parlano di offerta, cambio tariffa, pagamento o switch Pulsee.
- I cluster secondari sono usati per audit/editoriale e non entrano nel calcolo dello score.
- La posizione e' ipotetica: Pulsee e' stata inserita nel confronto locale piu' recente senza aggiornare i file combinati globali.
