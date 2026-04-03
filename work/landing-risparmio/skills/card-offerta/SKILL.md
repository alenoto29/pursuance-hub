# SKILL: card-offerta

## Intent
Generate offer card HTML for a supplier in the landing accordion, in `.tk-ofc` format consistent with quiz cards. Output ready to paste into `<div class="acc-offers">`. Partner: 2 cards (1 electricity + 1 gas) from Sheet. Non-partner: 4 static cards (2 electricity + 2 gas, 1 fixed + 1 variable per commodity) with real offer names.

## Gotchas
- NEVER use `.ofc` — that's the old format, removed. Only `.tk-ofc`.
- The `applyTipoFilter()` selector shows/hides cards by `data-tipo="luce"` or `"gas"`. DO NOT use `data-tipo="entrambi"` for dual cards: generate 2 separate cards (one electricity, one gas).
- For non-partners: add `<div class="tk-np-badge">` before the cards.
- For partners: DO NOT add the badge.
- Partner logos go in `.rv-h` as `<img class="alo-logo">`, not in the card block.
- Monthly estimates in the static fallback use Italian average consumption (2,700 kWh/year electricity, 1,400 Smc/year gas). When the Sheet loads, JS overwrites everything with real data.
- Don't add `margin-bottom` to cards: `.acc-offers` already has `gap:6px`.
- Non-partner cards are STATIC in the HTML (4 per supplier: 2 electricity + 2 gas). JS does NOT overwrite them — only `applyTipoFilter()` shows/hides them. Real offer names required (search on selectra.net / luce-gas.it). DO NOT use generic names like "Offerta Luce"/"Offerta Gas".
- Each non-partner needs at least 2 offers per commodity (1 fixed + 1 variable) so that any quiz selection always shows at least 2 cards in the accordion.
- `renderNonPartnerCard()` still exists in JS but is no longer called by `buildAccordion`. Kept for possible future use.

## Runtime Rules
1. Required inputs: `nome_offerta_luce`, `nome_offerta_gas`, `prezzo_luce` (€/kWh), `prezzo_gas` (€/Smc), `ccv_mensile`, `is_partner` (bool), `url_cta`
2. Optional inputs: `pricing_luce` (fisso|variabile, default fisso), `pricing_gas` (fisso|variabile, default fisso), `stima_luce` (€/month), `stima_gas` (€/month)
3. If `pricing=variabile`, show `PUN + X €/kWh` or `PSV + X €/Smc` instead of the absolute price
4. If `stima_luce` / `stima_gas` not provided, calculate: `round(prezzo * consumo_medio / 12 + ccv)` where `consumo_medio_luce=2700`, `consumo_medio_gas=1400`
5. If `is_partner=false`: prepend non-partner badge before cards
6. Tag color: `fisso` → `.tk-ofc-tag.fisso` (purple), `variabile` → `.tk-ofc-tag.variabile` (teal)
7. Both cards go inside `<div class="acc-offers">` as direct siblings
8. The static fallback is replaced by JS when the Sheet loads — data doesn't need to be perfect, but reasonable

## Input
```
nome_fornitore:      e.g. "Illumia"
nome_offerta_luce:   e.g. "Wow Luce"
nome_offerta_gas:    e.g. "Wow Gas"
prezzo_luce:         e.g. 0.1250      (€/kWh)
prezzo_gas:          e.g. 0.48        (€/Smc)
ccv_mensile:         e.g. 4           (€/month, fixed fee)
pricing_luce:        fisso | variabile
pricing_gas:         fisso | variabile
stima_luce:          e.g. 32          (€/month, optional)
stima_gas:           e.g. 57          (€/month, optional)
is_partner:          true | false
url_cta:             e.g. "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/"
```

## Workflow
1. Collect all inputs (ask for missing ones)
2. Calculate estimates if not provided
3. Generate HTML for electricity card
4. Generate HTML for gas card
5. Compose the complete `.acc-offers` block
6. Indicate where to paste it (in the supplier's `<details>` in `codice_testo.html`)

## Output

### Electricity card template (fixed)
```html
<div class="tk-ofc" data-tipo="luce" data-pricing="fisso"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag fisso">Fisso</span><span class="tk-ofc-tag" style="background:#1f2340">Luce</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_luce}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> {prezzo_luce} &euro;/kWh &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_luce}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Gas card template (fixed)
```html
<div class="tk-ofc" data-tipo="gas" data-pricing="fisso"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag fisso">Fisso</span><span class="tk-ofc-tag" style="background:#1f2340">Gas</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_gas}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> {prezzo_gas} &euro;/Smc &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_gas}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Electricity card template (variable)
```html
<div class="tk-ofc" data-tipo="luce" data-pricing="variabile"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag variabile">Variabile</span><span class="tk-ofc-tag" style="background:#1f2340">Luce</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_luce}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> PUN + {spread_luce} &euro;/kWh &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_luce}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Complete acc-offers block (non-partner — 4 cards: 2 electricity + 2 gas)
```html
<div class="acc-offers">
<div class="tk-np-badge">Questo fornitore non &egrave; partner di papernest. Le offerte sono mostrate a solo scopo informativo.</div>
{card_luce_fisso}
{card_luce_variabile}
{card_gas_fisso}
{card_gas_variabile}
</div>
```

### Complete acc-offers block (partner)
```html
<div class="acc-offers">
{card_luce}
{card_gas}
</div>
```

## Partner logo (for rv-h only)
Replace `<div class="alo" ...>X</div>` with:
```html
<img class="alo-logo" src="{logo_url}" alt="{nome_fornitore}">
```
Active logo URLs (CDN papernest):
- Engie: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/engie-logo-1.png`
- Illumia: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/img-src-5.png`
- Iren: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/08/logo_iren_2020.jpg`
- Magis: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/03/images.png`

## QA Gates
- [ ] Both cards have correct `data-tipo` (luce/gas)
- [ ] Non-partner has `.tk-np-badge` before cards
- [ ] Partner does NOT have badge
- [ ] Variable prices use `PUN +` / `PSV +` prefix
- [ ] CCV shown in both cards
- [ ] CTA URL is valid and points to papernest.it
- [ ] No inline `margin-bottom` on cards
