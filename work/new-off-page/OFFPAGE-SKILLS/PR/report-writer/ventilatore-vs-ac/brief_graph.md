## Verdetto gate 1
"ok ma nel report dobbiamo anche citare il fatto che il tipo di raffreddamento è diverso e cerca di unificare un po' i rapporti e soffermare piu sulle percentuali quindi per gradi, m quadri raffrescati, quanti gradi si abbassano nell'effettivo etc"

---

## Chart spec

- **Chart 1 (signature) — "La soglia nascosta"**: line chart.
  - Asse x: ore di utilizzo al giorno (2 → 12).
  - Asse y: costo a stagione in € ({fan_stand_heavy_season_eur}, {ac_inv_heavy_season_eur} come riferimenti del punto 8h; estremi 12h = {fan_stand_season_12h_eur} e {ac_inv_season_12h_eur}).
  - 3 serie: ventilatore a piantana, AC inverter, AC vecchio on/off.
  - Messaggio titolo: "Più ore accendi, più la forbice si apre" — la linea del ventilatore resta quasi piatta in basso, quelle dell'AC salgono ripide.
  - Annotazione: segnare la soglia {breakeven_acinv_100eur_hours} ore/giorno (AC inverter ≈ 100 € a stagione).

- **Chart 2 (secondario) — "Quanto costa a stagione"**: bar chart.
  - Barre = costo a stagione (uso intenso 8h) per i 5 apparecchi: ventilatore tavolo, piantana ({fan_stand_heavy_season_eur} €), soffitto, AC inverter ({ac_inv_heavy_season_eur} €), AC vecchio on/off ({ac_onoff_heavy_season_eur} €).
  - Messaggio: il confronto di costo diretto; le tre barre-ventilatore quasi invisibili accanto alle due dell'AC.

- **Note stile**:
  - Ventilatori in **verde** (economico/leggero), AC inverter in **rosso**, AC vecchio on/off in **arancio**.
  - Etichette in € sulle barre/punti chiave. Niente gergo negli assi.
  - Palette papernest (`references/brand.py`). Il signature deve leggersi in 5 secondi: ventilatore basso, AC che sale.
