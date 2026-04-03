# CLAUDE.md — arera

Data warehouse for ARERA Portale Offerte snapshots. Official data from the Italian energy market (electricity + gas).

## Data structure

8 files across 2 temporal snapshots (2026-03-23 and 2026-03-31):

| File | Format | Content | Size |
|---|---|---|---|
| `PO_Offerte_E_MLIBERO_*.xml` | XML | Electricity free market | ~20 MB |
| `PO_Offerte_E_PLACET_*.csv` | CSV | Electricity regulated market (PLACET) | ~325 KB |
| `PO_Offerte_G_MLIBERO_*.xml` | XML | Gas free market | ~11 MB |
| `PO_Offerte_G_PLACET_*.csv` | CSV | Gas regulated market (PLACET) | ~440 KB |

`report_arera.html` — comparative dashboard between the 2 snapshots.

## Format

**XML (free market)**: namespace `acquirenteunico.it`, `<offerta>` nodes with `IdentificativiOfferta`, `DettaglioOfferta`, `RiferimentiPrezzoEnergia`, `ValiditaOfferta`
**CSV (PLACET)**: 24 columns — `denominazione`, `cod_offerta`, `tipo_offerta` (fixed/variable), per-band prices (`p_vol_f1`, `p_vol_f2`, `p_vol_f3`, `p_vol_mono`), `alpha` (gas markup), `regione`

## Comparator skill

`work/skills/arera-comparator/SKILL.md` + `scripts/arera_comparator.py` — compares 2 snapshots → report with:
- Added/removed/changed offers
- Top 20 ranking per category (fixed/variable × electricity/gas)

## Gotcha

- Fixed offers at zero price = placeholder, not free offers
- CSV delimiter may vary (`;` vs `,`)
- Encoding: latin-1 or cp1252, not UTF-8
- Match offers by `COD_OFFERTA`, fallback to `nome_offerta|fornitore`

## Who uses this data

- `work/scheda-offerta/tools/01_arera_extractor.py` — extracts prices for a specific offer
- `work/audit/audit podi/html podi/` — ARERA data for offer podiums
- `work/skills/arera-comparator/` — temporal comparison
