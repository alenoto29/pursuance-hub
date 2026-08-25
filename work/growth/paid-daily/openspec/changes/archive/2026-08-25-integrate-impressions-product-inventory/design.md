# Design

## Impression ownership

Meta device rows are aggregated to campaign × day. The native Meta layer takes precedence
over overlapping manual iOS estimates, while the isolated Android manual row remains.
Google Play's `Google Play explore` and `Paid and direct` columns are components of the
same daily total and are summed once. Apple Ads continues to use the campaign export.

## Product inventory events

The BigQuery input is a snapshot history with repeated inventory IDs. Creation is dated on
the earliest `created_at` per ID. A signed inventory is the first snapshot with
`status=finalized`, dated on that version's `updated_at`; `signing` is not complete. Later
deletion does not erase a historical creation/signature event.

Only daily counts reach JSON/HTML. IDs and owner IDs remain in the raw input outside the
repo and local ingest checkpoint.

## Filter semantics

AppsFlyer funnel users remain acquisition-filter-aware. Product inventory counts are global
and therefore respond only to date/grain controls. Their legend and panel copy carry the
`product-wide` label so a source-isolated view cannot be mistaken for attributed inventory.
