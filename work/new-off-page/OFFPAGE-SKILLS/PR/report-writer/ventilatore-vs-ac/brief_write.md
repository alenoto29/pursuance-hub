## Verdetto gate 1
"ok ma nel report dobbiamo anche citare il fatto che il tipo di raffreddamento è diverso e cerca di unificare un po' i rapporti e soffermare piu sulle percentuali quindi per gradi, m quadri raffrescati, quanti gradi si abbassano nell'effettivo etc"

---

## Struttura testo report

**H1:** Ventilatore o aria condizionata? Il ventilatore fa risparmiare **{headline_number} €** a estate — ma non raffredda allo stesso modo

**Standfirst:** A parità d'uso il ventilatore costa il **{fan_vs_acinv_hour_cheaper_pct}%** in meno dell'aria condizionata. Il punto è che non fanno la stessa cosa: il ventilatore abbassa lo **{fan_real_dc_pct_of_ac}%** dei gradi reali — cioè zero sul termometro.

**Lede:** stile B (claim diretto)
La prima ondata di caldo riaccende la domanda di ogni estate: meglio il ventilatore o l'aria condizionata? Sul costo non c'è partita — il ventilatore vince di larga misura. Ma il confronto "a parità" è scorretto, perché un ventilatore non raffredda l'aria: la muove. Ecco i numeri, e la soglia oltre cui l'aria condizionata smette di essere solo un lusso.

---

**H2[1] "I dati chiave da sapere"** — bullets da report_keys:
- Il ventilatore costa il **{fan_vs_acinv_hour_cheaper_pct}%** in meno dell'AC inverter, ora per ora e a stagione
- A stagione con uso intenso: ventilatore a piantana **{fan_stand_heavy_season_eur} €** contro **{ac_inv_heavy_season_eur} €** dell'AC inverter → **{headline_number} €** risparmiati
- Non raffreddano allo stesso modo: il ventilatore abbassa lo **{fan_real_dc_pct_of_ac}%** dei gradi reali dell'AC ({fan_real_cooling_dc} °C sul termometro), dà una sensazione pari al **{fan_perceived_pct_of_ac_real}%** dell'abbattimento reale dell'AC ({ac_real_cooling_dc} °C)
- Superficie davvero raffrescata: il ventilatore copre il **{fan_coverage_pct_of_ac}%** dell'area servita da un AC ({fan_coverage_m2} m² di zona-persona contro {ac_coverage_m2} m²)
- A pari effetto percepito (-{fan_perceived_cooling_dc} °C), il ventilatore costa comunque il **{fan_vs_acequiv_cheaper_pct}%** in meno
- La soglia nascosta: bastano **{breakeven_acinv_100eur_hours} ore al giorno** di AC inverter per spendere circa 100 € a stagione
- Comprare un AC non si ripaga rispetto al ventilatore: costa **{ac_allin_vs_fan_ratio}×** tutto compreso ({ac_allin_season_eur} € a estate, acquisto + esercizio)

---

**H2[2] "Quanto costa davvero stare freschi"**
Narrativa attorno a costo orario e stagionale. Ventilatore a piantana {fan_stand_eur_h} €/ora contro {ac_inv_eur_h} €/ora dell'AC inverter; il ventilatore a soffitto scende a {fan_ceil_eur_h} €/ora. A stagione (uso intenso): ventilatore {fan_stand_heavy_season_eur} €, AC inverter {ac_inv_heavy_season_eur} €, AC vecchio on/off {ac_onoff_heavy_season_eur} €. Il risparmio del ventilatore vale il **{savings_fan_vs_acinv_heavy_pct}%**. Tradurre in linguaggio bolletta: a {p_el_eur_kwh} €/kWh, tenere il ventilatore tutta l'estate costa meno di una cena fuori.

**H2[3] "Non è lo stesso raffreddamento"** (richiesta gate 1)
Sezione di onestà fisica, tutta in percentuali. Il ventilatore non abbassa la temperatura dell'aria: abbatte lo **{fan_real_dc_pct_of_ac}%** dei gradi reali (zero), crea solo una sensazione di frescura per effetto vento, pari al **{fan_perceived_pct_of_ac_real}%** dell'abbattimento reale dell'AC. In più copre solo il **{fan_coverage_pct_of_ac}%** dello spazio: una zona-persona ({fan_coverage_m2} m²), non la stanza. L'AC porta {ac_real_cooling_dc} °C reali in meno su {ac_coverage_m2} m² in circa {ac_time_to_cool_min} minuti; il ventilatore non porta mai la stanza a una temperatura target ({fan_time_to_cool_min} minuti, perché non succede). Conclusione: confrontarli "a parità" è sbagliato — servono a due cose diverse.

**H2[4] "La soglia nascosta"**
Narrativa sul break-even. Ora per ora l'AC inverter costa **{acinv_vs_fanstand_hour_ratio}×** il ventilatore, ma bastano {breakeven_acinv_100eur_hours} ore/giorno per superare i 100 € stagionali. Con uso estremo (12 ore al giorno) l'AC inverter arriva a {ac_inv_season_12h_eur} € contro {fan_stand_season_12h_eur} € del ventilatore. La forbice si apre con le ore: sotto poche ore al giorno il ventilatore domina; oltre, e soprattutto quando serve abbassare i gradi reali, l'AC diventa l'unica scelta sensata.

**H2[5] "Conviene comprare un condizionatore?"**
Narrativa sul payback. Sostituire un vecchio AC on/off con un inverter rende {acinv_vs_onoff_annual_saving_eur} € a stagione, ma il rientro dell'acquisto arriva solo dopo **{payback_inverter_vs_onoff_years} anni** di solo uso estivo: con l'energia a {p_el_eur_kwh} €/kWh il premio inverter si ripaga lentamente. Rispetto al solo ventilatore, invece, un AC non si ripaga mai in denaro: tutto compreso costa {ac_allin_season_eur} € a estate, **{ac_allin_vs_fan_ratio}×** il ventilatore. Si compra comfort reale, non risparmio.

**H2[6] "Quando l'energia rincara"**
Narrativa sulla sensibilità al prezzo. Chi usa l'AC è esposto alla volatilità: in uno scenario di crisi prezzi, l'AC inverter passa da {ac_inv_heavy_season_eur} € a {ac_inv_season_pcrisis_eur} € a stagione (**+{acinv_crisis_vs_now_extra_eur} €**), mentre il ventilatore resta a {fan_stand_season_pcrisis_eur} €. Più l'energia costa, più il ventilatore conviene in valore assoluto.

**H2[7] "Perché"**
Sintesi del pattern, non il metodo. Il ventilatore vince sempre sul costo (il **{savings_fan_vs_acinv_heavy_pct}%** in meno) ma perde sul raffreddamento reale (lo {fan_real_dc_pct_of_ac}% dei gradi). L'AC fa l'opposto. Scegliere non è "quale spende meno", ma "cosa mi serve": una sensazione di frescura a costo quasi nullo, o gradi reali in meno pagati a caro prezzo. La soglia tra i due è personale — e quasi nessuno la calcola.

**Chiusura:**
- Blocco fisso Teresa Monaco + licenza riuso
- Box "Chi è Papernest"
- Link download PDF
