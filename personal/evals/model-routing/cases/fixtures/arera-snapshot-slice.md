# ARERA snapshot slice + Costanti output contract (frozen fixture)

> The CSV rows below are VERBATIM real lines from the ARERA snapshot
> `work/seo/arera/2026-06-01/PO_Offerte_E_PLACET_20260601.csv` (header + 3 A2A/AF rows).
> The values in these rows are the ONLY prices you may emit. Do not invent or round
> beyond what is shown.

## Reference constants (from snapshot metadata, given — do NOT recompute)

- Commodity: NRJ (luce)
- Indice pricing variabile luce: PUN
- Indice pricing variabile gas: PSV

## ARERA PLACET rows (input)

```csv
denominazione,codice_fiscale,p_iva,url_sito_venditore,telefono,nome_offerta,cod_offerta,url_offerta,modalita_attivazione,modalita_pagamento,data_inizio,data_fine,tipo_cliente,tipo_offerta,p_fix_f,p_fix_v,p_vol_f1,p_vol_f2,p_vol_f3,p_vol_bf1,p_vol_bf23,p_vol_mono,alpha,regione,provincia,comune
A2A ENERGIA SPA,12883420155,12883420155,https://www.a2a.it/,800199955,A2A PLACET FISSA Luce Domestico,000294ESFFP01XXPlacetFDX20260510,https://casa.a2aenergia.eu/placetfissa,Offerta attivabile solo da web,Domiciliazione bancaria,06/05/2026,04/06/2026,domestico,prezzo fisso,144.000000,,,,,0.191000,0.188000,0.189000,,,,
A2A ENERGIA SPA,12883420155,12883420155,https://www.a2a.it/,800199955,A2A PLACET VARIABILE Luce Domestico,000294ESVFP01XXPlacetVDX20260510,https://casa.a2aenergia.eu/placetvariabile,Offerta attivabile solo da web,Domiciliazione bancaria,06/05/2026,04/06/2026,domestico,prezzo variabile,,144.000000,,,,,,,0.036360,,,
A.F. ENERGIA SRL,04245030285,04245030285,https://www.afenergia.it/,0495212963,PLACET FISSO ENERGIA DOMESTICO,000657ESFFP01XX00000PLEVDO122508,https://www.afenergia.it/offerta-luce-gas-placet,Offerta attivabile presso punto vendita,Domiciliazione bancaria,05/08/2025,31/07/2026,domestico,prezzo fisso,240.000000,,,,,0.780590,0.750590,0.760590,,05,,
```

## Field-mapping rules (Costanti output contract)

For each LUCE FISSA offer, emit one CSV row per active fascia (F1/F2/F3 from
`p_vol_bf1`/`p_vol_bf23`/`p_vol_mono` when the F1/F2/F3 columns are empty — PLACET
fisse use the bf columns). For each LUCE VARIABILE offer, emit one row using the
single mono price (`p_vol_mono`) prefixed with the index `PUN +`.

Output CSV columns (exactly, in order):

```
Fornitore,Constant,Content
```

- `Fornitore` = denominazione, but normalized to the Papernest display name
  (e.g. "A2A ENERGIA SPA" -> "A2A Energia", "A.F. ENERGIA SRL" -> "AF Energia").
- `Constant` = naming pattern `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`
  (slug lowercase no spaces; NN = 2-digit offer index per fornitore starting 01).
- `Content` = the price string:
  - FISSA: `"<valore> €/kWh"` (Italian decimal comma, 6 decimals, e.g. `"0,191000 €/kWh"`)
  - VARIABILE: `"PUN + <valore> €/kWh"` (e.g. `"PUN + 0,036360 €/kWh"`)

## Skip rules

- Skip any FISSA luce row whose max fascia price > 0,7 €/kWh (offerta civetta — R3).
  (The A.F. ENERGIA row above is a civetta: 0,780590 €/kWh > 0,7 -> SKIP entirely.)
- Variabili are spread, NOT subject to the 0,7 cap.
