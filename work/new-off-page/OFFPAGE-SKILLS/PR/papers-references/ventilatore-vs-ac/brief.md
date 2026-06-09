# Consultant brief — ventilatore-vs-ac
date: 2026-06-09   |   papers harvested: 60   |   data: papers digest at `ventilatore-vs-ac/.tmp/papers.md`

## Topic framing
Estate 2026, prima ondata di caldo: picco di ricerche "come stare freschi spendendo poco". Il senso comune dice "ventilatore = poco, AC = tanto", ma nessuno ha mai messo il numero esatto in €/ora a prezzo PUN reale, né la soglia oltre cui l'AC inverter smette di essere il cattivo della bolletta. Hook: wallet familiare puro, finestra outreach giugno–fine agosto. Il twist che fa autorità = legare tutto al PUN reale di giugno 2026 + differenziare per fascia oraria e profilo d'uso, più il punto di onestà che quasi nessuno scrive: **il ventilatore non abbassa la temperatura reale, abbassa solo quella percepita.**

## Angle A — "La soglia nascosta" (quando il ventilatore smette di convenire)
- **Thesis:** Il ventilatore costa una frazione dell'AC all'ora, ma esiste una soglia precisa di ore/giorno e di temperatura oltre la quale l'AC inverter diventa competitivo per euro-di-comfort — e la maggior parte degli italiani la supera senza saperlo.
- **Headline number (target):** "Il ventilatore costa ~[Nx] meno dell'AC all'ora; ma oltre [N] ore al giorno sopra [X]°C il vantaggio si assottiglia a €[Y]/giorno." (target da calcolare, non asserito)
- **Paper basis:** Malik et al. 2022, *Lancet Planetary Health* (#15, fan-first threshold model: il ventilatore alza la soglia di temperatura a cui serve accendere l'AC); Miller et al. 2021, *Energy and Buildings* (#37, ceiling fan = 2–4 °C di effetto a 2–30 W, misurato; staging fan+AC = 36% risparmio cooling); Colelli et al. 2023, *Scientific Reports* (#6, kWh per degree-day Europa).
- **Journalist hook:** Numero secco e ribaltabile in titolo ("Ventilatore o condizionatore? Ecco la soglia oltre cui cambia il conto"). Wallet + stagionale.
- **Why authority:** Soglia calcolata con metodo validato (fan-first threshold) su PUN reale IT, non opinione. Nessuno la pubblica in €.

## Angle B — "Il confronto truccato" (non fanno la stessa cosa)
- **Thesis:** Mettere ventilatore e AC sulla stessa bilancia è scorretto: il ventilatore non raffredda l'aria (0 °C reali, solo ~-3/-4 °C percepiti da wind-chill), l'AC abbassa i gradi veri. Per chi deve davvero abbassare la temperatura il vero conto non è il €/ora ma il **payback dell'acquisto** dell'AC.
- **Headline number (target):** "Il ventilatore raffredda 0 °C reali: taglia solo ~[3-4] °C di percezione. Chi compra un AC inverter lo ripaga in ~[Z] estati di uso medio." (target da calcolare)
- **Paper basis:** Morris et al. 2021, *Lancet Planetary Health* (#25, biophysical model: sopra ~35 °C + umidità il ventilatore diventa inefficace o dannoso); Miller et al. 2021 (#37, effetto °C misurato del ventilatore); Pavanello et al. 2021, *Nature Comms* (#1, cooling deficit / adozione AC).
- **Journalist hook:** Sfata un mito da bar ("il ventilatore basta") con dato fisico + soglia di pericolo caldo → angolo salute-wallet senza claim medici forti.
- **Why authority:** Distingue percepito vs reale con modello biofisico citato; raro nei pezzi generalisti che confondono i due.

## 10 unique analyses
Each = open data feed x paper-grade method = a number nobody else has.

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Costo €/ora reale per apparecchio (ventilatore tavolo/piantana/soffitto · AC inverter · AC on/off vecchio) a PUN giugno 2026 | Cost model unit-cost (potenza×prezzo), §6 machinery | Schede tecniche W apparecchi + GME PUN giu-2026 + ARERA €/kWh retail | €/ora per ciascun apparecchio | E | H | yes |
| 2 | Costo a stagione (giu–ago) per profilo d'uso (4h vs 8h, giorno vs notte) | Degree-day normalization (CDD) §8 → ore-cooling × costo orario | Eurostat CDD `nrg_chdd` IT + ARERA + W specs | €/stagione per profilo | E | H | yes |
| 3 | Break-even ore/giorno: oltre quante ore (e sopra che °C) l'AC inverter pareggia il ventilatore su comfort-euro | Fan-first thermal-comfort threshold (#15/#37) + cost model | W specs + effetto °C ventilatore (#37) + ARERA + soglia temp (#15) | soglia ore/giorno + °C | M | H | yes |
| 4 | Payback acquisto AC: costo apparecchio+installazione vs uso solo-ventilatore | Techno-economic payback (cost model §6) | Prezzo retail AC medio (range pubblico) + ARERA + profilo uso | anni di rientro | M | H | yes |
| 5 | "Indice papernest del costo-freschezza": €/°C effettivamente abbattuto per apparecchio | Own composite index §6 (signature) | €/ora (an.1) + effetto °C reale/percepito (#37) | €/°C (percepito vs reale) | M | H | yes |
| 6 | Efficacia/spazio: m² coperti + tempo per rinfrescare una stanza tipo | Cost-per-m² model + biophysical (#25) | Potenza/BTU apparecchi + modello stanza standard | €/m² + minuti | M | M | yes |
| 7 | Soglia di pericolo ventilatore: % giorni estate IT in cui sopra ~35 °C+umidità il ventilatore è inefficace | Biophysical threshold model (#25 Lancet) | Serie temp Copernicus/ARPA IT + soglie #25 | % giorni "ventilatore inutile" | M | M | yes |
| 8 | Cross-country: costo orario AC Italia vs ES/FR/DE a parità di kWh | Cross-country normalization §10 | Eurostat `nrg_pc_204` (prezzi famiglie) | % differenza IT vs altri | E | M | yes |
| 9 | Impatto nazionale: extra-consumo/spesa se +X% famiglie passa a AC in ondata di caldo | Degree-day + demand (§8, cfr #18 Germania) | ISTAT famiglie + CDD + Terna domanda | GWh + €/anno nazionale | H | M | yes |
| 10 | Indice ricorrente estate 2026 (combina €/ora + efficacia °C + break-even per profilo) → metrica branded citabile | Own composite index §6 | Output an.1–5 aggregati | indice 0–100 / €-famiglia | M | H | yes |

Legend: Diff = Easy/Med/Hard · Pickup = High/Med/Low · Feasible = feed reale presente in `energy_data_sources.md` (sezione cooling: CDD + ISTAT + appliance specs).

## Recommended combo
- **Angle: A** + analisi **1, 2, 3, 4** (core wallet) + **6** (efficacia/m², richiesto esplicito) + **5** come signature.
  Perché: copre i 4 numeri esclusivi confermati nell'intent (€/ora, break-even, payback, efficacia) con effort medio, ogni numero è wallet e legato al PUN reale. L'indice §5/§6 dà la firma branda-citabile. Angle B (onestà percepito-vs-reale) entra come **sezione "Perché"** dentro il report A — non serve un secondo report.
- Side analysis payback (an.4) = quella aggiunta da Alessandro su acquisto AC normale.

## Papers harvested (top on-topic, curati per rilevanza)
| # | Title | Year | Venue | Ruolo |
|---|-------|------|-------|-------|
| 15 | The potential for indoor fans to change air conditioning use… | 2022 | Lancet Planetary Health | fan-first threshold (Angle A) |
| 37 | Cooling energy savings… 99 automated ceiling fans staged with AC | 2021 | Energy and Buildings | effetto °C misurato + 36% saving |
| 25 | Electric fan use for cooling during hot weather: biophysical modelling | 2021 | Lancet Planetary Health | soglia pericolo >35°C (Angle B) |
| 6 | Air-conditioning adoption and electricity demand… tradeoffs | 2023 | Scientific Reports | kWh/degree-day Europa |
| 1 | Air-conditioning and the adaptation cooling deficit… | 2021 | Nature Communications | adozione AC / cooling deficit |
| 18 | Heatwave-driven AC adoption on electricity demand (Germany) | 2025 | arXiv | metodo impatto nazionale (an.9) |
| 14 | Temperature Sensitivity of Residential Energy Demand (global) | 2025 | arXiv | non-linearità sopra 23.5/30°C |
| 17 | Nonlinear Temperature Sensitivity of Residential Electricity Demand | 2025 | arXiv | risposta non-lineare heat-wave |

---
**Nota corpus:** backbone OpenAlex+arXiv solido sul tema (S2 rate-limited 429 in harvest, non bloccante). Paper fan-vs-AC core (#15, #25, #37) danno il METODO; i numeri restano target da calcolare con feed open + PUN reale. Mai asseriti qui.
