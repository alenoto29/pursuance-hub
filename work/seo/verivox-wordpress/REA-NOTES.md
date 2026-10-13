# Verivox reconstruction evidence

Observed 2026-10-13 using REA CLI **6.4.0**, Chrome 155 and a separate temporary
browser profile. Target: https://www.verivox.de/stromvergleich/vergleich/ with
the user's Berlin 10115 / location 7358 / electricity 2500 kWh comparison state.
The two deliverables are an Italian Papernest adaptation, not copied Verivox
HTML, JavaScript, tariff data, branding or backend APIs.

## Investigation and evidence

1. Headless Chrome reached Cloudflare's challenge. An ordinary Chrome profile
   loaded the real application without bypassing the challenge.
2. `rea inspect-web-page` captured DOM/accessibility and source resource URLs.
   Capture: `.tmp/source-initial.json`. Evidence ID:
   `ev_3974f8cec6e20645c27b6b92fbd412f146dac57810eb0e961155976256822297`.
3. `rea capture-browser-scenario` recorded annual display, excluding bonuses,
   result refresh and expansion of price details. All five requested actions
   completed. Capture: `.tmp/source-scenario-evidence.json`.
4. Browser observations then expanded a tariff breakdown, selected two offers
   and followed the first organic offer's “Weiter” button to its offer page.
   No contact, address, payment, meter or bank data were entered or submitted.
   Capture: `.tmp/source-journey.json`; source screenshots remain in `.tmp/`.

The local raw captures are ignored throwaway evidence; their hashes and REA IDs
are committed in `source-observations.json`. Website text and tariff records are
not republished inside the WordPress deliverables.

## Observable source behavior

The source keeps comparison state in the hash route, including postcode, local
location ID, consumption, bonus mode, duration, guarantee, sort and benchmark.
It also serializes state into a Base64 `q` array. Array positions are not treated
as a public API contract or reverse-engineered without further source evidence.

The result page has a benchmark card, a filter column and a result column.
Sponsored placements are labelled separately and may differ from ordinary
result filters. The initial observed ordinary list showed 106 of 227 tariffs.
Filters cover duration, guarantee, green energy, bonus treatment, tariff type,
customer satisfaction, regional providers, direct switching and provider caps.
Sorting covers total price, unit price, standing charge, reviews and provider
name. Pagination loads twenty more or all results. Cards expose expandable
price/contract/source/review/provider details and comparison checkboxes.

The price breakdown establishes annual consumption × unit price + annual
standing charge − eligible first-year bonuses. Monthly average divides by 12;
the estimated debit can use a different installment count. Annual standing
charge is authoritative: multiplying its rounded monthly display can differ.
The selected offer page exposes contract terms, documents and optional upgrades.
The final personal-data application and contractual submission were not executed.

## Observed network boundary

The recorded filter change issued a POST to:

`https://service.verivox.de/api/energy/offers/v2/electricity/postCode/10115/recommended`

Expanding details issued a GET to:

`https://service.verivox.de/api/energy-offer-info-service/electricity`

Tariff identifiers and comparison criteria link the list to details and the
offer-page hash route. Runtime scripts load from `apps.vxcdn.com/products/energy/`.
Server-side tariff eligibility, availability and commercial ranking cannot be
recovered from public DOM alone. These private services are not dependencies
of the Papernest implementation.

## Mapping to the Italian implementation

| Source responsibility | Papernest result |
|---|---|
| Location/consumption profile | Supply selector, optional Italian CAP, annual kWh/Smc |
| Benchmark | Optional user baseline for the same partial cost components |
| Filters | Verified price type, supplier, partner and provider-cap fields |
| Indexed price | Editable repository PUN/PSV scenario plus catalog spread |
| Sorting | Annual partial cost, unit price, fixed fee, provider A–Z/Z–A |
| Monthly/annual view | Same annual calculation; monthly is divided by 12 |
| Details | Arithmetic, assumptions, exclusions and missing-condition disclosure |
| Comparison selection | Up to three tariffs in a keyboard-accessible dialog |
| Additional results | Six more or all repository offers |
| Offer-page/contract handoff | Source catalog's existing Papernest destination |
| Sponsors/reviews/green/bonus/duration | No invented values or unsupported filters |
| Live German backend | Replaced by user-selected Italian repository data |

Twenty B2C snapshot records are embedded: ten electricity and ten gas offers
from Engie, Illumia, Iren and Magis. Source SHA-256:
`20557957873449b4a5cf0d59c5515e70a02d5dc15a73ede3d81851a393951da7`.
`commercial_priority` and synthetic dual rows are deliberately not imported.
The last repository catalog revision is 2026-07-06; this is not evidence of
today's availability. CAP-specific eligibility cannot be inferred from it.

## Verification and limits

The browser suite checks source arithmetic, indexed recalculation, filtering,
sorting, pagination, selections, dialog focus/Escape, URL input, validation,
scope isolation and five viewport widths from 320 to 1440px. It also checks
empty/excessive consumption, extreme valid prices and absence of external requests.
Both snippets have balanced tags, only CAT palette colors, scoped selectors,
no inline style attributes and no WordPress dollar delimiters.

The result ends at the existing Papernest handoff. It does not recreate Verivox's
private ranking engine, German tax model, customer accounts, lead submission,
payments, provider contracting, price alerts or live postcode availability.
Those require services/data absent from the selected catalog and cannot be
truthfully supplied by two self-contained HTML fragments. WordPress's actual
theme, script preservation and CSP must still be checked on staging.

Public references used to cross-check terminology and bonus arithmetic:
[REA browser guide](https://rea.tools/guides/browser/),
[Verivox price calculation](https://www.verivox.de/strom/strompreis-berechnen/),
[Verivox comparison recommendations](https://www.verivox.de/strompreisvergleich/).
