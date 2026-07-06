# CLAUDE.md — arera

Data warehouse snapshot ARERA Portale Offerte. Dati ufficiali mercato energetico italiano (luce + gas).

## Struttura dati

12 file in 3 snapshot temporali (2026-03-23, 2026-03-31 e 2026-04-07):

| File | Formato | Contenuto | Size |
|---|---|---|---|
| `PO_Offerte_E_MLIBERO_*.xml` | XML | Luce mercato libero | ~20 MB |
| `PO_Offerte_E_PLACET_*.csv` | CSV | Luce mercato tutelato (PLACET) | ~325 KB |
| `PO_Offerte_G_MLIBERO_*.xml` | XML | Gas mercato libero | ~11 MB |
| `PO_Offerte_G_PLACET_*.csv` | CSV | Gas mercato tutelato (PLACET) | ~440 KB |

`report_arera.html` — dashboard comparativa tra i 2 snapshot.

## Formato

**XML (mercato libero)**: namespace `acquirenteunico.it`, nodi `<offerta>` con `IdentificativiOfferta`, `DettaglioOfferta`, `RiferimentiPrezzoEnergia`, `ValiditaOfferta`
**CSV (PLACET)**: 24 colonne — `denominazione`, `cod_offerta`, `tipo_offerta` (fisso/variabile), prezzi per fascia (`p_vol_f1`, `p_vol_f2`, `p_vol_f3`, `p_vol_mono`), `alpha` (gas markup), `regione`

## Skill comparatore

`work/seo/skills/arera-comparator/SKILL.md` + `scripts/arera_comparator.py` — confronta 2 snapshot → report con:
- Offerte aggiunte/rimosse/variate
- Top 20 ranking per categoria (fisse/variabili × luce/gas)

## Gotcha

- Offerte fisse a prezzo zero = placeholder, non offerte gratuite
- Delimiter CSV può variare (`;` vs `,`)
- Encoding: latin-1 o cp1252, non UTF-8
- Match offerte per `COD_OFFERTA`, fallback su `nome_offerta|fornitore`

## Workflow operativo

Oltre al confronto temporale tra snapshot, la pipeline identifica quali pagine papernest.it esistenti necessitano aggiornamenti (prezzi variati, offerte rimosse/aggiunte) e produce le nuove costanti WP da importare. Aggiornamento bisettimanale.

L'aggiornamento del CSV WP delle costanti vive in `work/seo/costanti/` (skill `costanti-updater`) e legge gli snapshot da qui.

## Chi usa questi dati

- `work/seo/costanti/` — pipeline aggiornamento CSV WP costanti (skill `costanti-updater`); legge `[date]/PO_Offerte_*.{csv,xml}` e produce 3 CSV in `work/seo/costanti/output/[date]/`
- `work/seo/scheda-offerta/tools/01_arera_extractor.py` — estrae prezzi offerta specifica
- `work/seo/audit/audit podi/html podi/` — dati ARERA per podio offerte
- `work/seo/skills/arera-comparator/` — confronto temporale
- `work/seo/arera/fornitori_changes.py` — report HTML per-fornitore con dropdown esplorativo
