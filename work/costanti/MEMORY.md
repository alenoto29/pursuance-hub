# MEMORY — costanti-updater

Context cross-sessione curato. Post-run agent **propone** entry, Alessandro approva/rifiuta inline.

Scope: gotcha pending non ancora risolti in codice, pattern fornitori problematici ricorrenti (≥2 snapshot), soglie override decise, anomalie sistemiche.

NON: cronologia operativa (→ `RUNLOG.md`), regole stabili (→ `CLAUDE.md`), decisioni hard-to-reverse (→ `vault/decisions/`).

---

## Gotcha pending

<!-- gotcha emersi mid-run non ancora codificati in CLAUDE.md / lib/. Esempio:
- 2026-05-19: rebrand_map.yaml proposto ma non ancora committato (zero entry). Da popolare al primo rebrand reale rilevato.
-->

- (nessuno aperto) — pre-flight 2026-05-20 ha confermato obsolete le 2 entry storiche: `rebrand_map.yaml` esiste (`lib/rebrand_map.yaml`, `aliases: {}`); `config.yaml` contiene già `skip_rules` + `canary_suppliers` + `max_row_count_delta_pct`.

## Pattern fornitori problematici

<!-- Fornitori che richiedono trattamento speciale o causano anomalie ricorrenti. Esempio:
- ENERGIA PULITA / ENERGIA VERDE ITALIA: simplified collide su "energia" (Gotcha #3). Sempre rigenerare via simplify_supplier(), mai usare inherited.
-->

- 2026-05-20: ~26 fornitori R1(CCV<10€)/R2(fascia≈0) ricorrono identici in 2026-05-04 e 2026-05-18 (Enel, Eni Plenitude, Fastweb, Illumia, Alperia, Audax, Sorgente, Tea, Ora, Asm...). Skip strutturale atteso, NON anomalia — non investigare singolarmente.
- 2026-05-20: civetta PLACET prezzo gonfiato (R3) sistemica e distribuita: 191 offerte / 65 fornitori, nessun dominante (max 5/forn). Reali al sorgente fino a 5.0 €/kWh (GREENIUS) e 4.0 €/Smc (Metamer, Metano Nord). Alcuni fornitori (Azienda E&G, Entraco, Fonte, Nova, Sprint, e3energy) hanno sia righe valide sia civetta.

## Soglie override decise

<!-- Snapshot in cui Alessandro ha lanciato --force o cambiato config.yaml. Esempio:
- 2026-05-04: --force applicato (max_changed_pct=63%) per snapshot post-rebrand Eni Plenitude.
-->

<!-- vuoto al baseline -->

## Anomalie sistemiche

<!-- Pattern che si ripetono 2+ snapshot senza fix codice. Esempio:
- Acea fasce Vol_/Alpha_ (Gotcha #5): regex TITLE_RE non match. ~20 righe escluse ogni snapshot. Da decidere se updateare regex o ignorare permanente.
-->

- 2026-05-19: file `PO_Offerte_D_MLIBERO_*.xml` Dual ignorato di proposito (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`). Monitor volume se >5% catalog → re-aprire.
- 2026-05-19: Gotcha #5 (fasce gas `Vol_`/`Alpha_` escluse) pre-esistente. Non ancora risolto.
- 2026-05-20: **recidiva Gotcha #1 via URL trailing-slash**. ARERA `URL_SITO_VENDITORE` spesso con slash finale (`www.e3energy.it/`) → `supplier_name_from_url` cadeva nel ramo leftover-dot e tornava `it`/"". Fix in `lib/arera_parsers` (split("/") early + leftover-dot da destra) + rimosso `or offer["piva"]` in `01_build_report.py`. Recuperati 6 fornitori (e3energy 163 righe, estiaenergie, snieenergy, argos, minervaenergia, energit). Title-PIVA full output = 0. Guardia numerica step 02 mantenuta come rete finale. Monitorare prossimo snapshot per non-regressione.
- 2026-05-20: **R3 (price ceiling)** introdotta — soglie `config.yaml` gas 2.0 €/Smc / luce 0.7 €/kWh, solo tipo fissa. Impatto primo run: 191 skip (skip-rate 1.2%→3.7%). Ricalibrare soglie se snapshot futuri sforano per offerte legittime (es. business alto-consumo).
