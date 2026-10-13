# Energy comparator for papernest.it

Two standalone Italian WordPress fragments, reconstructed from the observable
Verivox comparison journey and populated with the existing Italian Ops catalog.

## WordPress installation

1. Paste `intro.html` into the page's **Intro / raw HTML** field.
2. Paste `testo.html` into **Content / raw HTML**, after the intro. In Gutenberg,
   use Custom HTML blocks in the same order. WordPress supplies the page H1.
3. Use an editor/account that preserves inline `<style>` and `<script>` tags.
   If your installation strips scripts through `wp_kses`, an administrator must
   enqueue the script/styles through the site's approved mechanism instead.
4. On staging, confirm both snippets survive saving and that the compare button,
   sorting, details and dialog work. A WordPress CSP must allow these inline
   scripts/styles or they must be enqueued with the site's nonce policy.

No iframe, build runtime, npm dependency, remote offer request, tracking,
cookies, local storage or collection of personal contact details. Every CSS
selector is scoped to the project. The snippets contain no dollar characters
because Papernest's constant replacement can corrupt JavaScript containing them.
Native `dialog`, `details`, form fields and buttons provide keyboard behavior.
The frontend expects both fragments once on the same page, in the stated order.
For local preview you can also open `testo.html` alone in Chrome: it inserts
the embedded profile form only when `intro.html` is absent.

## Data and calculation

Source: `../conversion-harness/fixtures/offer_catalog.from_ops.csv`, repository
version committed 2026-07-06. The page displays that date, not the build date.
The imported catalog contains available-at-snapshot B2C electricity/gas records;
synthetic dual combinations are excluded because they are not supplier tariffs.
Historical availability is never claimed to prove current availability.

Annual partial estimate = annual consumption × effective unit price + 12 × monthly fee.
For indexed prices: effective unit price = selected PUN/PSV assumption + source spread.
The source assumptions are PUN 0.1195 EUR/kWh and PSV 0.5018 EUR/Smc.
They are editable scenarios, not live indices or forecasts. Monthly estimate is
annual estimate divided by twelve, not the supplier's payment installment.
Annual totals round once to cents. Commercial priority never affects ranking.

These are **energy + commercial fixed fee estimates**, not whole-bill estimates.
Transport, system charges, excise, VAT, separately billed losses and other
components are excluded. A user-provided baseline must cover the same components.
Missing bonus amounts are not subtracted; missing duration, guarantee, green
certification, ratings and geographic coverage are not inferred.
The CAP is only a profile reference and does not filter geographic availability.

“Verifica condizioni” hands off to the existing Papernest URL in the catalog.
It is not a tariff-specific contract checkout, payment form or lead submission.
Provider pages/general comparison must confirm the chosen offer and current price.

## Refresh and verification

Browser verification uses Node 24's built-in CDP client, with no npm test
dependencies. Start a separate test Chrome first (macOS example):

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --remote-debugging-port=9222 --user-data-dir=/private/tmp/pec-test-browser
```

For another debugging endpoint set `CDP_ENDPOINT` when running the test.

```sh
python3 work/seo/verivox-wordpress/build_catalog.py
node work/seo/verivox-wordpress/tests/verify.mjs
```

The builder verifies source arithmetic, identifiers, prices and CTA origins,
then embeds a complete copy in `testo.html`. It does not modify the source
catalog. When using a newer source, update the two visible catalog-date statements
and this provenance section to the actual source revision before publishing.
Tests load the two fragments together and exercise calculations, filters, sorting,
comparison, handoff, validation, URL history and desktop/mobile layouts.
`REA-NOTES.md` documents source evidence and reconstruction boundaries.

This deliverable has been verified locally. No WordPress page has been published;
script preservation and the actual theme/CSP still require staging validation.
