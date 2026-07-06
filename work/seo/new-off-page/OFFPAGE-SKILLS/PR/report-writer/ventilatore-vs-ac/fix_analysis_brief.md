## Iterazione: 1/3

## Verdetto rifiuto (gate 1, verbatim)
"intanto prezzo luce metti 0,15 - poi a livello di profondita dell'analisi deve avere la
stessa quantita di scenari di condizionatori-spagna FoglioDeCalculo e anche graficamente,
inserisci due grafici, colora, rendi piu intuibile. anche con i gradi, sistema e dimmi poi
gli insight che ne derivano"

## Delta patch per analyzer
- **Parametri da cambiare**: `p_el_eur_kwh` 0,32 → **0,15** €/kWh.
- **Analisi da aggiungere** (profondità = benchmark condizionatori-spagna):
  - Sweep ore/giorno [2,4,6,8,10,12] × 5 apparecchi → curva costo (foglio "3 Sweep ore").
  - 4 scenari prezzo [0,10 / 0,15 / 0,25 / 0,40] × 5 apparecchi → sensitivity (foglio "Scenari prezzo").
  - Ranking €/stagione + €/m² (foglio "Ranking") con data-bar.
- **Gradi (sistema)**: aggiunto comfort-equivalente — €/h di AC per -3 °C reali (= effetto
  percepito ventilatore) + rapporto a pari effetto percepito; esplicitato che il costo per
  grado REALE del ventilatore è ∞ (non abbatte l'aria), non un numero finto.
- **Grafici**: 2 chart nativi colorati (foglio "Grafici") — barre €/stagione per apparecchio
  (vary-colors) + linee €/stagione vs ore/giorno (piantana verde, AC inverter rosso, AC on/off arancio).
- **Scope**: invariato (Angle A, analisi 1-6). Verify exit 0 su 32 chiavi.

## Esito
- 11 fogli (era 7). `build_xlsx_verify.py` exit 0 · 32 controlli · 0 fallimenti.
- report_keys: 46 chiavi · dashboard_order: 32.
