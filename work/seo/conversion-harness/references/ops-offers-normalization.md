# Ops Offers Normalization

## Source Found

Current raw Ops source in repo:

```text
work/seo/landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv
```

There is also a copy-like source in:

```text
work/seo/revamp/Italy O&R __ Ops offers overview - Energy (1).csv
```

## Current Issue

The source is a business spreadsheet export with multi-row headers and scoring metadata. It is useful as source of truth, but not safe as direct runtime input.

## Required Runtime Shape

Normalize into:

```csv
offer_id,supplier,offer_name,service_type,pricing_type,estimated_annual_cost_eur,commercial_priority,is_partner,cta_url,compliance_note
```

The actual generated catalog may include audit columns after these core fields. `scripts/run_harness.py` consumes only the core fields.

## Implemented Normalizer

```bash
python3 scripts/normalize_ops_offers.py
```

Default source:

```text
../landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv
```

Default output:

```text
fixtures/offer_catalog.from_ops.csv
```

## Rules

- Runtime code must not infer column meaning from visual spreadsheet layout.
- Partner eligibility must be explicit in `is_partner`.
- Commercial priority must be numeric and documented.
- Price values used for ranking must be annualized before entering the harness.
- Each offer row must be either `luce`, `gas`, or `dual`.
- MVP includes only `B2C` rows where `The offer is currently available = Yes`.
- MVP excludes rows whose offer name contains `only in bundle`, because they are not safe to present as standalone recommendations without Ops confirmation.
- `dual` rows are synthetic: for each supplier, the normalizer combines the lowest estimated active B2C luce offer with the lowest estimated active B2C gas offer.

## Annualization Assumptions

Aligned with the existing `landing-risparmio` fallback config:

| Assumption | Value |
|---|---:|
| PUN | `0.1144` EUR/kWh |
| PSV | `0.3768` EUR/Smc |
| Luce consumption | `2600` kWh/year |
| Gas consumption | `1400` Smc/year |

Formula:

```text
fixed offer: unit_price * annual_consumption + monthly_fee * 12
variable offer: (PUN_or_PSV + spread) * annual_consumption + monthly_fee * 12
```

## Next Step

Confirm with Ops whether the source columns and B2C availability flag are stable enough to treat this normalizer as production input.
