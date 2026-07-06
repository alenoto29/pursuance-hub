# Verivox Reference Notes — Offer Comparator UI

Date: 2026-07-06
Context: reference analysis for replicating a Verivox-style electricity comparison flow with the Papernest CAT design system inside `landing-risparmio`.

## Goal

Build a Papernest-compliant offer comparison section inspired by Verivox:
- left filters / current consumption context,
- central list of offer cards,
- expandable detail tabs per offer,
- final handoff screen after clicking "Further",
- strong monthly-price comparison and savings framing.

This document is a memory aid. It is not implementation code.

## Reference Inputs

User provided screenshots:
- Main comparison page with sidebar filters and sponsored results.
- Offer detail: Price tab.
- Offer detail: Contract terms tab.
- Offer detail: Energy sources tab.
- Offer detail: Reviews tab.
- Offer detail: Provider tab.
- Post-click "Further" summary / conversion card.

Verivox URL context:
- Postal code: `10365`
- Location: `Berlin / Lichtenberg`
- Product: electricity
- Consumption: `2,500 kWh/year`
- Price display: monthly
- Sorting: popularity / recommended tariffs
- Contract duration filter: 12 months selected in controls, but first displayed offer has 24-month initial term.

## Page Anatomy

### Header / Trust Bar

Verivox top area contains:
- logo,
- hamburger menu,
- consultation phone number,
- schedule callback link,
- login,
- ad banner below nav.

Papernest mapping:
- do not replicate Verivox brand/header.
- use existing page header / WordPress page environment.
- if a trust strip is needed, use Papernest wording and CAT tokens.

### Left Sidebar

Blocks observed:
- "Your current consumption"
  - Postal code: `10365`
  - Location: `Berlin / Lichtenberg`
  - Consumption: `2.500 kWh/Jahr`
  - edit icon button
- "Activate price alert" toggle
- filter mode tabs:
  - Verivox recommendations
  - All available tariffs
- "Price display"
  - yearly / monthly segmented control
- "Initial term in months"
  - slider with ticks `1`, `3`, `6`, `12`, `24`
  - 12 selected in screenshot
- checkboxes:
  - Show shorter runtimes
  - Price guarantee for the initial term
- eco / climate tariff filter starts below fold.

Papernest mapping:
- sidebar should be a compact filter panel on desktop.
- on mobile, collapse filters above results or into a sticky drawer/button.
- use CAT segmented controls, checkboxes, toggles and sliders; avoid freeform Verivox orange styling.

### Benchmark Tariff Box

Central top box:
- "Your comparison tariff for calculating savings"
- Provider: `Vattenfall Europe Sales GmbH`
- Rate: `Berlin Basic Private Electricity`
- Labor price: `37,93 ct/kWh`
- Base price: `14,39 €/Monat`
- Average per month: `93,41 €`
- explanatory note: default supplier preselected and prices can change.

Papernest mapping:
- useful as "La tua tariffa attuale / tariffa di confronto".
- make the benchmark explicit because savings depend on this baseline.
- include legal/compliance note that estimates are indicative and based on selected consumption/profile.

## Offer Card Anatomy

First reference offer:
- Provider: `Vattenfall`
- Offer name: `EcoElectricity24`
- Rating: `4.3` with `3,830` reviews
- Labor price: `32.10 ct/kWh`
- Base price: `€11.90/month`
- Bonuses:
  - `€134` new customer bonus
  - `€210` instant bonus
- Badges:
  - sponsored / advertisement
  - eco
  - tariff expert tip
  - Berlin local/ranking badge
- Terms summary:
  - limited price guarantee: `24 months`
  - initial term: `24 months`
- Price block:
  - `€50.11` average per month in the first year
  - `€519.63 saved`
- Actions:
  - Compare tariffs checkbox
  - Order hotline
  - Details button with chevron
  - Further CTA

Second reference offer:
- Provider: `E.ON`
- Offer name: `E.ON Green Electricity Extra 12`
- Rating: `3.9` with `4,572` reviews
- Labor price: `30.57 ct/kWh`
- Base price: `€12.48/month`
- Bonuses:
  - `€137.10` new customer bonus
  - `€161.39` instant bonus
- Price: `€51.29` average per month.

Papernest mapping:
- primary card hierarchy should be:
  1. provider + offer name,
  2. monthly estimate,
  3. savings vs benchmark,
  4. unit price + fixed monthly cost,
  5. contract guarantee/term,
  6. partner/compliance badge,
  7. CTA.
- avoid copying Verivox "Advertisement" framing unless legally required. For Papernest, use clear partner/non-partner disclosure already defined in `SPEC.md`.
- Verivox purple border/ribbons should become CAT primary (`#5a52ff`) or Papernest deal-card badges, not raw Verivox styling.

## Expanded Details

Each offer has tabbed details. Tabs observed:
- Price
- Contract terms
- Energy sources
- Reviews
- Provider

### Price Tab

Rows:
- Your consumption figure: `2,500 kWh per year`
- Energy price per kWh: `32.10 cents per kWh`
- Total labor cost: `€802.50 per year`
- Base price: `€142.80 per year (€11.90 per month)`
- Total price in first year without bonus: `€945.30 per year`
- Average per month without bonus: `€78.77 per month`
- New customer bonus: `€134.00`
- Instant bonus: `€210.00`
- Total price in first year including bonus: `€601.30 per year`
- Average per month including bonus: `€50.11 per month`
- Estimated monthly payment/account debit: `approximately €85.94 per month`
- Note: user likely pays 11 monthly installments; estimated payment excludes potential first-year bonuses.
- Gross prices valid since: `04.07.2026`

Important UX insight:
- Verivox separates "average monthly cost including bonuses" from "estimated monthly payment". This is useful because bonus-adjusted average can look lower than actual debit.

Papernest mapping:
- include both:
  - "Costo medio mensile stimato"
  - "Rata/acconto mensile stimato" if available
- add a note when bonuses reduce first-year average but not necessarily monthly debit.

### Contract Terms Tab

Rows:
- Initial operating time: `24 months`
- Notice period: `1 month`
- Contract extension: `indefinitely`
- Limited price guarantee: `24 months`
- Discounts: `monthly`
- Deposit: `no`
- Online tariff: `Yes`
- Costs for mME: `contain`
- link: terms and conditions for the tariff

Papernest mapping:
- Italian labels likely:
  - Durata iniziale
  - Preavviso
  - Rinnovo
  - Garanzia prezzo
  - Sconti
  - Deposito/cauzione
  - Offerta online
  - Costi contatore inclusi
  - Condizioni dell'offerta

### Energy Sources Tab

Current tariff mix:
- Regenerative: `49.1%`
- Renewable EEG-subsidized: `50.9%`
- Radioactive waste: `0 g/kWh`
- CO2 emissions: `0 g/kWh`

German national average comparison (2025):
- Regenerative: `10.7%`
- other fossil fuels: `1.4%`
- "Money" appears in screenshot, likely translation/OCR issue for coal/lignite: `22.3%`
- natural gas: `14.7%`
- Renewable EEG-subsidized: `50.9%`

Papernest mapping:
- for Italian Papernest pages, only include this tab if we have reliable source mix data.
- otherwise replace with a lighter "Energia e sostenibilita" block using available certified fields.
- avoid unsupported claims about CO2/renewable mix.

### Reviews Tab

Observed:
- rating `4.3 out of 5`
- total `3,830 reviews`
- filters:
  - All
  - Change process
  - 1st year of contract
- distribution:
  - 5 stars: `65%`
  - 4 stars: `17%`
  - 3 stars: `4%`
  - 2 stars: `2%`
  - 1 star: `12%`
- sample recent reviews:
  - Klaus M., July 5 2026: costs clearly arranged/reasonable.
  - Roland G., July 5 2026: switching was quick and easy; price change information timely; invoicing accurate.
  - Anonymous, July 4 2026: "It went really well".

Papernest mapping:
- if reviews are used, keep source and verification status explicit.
- existing `landing-risparmio` SPEC already says public comments are from Reddit/X/YouTube and not verified by Papernest.
- do not invent review counts or ratings.

### Provider Tab

Provider facts:
- `Vattenfall Europe Sales GmbH`
- Amerigo-Vespucci-Platz 2
- 20457 Hamburg
- Owner: Vattenfall Europe AG (100%)
- Founding: July 4, 2002
- Employees 2026: 21,000
- Customers 2026: 12 million
- Revenue 2025: 234,915 million SEK (approx. 21.65 billion EUR)

Papernest mapping:
- provider tab can become "Scheda fornitore".
- only include facts from reliable source or existing provider pages.
- for partner offers, link to Papernest supplier/offer page when available.

## Further / Conversion Screen

After clicking "Further", Verivox shows a cleaner confirmation card:
- green top ribbon: "Tariff expert tip"
- provider logo + offer name
- benefits:
  - switch online for free
  - no exchange fee
- price block:
  - `€50.11` average per month
  - estimated discount/account debit `€85.94` with `11 times per year`
  - `€519.63 saved`
- primary CTA: `SWITCH IN 5 MINUTES`
- detail table:
  - labor price: `32.10 ct/kWh`
  - base price: `€11.90/month`
  - new customer bonus: including `€134.00`
  - instant bonus: including `€210.00`
  - initial runtime: `24 months`
  - limited price guarantee: `24 months`

Papernest mapping:
- this is a strong model for a post-selection summary.
- CTA should match Papernest funnel, likely call or lead CTA, not "switch in 5 minutes" unless approved.
- possible CTA wording:
  - "Parla con un esperto"
  - "Verifica l'offerta"
  - "Scopri l'offerta"
- keep compliance wording from `SPEC.md`: avoid "migliore"; prefer "adattata al tuo profilo".

## Data Model Needed

Per offer:
- provider name
- provider slug / URL
- logo
- partner status
- offer name
- energy type: luce / gas / both
- pricing type: fixed / variable
- unit price
- fixed monthly cost / CCV
- estimated yearly cost before bonuses
- estimated monthly average before bonuses
- bonus fields, split by type
- estimated yearly cost after bonuses
- estimated monthly average after bonuses
- estimated monthly debit/account payment, if available
- savings vs benchmark
- contract duration
- notice period
- renewal rule
- price guarantee duration
- deposit
- online tariff flag
- green/eco attributes
- review rating/count/source
- provider facts/source
- valid-since date
- CTA URL or phone handoff target

## Implementation Direction With PPN Design System

Use CAT tokens and constraints:
- primary: `#5a52ff`
- navy: `#212430`
- teal: `#02c5ae`
- success: `#00bc7d`
- warning/star: `#fd9a00` or documented yellow/star token
- border: `#DDE2F7` or CAT default border
- card radius: about `8-10px`
- spacing scale: `4, 8, 12, 16, 20, 24, 32, 40, 48, 64`
- class prefixes must stay project-safe: likely `.ckq-` for quiz/funnel, `.tk-` for content/results, or a new local prefix if we build a separate component.

Avoid:
- Verivox orange as primary CTA unless mapped to a Papernest-approved token.
- copying Verivox ad labels, badges, layout colors, or exact visual identity.
- hidden legal/commercial ranking logic.
- fake reviews, fake savings, fake provider data.

## Open Questions For Alessandro

1. Is the target a full replacement for the current accordion, or a new comparison module inside the existing `codice_testo.html`?
2. Should the offer card show only Papernest partners, or all providers with partner/non-partner disclosure?
3. Which action should the main CTA trigger: phone call, offer page click, existing quiz result, or a new lead form?
4. Do we have real bonus / monthly debit data for Italian offers, or only unit price + CCV?
5. Should reviews come from the existing Reddit/X/YouTube evidence, internal review pages, or be omitted?
6. Do we need an eco/source-mix tab for Italian suppliers, or should that be replaced by a simpler "Dettagli offerta" tab?
7. Should the Verivox-style "Further" screen be inline in the page, a modal, or a separate section revealed after CTA click?

## Suggested Build Steps Later

1. Confirm scope and data availability.
2. Map the final fields to current `Offerte_DB` / Google Sheet columns.
3. Decide component placement inside `codice_testo.html`.
4. Design static desktop and mobile structure with CAT tokens.
5. Build one static offer card and expanded details state.
6. Add data-driven rendering only after the static UI is approved.
7. Add filters/sorting after the data model is stable.
8. Add "Further" summary state.
9. Run `landing-validator` and `italian-proofreader` before publish.

## Visual Hierarchy To Preserve

The strongest UX patterns to keep:
- benchmark tariff shown before results;
- monthly price is visually dominant;
- savings is visible but secondary;
- details are tabbed and structured, not dumped into a long paragraph;
- bonuses are split and their effect on real monthly payment is explained;
- final CTA page summarizes the selected offer before conversion.

