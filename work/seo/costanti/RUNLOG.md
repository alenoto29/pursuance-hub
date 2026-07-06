# RUNLOG — costanti-updater

Cronologia append-only delle run della skill. Post-run agent appende un entry. Non riscrivere righe storiche.

Format entry:

```
## YYYY-MM-DD HH:MM — snapshot <YYYY-MM-DD>

- Severity: PASS | WARN | BLOCK
- Counters: updates=<N> | added=<N> | removed=<N> | skipped=<N> (R1=<N>, R2=<N>, FLAT=<N>)
- Re-issue rate: <N>%
- Rebrand candidates: <N> (in map=<N>, new proposed=<N>)
- Anomalie gate: <N> entry in anomalie_decisions.json
- Output: output/<YYYY-MM-DD>/{report.json, report.md, qa_report.md, updates_only.csv, added_only.csv, costanti_full_updated.csv, skipped.json}
- Note: <decisioni manuali, override --force, fix gotcha, ecc.>
```

---

<!-- Le run andranno qui. Più recente in fondo (append-only). -->

## 2026-05-20 14:20 — snapshot 2026-05-18

- Severity: WARN (gate umano risolto)
- Counters: updates=1846 offerte (2811 fasce applicate) | added=5371 offerte (8793 righe, 167 skip in step 02) | removed=2091 | unchanged=1000 | anomalie=100
- Skip step 01: 287 (skip rate 3.7%) — R1 ccv_below_threshold=74, R2 fascia_below_threshold=22, R3 price_above_ceiling=191 (NUOVA REGOLA)
- Coverage: 58.5% | max_changed: 36.6% (<50% OK)
- Rebrand candidates: 0 (in map=0, new proposed=0; rebrand_map.yaml `aliases: {}` coerente)
- Anomalie gate: 100 (1 leak Gotcha #4 UTILITA' SPA↔A2A → REJECT, contenuto in `anomalie` non applicato; resto same-supplier rename ACCEPT). anomalie_decisions.json = `{}` (nessuna decisione manuale → default)
- Rows CSV: 16198 → 24991
- Self-check step 02: tutti PASS (row_count, changed_prices, removed_intact, added_row_shape, format_validity)
- Output: output/2026-05-18/{report.json, report.md, qa_report.md, updates_only.csv, added_only.csv, costanti_full_updated.csv, skipped.json, apply_summary.json, preflight_report.json}
- Note:
  - FIX 1 — Gotcha #1 recidiva (167 added su 6 PIVA al fallback PIVA). Due bug concatenati: (a) `lib/arera_parsers.supplier_name_from_url` non gestiva URL con slash finale (`www.e3energy.it/` → ramo leftover-dot → `it`/`""`) — fix `split("/")` early + ramo leftover-dot itera da destra primo chunk len≥3 non-blacklist; (b) `tools/01_build_report.py` ~riga 461 aveva di nuovo `offer["supplier_name"] or offer["piva"]` — rimosso. Recuperati 6 fornitori: e3energy (163 righe in added), estiaenergie, snieenergy, argos, minervaenergia, energit. Title-PIVA nel full output = **0** (verificato).
  - FIX 2 — NUOVA skip rule R3 (price ceiling). config.yaml `max_gas_price_smc=2.0`, `max_luce_price_kwh=0.7`. `apply_skip_rules` esteso in 01_build_report.py, SOLO tipo fissa. Skippa 191 offerte civetta PLACET (119 GAS + 72 LUCE, 65 fornitori distinti; mediana gas reale ~0.6 €/Smc, civetta fino a 5.0). CLAUDE.md regola #7 aggiornata.
  - CSV baseline datato 13-apr: confermato OK da Alessandro come stato WP corrente.
