# partner-cta-rules.md — logica CTA partner vs non-partner

Flag `partner_papernest` in `_data/fornitori-master.json` controlla layout e copy delle CTA. Verificare con `_data/partner-list.json` (lista fornitori partner attivi) per discrepanze.

## Partner = true (Eni Plenitude, Iren, Engie, Magis, Illumia, ...)

### Card podio / dashboard
- **Badge**: "Partner Papernest" (viola pieno `var(--pvf-primary)` = `#5a52ff`)
- **CTA primaria**: `Attiva con papernest` → form ricontatto papernest abilitato
- **CTA secondaria**: `Vedi su {fornitore}.it` → link sito ufficiale fornitore (target `_blank`, `rel=noopener`)

### Schema JSON-LD
- `Offer.seller` include `brand={fornitore}` + `partOfInvoice` link verso landing papernest
- `Service.provider` punta a `{fornitore}#org`

### Numero verde
- 6 card NV `pvf-nv-card` mostrano numeri verdi fornitore (info-only, NO `<a tel>`)
- Aggiungi 1 card papernest extra: "Ricontatto papernest gratis" + numero papernest (info-only, sempre)

## Partner = false (A2A, Enel Energia, Edison, Octopus, Sorgenia, EGEA, ...)

### Card podio / dashboard
- **Badge**: "Fornitore non partner" (viola outline: `background:var(--pvf-primary-50)`, `color:var(--pvf-primary)`, border `1px solid var(--pvf-primary)`)
- **CTA primaria**: `Vedi offerta` → link sito ufficiale fornitore (target `_blank`, `rel=noopener`)
- **CTA secondaria**: `Ricontatto gratis` → form papernest neutro (no commission tracking)

### Schema JSON-LD
- `Offer.seller` standard, senza `partOfInvoice`
- `Service.provider` punta a `{fornitore}#org` (entity authority)

### Numero verde
- 6 card NV come standard
- NO card papernest extra (per evitare confusione bait-and-switch)

## Constraints sempre validi (entrambi i casi)

1. **Zero `<a href="tel:...">`** ovunque (regola business hard rule)
2. **Numero verde fornitore** = info-only nelle nv-card (testo monospace con classe `.num`, NON clickable, NO link)
3. **CTA papernest standard** sempre presenti nel page flow:
   - `<ppn-cta-block-double>` fine intro (block 1)
   - `<ppn-cta-fullwidth-general>` metà pagina (post block 4 fisso/variabile)
   - `<ppn-cta-fine-testo>` fine pagina (post block 8 carousel commenti)
4. **Simulator shortcode** `$IT_NRJ0_simulatore_bolletta_fullwidth$` sempre presente block 4 prima di H2#2
5. **No CTA aggressiva** tipo "Compra ora", "Sconto X%", "Promo limited" — registro consulente (non hard-sell), allineato design system papernest
6. **Outbound link consentito SOLO** al sito ufficiale del fornitore protagonista (entity authority signal). Niente link a competitor o aggregatori esterni.

## Audit gate (B6)

Lo script `run_gates.py` verifica:
- `tel:` count == 0 (intero file)
- Outbound link unique domain count == 1 (solo `{fornitore}.eu` o `.com`)
- CTA papernest standard presenti (3 hooks: double, fullwidth-general, fine-testo)
- Simulator shortcode presente esattamente 1 volta
- Badge partner status coerente con `partner_papernest` flag in master

Fallimento gate = `NEEDS_FIX`, niente paste-back WP.
