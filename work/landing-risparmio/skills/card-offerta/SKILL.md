# SKILL: card-offerta

## Intent
Generare le card offerta HTML per un fornitore nell'accordion della landing, in formato `.tk-ofc` coerente con le quiz card. Output pronto per incollare nel `<div class="acc-offers">`. Partner: 2 card (1 luce + 1 gas) da Sheet. Non-partner: 4 card statiche (2 luce + 2 gas, 1 fisso + 1 variabile per commodity) con nomi offerte reali.

## Gotchas
- NON usare mai `.ofc` — è il vecchio formato, rimosso. Solo `.tk-ofc`.
- Il selettore `applyTipoFilter()` mostra/nasconde card per `data-tipo="luce"` o `"gas"`. NON usare `data-tipo="entrambi"` per card dual: genera 2 card separate (una luce, una gas).
- Per non-partner: aggiungere `<div class="tk-np-badge">` prima delle card.
- Per partner: NON aggiungere il badge.
- I loghi partner vanno in `.rv-h` come `<img class="alo-logo">`, non nel blocco card.
- Le stime mensili nella static fallback usano media italiana (2.700 kWh/anno luce, 1.400 Smc/anno gas). Quando lo Sheet carica, JS sovrascrive tutto con dati reali.
- Non aggiungere `margin-bottom` alle card: `.acc-offers` ha già `gap:6px`.
- Le card non-partner sono STATICHE nell'HTML (4 per fornitore: 2 luce + 2 gas). JS NON le sovrascrive — solo `applyTipoFilter()` le mostra/nasconde. Nomi offerte reali obbligatori (ricerca su selectra.net / luce-gas.it). NON usare nomi generici "Offerta Luce"/"Offerta Gas".
- Per ogni non-partner servono almeno 2 offerte per commodity (1 fisso + 1 variabile) così che qualsiasi selezione nel quiz mostri sempre almeno 2 card nell'accordion.
- `renderNonPartnerCard()` esiste ancora nel JS ma non viene più chiamata da `buildAccordion`. Mantenuta per eventuale uso futuro.

## Runtime Rules
1. Input obbligatori: `nome_offerta_luce`, `nome_offerta_gas`, `prezzo_luce` (€/kWh), `prezzo_gas` (€/Smc), `ccv_mensile`, `is_partner` (bool), `url_cta`
2. Input opzionali: `pricing_luce` (fisso|variabile, default fisso), `pricing_gas` (fisso|variabile, default fisso), `stima_luce` (€/mese), `stima_gas` (€/mese)
3. Se `pricing=variabile`, mostrare `PUN + X €/kWh` o `PSV + X €/Smc` invece del prezzo assoluto
4. Se `stima_luce` / `stima_gas` non fornite, calcolare: `round(prezzo * consumo_medio / 12 + ccv)` dove `consumo_medio_luce=2700`, `consumo_medio_gas=1400`
5. Se `is_partner=false`: anteporre badge non-partner alle card
6. Tag color: `fisso` → `.tk-ofc-tag.fisso` (viola), `variabile` → `.tk-ofc-tag.variabile` (teal)
7. Entrambe le card vanno dentro `<div class="acc-offers">` come siblings diretti
8. La static fallback è sostituita dal JS quando lo Sheet carica — i dati non devono essere perfetti, ma ragionevoli

## Input
```
nome_fornitore:      es. "Illumia"
nome_offerta_luce:   es. "Wow Luce"
nome_offerta_gas:    es. "Wow Gas"
prezzo_luce:         es. 0.1250      (€/kWh)
prezzo_gas:          es. 0.48        (€/Smc)
ccv_mensile:         es. 4           (€/mese, quota fissa)
pricing_luce:        fisso | variabile
pricing_gas:         fisso | variabile
stima_luce:          es. 32          (€/mese, opzionale)
stima_gas:           es. 57          (€/mese, opzionale)
is_partner:          true | false
url_cta:             es. "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/"
```

## Workflow
1. Raccogliere tutti gli input (chiedere quelli mancanti)
2. Calcolare stime se non fornite
3. Generare HTML per card luce
4. Generare HTML per card gas
5. Comporre il blocco `.acc-offers` completo
6. Comunicare dove incollarlo (nel `<details>` del fornitore in `codice_testo.html`)

## Output

### Template card luce (fisso)
```html
<div class="tk-ofc" data-tipo="luce" data-pricing="fisso"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag fisso">Fisso</span><span class="tk-ofc-tag" style="background:#1f2340">Luce</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_luce}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> {prezzo_luce} &euro;/kWh &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_luce}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Template card gas (fisso)
```html
<div class="tk-ofc" data-tipo="gas" data-pricing="fisso"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag fisso">Fisso</span><span class="tk-ofc-tag" style="background:#1f2340">Gas</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_gas}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> {prezzo_gas} &euro;/Smc &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_gas}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Template card luce (variabile)
```html
<div class="tk-ofc" data-tipo="luce" data-pricing="variabile"><div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px;margin-bottom:5px"><span class="tk-ofc-tag variabile">Variabile</span><span class="tk-ofc-tag" style="background:#1f2340">Luce</span><span style="font-size:14px;font-weight:700;color:#1f2340">{nome_offerta_luce}</span></div><div class="tk-ofc-det"><b>Prezzo:</b> PUN + {spread_luce} &euro;/kWh &middot; <b>Quota fissa:</b> {ccv_mensile} &euro;/mese</div><div class="tk-ofc-det" style="color:#888;margin-top:2px">Stima media italiana</div></div><div class="tk-ofc-bot"><div><span class="tk-ofc-val">{stima_luce}&euro;</span><span class="tk-ofc-per">/mese</span></div><a class="tk-ofc-cta" href="{url_cta}" target="_blank" rel="noopener">Scopri &rarr;</a></div></div>
```

### Blocco completo acc-offers (non-partner — 4 card: 2 luce + 2 gas)
```html
<div class="acc-offers">
<div class="tk-np-badge">Questo fornitore non &egrave; partner di papernest. Le offerte sono mostrate a solo scopo informativo.</div>
{card_luce_fisso}
{card_luce_variabile}
{card_gas_fisso}
{card_gas_variabile}
</div>
```

### Blocco completo acc-offers (partner)
```html
<div class="acc-offers">
{card_luce}
{card_gas}
</div>
```

## Logo partner (solo per rv-h)
Sostituire `<div class="alo" ...>X</div>` con:
```html
<img class="alo-logo" src="{logo_url}" alt="{nome_fornitore}">
```
Logo URL attivi (CDN papernest):
- Engie: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/engie-logo-1.png`
- Illumia: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/img-src-5.png`
- Iren: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/08/logo_iren_2020.jpg`
- Magis: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/03/images.png`

## QA Gates
- [ ] Entrambe le card hanno `data-tipo` corretto (luce/gas)
- [ ] Non-partner ha `.tk-np-badge` prima delle card
- [ ] Partner NON ha badge
- [ ] Prezzi variabili usano `PUN +` / `PSV +` prefix
- [ ] CCV mostrato in entrambe le card
- [ ] URL CTA valido e punta a papernest.it
- [ ] Nessun `margin-bottom` inline sulle card
