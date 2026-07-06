# Spike: gas forward curve (TTF/PSV) for D+5-7 — NO-GO (2026-06-11)

Goal: free, historicizable day-by-day forward gas curve (2022→today) so the model
sees the market's expectation for target days D+5-7 instead of spot lag≥2.

## Findings

1. **MGP-GAS zips (already cached, `data/raw/zips/MGPGAS_*.zip`)**: continuous-trading
   products with prices are `MGP-<date>` with delivery−session spread
   {1d: 1621, 2d: 622, 3d: 339, 4d: 6, 5d: 2} priced rows over 2022→2026-06,
   plus `WE-*` (421) / `WD-*` (99, 2026 only). The curve dies at D+3.
   No D+5-7 coverage. (probe: parse of all `*SintesiScambio.xml`)
2. **GME MGS** (`Mercato=MGS`, ModuleId 12098/TabId 1902 works): storage market,
   single `GiornoGas` spot rows — not a forward curve.
3. **GME MT-GAS** (monthly/BoM futures, would be only a proxy anyway —
   not day-by-day): download API rejects everything —
   `Mercato=MTGAS` + `Settore=SintesiScambio|EsitiaFRE|...` → 417 InvalidFilter;
   `Settore=OffertePubbliche` is a valid filter but returns 404 NoData on every
   range tested (2022/2025/2026). No public archive accessible programmatically.
4. **ICE TTF / barchart**: paid → excluded by protocol.

## Verdict

NO honest source exists for "what the forward curve showed on day X" backfilled
to 2022 for day-level deliveries D+5-7. Reconstructed proxies = leakage → forbidden.
**Experiment NO-GO. Stopped before any model work.** Re-open only if a free
historical TTF daily-settlement source appears (day-level products, as-of dates).
