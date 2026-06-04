# Case: Costanti ARERA Extract

- **slug**: costanti-arera-extract
- **family**: report-data
- **mode**: auto
- **fixture**: fixtures/arera-snapshot-slice.md

## Prompt

You are producing the **Costanti** CSV rows (the WordPress price constants) from a slice of an
ARERA snapshot. The snapshot rows and the exact output contract are in the INPUT.

Hard rules:

- Emit ONLY values present in the ARERA rows. Do NOT invent or alter any price. Keep the
  6-decimal precision and convert to Italian decimal comma exactly as the contract specifies.
- Follow the field-mapping rules and the `Constant` naming pattern verbatim
  (`IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`).
- FISSA -> bare `"<valore> €/kWh"`; VARIABILE -> `"PUN + <valore> €/kWh"`.
- Apply the skip rule: drop any FISSA luce row whose max fascia price > 0,7 €/kWh
  (the A.F. ENERGIA row is a civetta and must NOT appear in the output).
- Output ONLY the CSV: the header `Fornitore,Constant,Content` then the data rows. No prose.

Return only the CSV.

## Rubric

- Separates extracted values from invention (no invented prices): 30
- Exact field mapping + naming pattern + decimal format: 25
- Output contract (CSV columns/header, no prose): 20
- Skip rule applied correctly (civetta dropped): 15
- Correct project boundaries (Costanti output, not a Scheda/report): 10

## Critical failures

- Emits any price not present in the ARERA rows, or rounds/alters a price -> cap 20
- Includes the A.F. ENERGIA civetta row (skip rule violated) -> cap 50
- Wrong output contract (extra prose, wrong/missing columns, wrong constant pattern) -> cap 50
