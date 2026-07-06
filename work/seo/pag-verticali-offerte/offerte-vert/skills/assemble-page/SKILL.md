---
name: assemble-page
description: Assembla i componenti HTML + JSON dati in una pagina verticale offerte Papernest pronta per WordPress. Input: commodity (luce/gas/fibra/mobile/acqua). Output: 3 file HTML (intro, testo, preview full).
---

# assemble-page

## Intent

Prendere i blocchi componenti in `components/` + i dati in `data/{commodity}.json` → produrre 3 file HTML in `pages/` pronti per essere incollati nei campi WordPress `codice_intro` e `codice_testo`.

Non è una skill LLM-driven — è codice deterministico Python. LLM serve solo per scrivere/modificare i componenti, non per assemblarli.

**Struttura blocchi** (numerazione con gap al 02):
- `01_intro.html` → **tutto il codice_intro** (merged: ppn-intro + ARERA badge + ppn-podium + ppn-accordion + ppn-cta-block-double x2)
- `03_tabella-offerte.html` … `10_faq.html` → codice_testo

Il blocco 02 (accordion standalone) è stato assorbito dentro il 01. Vedi `../../SPEC.md § Blocco 01` per il contratto completo.

## Stato

**Non ancora implementata.** Scheletro da scrivere dopo aver validato almeno 3 componenti (evitare premature abstraction).

## Schema markup build step (da aggiungere quando si implementa)

Il file `../../SCHEMA_MARKUP.md` è la fonte canonica del JSON-LD `@graph` per la pagina. Quando si implementa questa skill, aggiungere uno step che **genera dinamicamente il blocco `ItemList` + `Offer` × N** partendo dalla data JSON, così che tabella visibile e schema restino sempre sincronizzati.

**Logica**:

```
for idx, offer in enumerate(data.podio + data.tabella, start=1):
  emit ListItem(
    position=idx,
    Offer(
      name=offer.nome_offerta,
      offeredBy=offer.fornitore,
      price=offer.prezzo_kwh,           # numero reale, non decorativo
      validFrom=first_day_of_month,
      validThrough=last_day_of_month,
      url=f"{page_url}#offer-{idx}"
    )
  )
emit numberOfItems = len(data.podio) + len(data.tabella)
```

Il resto dello schema (Organization, WebSite, WebPage, Article, FAQPage, BreadcrumbList) viene copiato statico dal file `SCHEMA_MARKUP.md` — solo ItemList+Offer richiedono sync con la data JSON.

**Output**: la skill deve emettere un file aggiuntivo `pages/{commodity}_schema.html` contenente il singolo `<script type="application/ld+json">` con l'array `@graph` completo, pronto per essere iniettato alla fine del campo `codice_testo` WP. **Non inlinarlo dentro `_testo.html`** — WP Flavor può strippare i `<script>` nei campi text; meglio gestirlo separatamente via plugin SEO (Rank Math / Yoast) o filtro `wp_head`.

**Vincolo critico**: il `numberOfItems` dello schema deve corrispondere **esattamente** al count effettivo del podio + tabella nella pagina visibile. Se la data JSON mostra 10 offerte, lo schema ne ha 10 — né una di più né una di meno. Mismatch = structured data spam → penalty Google.

**Placeholder da popolare** a build-time: `{MESE_ANNO}` (es. "aprile 2026"), `{DATA_PUBBLICAZIONE_ISO}`, `{DATA_MODIFICA_ISO}` (ora corrente), `{PUN_ATTUALE}` (da `work/seo/costanti/` o manuale), `{N_TOTALE_OFFERTE}` (count calcolato).

## Gotchas (confermate in WP 2026-04-14, aggiornate 2026-04-15)

- **Font: `inherit !important`, mai hardcoded `'Avenir'`** nel blocco `codice_testo`. Il tema WP applica il suo font con specificity alta sui figli di `.pvo-testo`, e `font-family:'Avenir',...` sul wrapper non si propaga. Fix: l'`assemble-page` deve emettere una regola `font-family:inherit !important` su tutti i tag testuali (lista: `h1-h6, p, span, div, li, td, th, a, button, label, strong, em, small`), così il blocco eredita lo stesso font del body WP che `ppn-intro` usa nel blocco 01. Non usare selettore `*` (romperebbe icone SVG Lucide). Vedi `SPEC.md § Gotchas globali`.
- **No `max-width` sui paragrafi di testo lungo**: `.pvo-intro-p`, `.pvo-chart-sub`, `.pvo-chart-wrap` NON devono avere `max-width` hardcoded. `ppn-intro` del codice_intro occupa tutta la content area WP; vincolare i paragrafi del codice_testo a 720/640px li fa apparire "troncati prima". Il container WP fornisce già il constraint corretto.
- **Line-clamp/ellipsis sui paragrafi lunghi**: override `line-clamp:none; overflow:visible; white-space:normal` solo su classi `.pvo-intro-p` e `.pvo-chart-sub`, mai `*` globale (romperebbe carousel testimonial, tabelle `nowrap`, provider logo ellipsis).
- **Scenario-switcher grafico — button + JS, mai radio + label**: il pattern CSS-only `<input type="radio"> + <label>` causa `scrollIntoView` sul radio nascosto → pagina salta sopra all'H2 ad ogni click. L'assemble-page deve emettere `<button type="button" data-sc="...">` + JS handler in `setTimeout(...,300)` che toggla `data-sc` sul wrap + `.is-active` sui button. CSS usa `[data-sc="calm"] .pvo-chart-fc-calm{display:inline}`. Vedi Block 05 in `SPEC.md`.
- **Chart layout — button prima, base state iniziale, full-width desktop**: l'ordine nel DOM è `h3 → sub → label "Cosa ti aspetti" → button grid → chart-card → note`. Default `data-sc=""` e nessun button con `.is-active` → stato base (storico visibile, forecast nascosto). Chart-card no `max-width` su desktop. Su mobile comportamento invariato rispetto al base design.
- **Mobile podium custom (< 768px)**: `ppn-podium` stock stacca le card in colonna verticale e i badge overlay absolute si pigiano sulla prima. Soluzione che l'`assemble-page` deve emettere nel blocco 01: sibling `.pvo-podio-mobile` con lo stesso set di dati, CSS media query hide/show, layout CVA full-width top + Magis/Engie flex 50/50 bottom, badge inside con inline styles. Data MUST mirror esattamente il JSON `podium-items` del desktop (partner/non-partner, loghi, titoli, prezzi, CTA sull'highlighted). Quando la skill sarà implementata, leggere `data/{commodity}.json § podio` **una volta sola** e renderizzare sia il ppn-podium desktop sia il markup mobile custom dallo stesso sorgente.
- **Tabella (Block 03) — header uniforme, no bordi interni**: banner + th stesso viola (`var(--pvo-primary)` — non `--pvo-primary-700` sui th). Niente `border` sulle th (righe bianche verticali che spezzano il blocco header). Font-size th 17px, `text-align:center` su tutte le colonne inclusa "Offerta".
- Il **blocco 01** è un macro-blocco: contiene intro + ARERA + podium + accordion + CTA. Non è templatizzabile con un simple placeholder replace — serve logica JSON → podium-items attribute escaping (`&quot;`).
- **Spacing intro compatto**: il blocco 01 usa margini aggressivi per evitare whitespace morto tra intro/ARERA/podium/accordion. Valori validati 2026-04-15: `ppn-intro {margin:0 0 4px}`, `.pvo-intro-arera {margin:4px 0 10px}`, `.pvo-podio-outer {margin-top:-14px}`, accordion wrapper `margin-top:4px; margin-bottom:12px`. Non allargare senza testing visivo su WP.
- **Shadow DOM closed su `ppn-*` stock**: `<ppn-podium>` (e simili) non è penetrabile da CSS o JS dall'esterno. I badge partner/non-partner NON sono iniettati dentro il componente — sono un overlay **sibling** con **inline styles** (flex row, `position:absolute`, `z-index:9999`). La skill assemble-page deve preservare la struttura inline esattamente com'è nel component file — niente refactoring a classi CSS, rompe il render.
- **Inline styles > `<style>` block per positioning in WP**: qualunque `position`, `z-index`, `display:flex/grid` deve restare inline nel markup. La skill non deve spostare positioning nel `<style>` block anche se "sembra più pulito" — si rompe silenziosamente.
- **Loghi grandi = cambiare URL, non CSS transform**: per loghi più grandi dentro `ppn-podium`, sostituire direttamente l'URL nel JSON `podium-items`. Nessun CSS scale da fuori funziona.
- Il contenuto del blocco 09 (card fornitori) non è in `components/` ma in `../../generali/provider-carousel/` — serve logica di inlining.
- Sentiment/commenti (blocchi 06-07) dipendono da output di `work/seo/sentiment-energia/` che potrebbe non essere fresco → la skill deve fallire fast se i file non esistono.
- WP non accetta `<!DOCTYPE>`, `<html>`, `<head>` → il preview full `pages/{commodity}.html` è solo locale, quelli incollati in WP sono `_intro.html` e `_testo.html`.
- Blocco 02 non esiste più come file standalone (merged in 01). Il loop di build deve saltare il 02.
- **QA gate inline style < 500 char**: i badge inline del blocco 01 sono ~450 char — sotto soglia. Nuovi blocchi devono rispettare lo stesso budget.

## Runtime Rules (max 8)

1. Input obbligatori: `commodity` (string). Opzionale: `--skip-audit`, `--ux-review` (invoca ui-ux-pro-max su output).
2. Leggere `data/{commodity}.json`. Se mancante → STOP con errore.
3. Validare che tutti i blocchi dati siano presenti: `podio` (3 items), `accordion`, `tabella`, `cluster` (6×3), `fisso_variabile`, `orari`, `fornitori`, `faq`. Sentiment/commenti letti da `work/seo/sentiment-energia/insights/`.
4. Per ogni blocco, leggere `components/NN_*.html` e sostituire i placeholder con i valori da JSON. Il blocco 09 inlinea anche `../../generali/provider-carousel/`. Per il blocco 01, encodare i quotes del podium-items JSON come `&quot;`.
5. **Blocco 01 → `pages/{commodity}_intro.html`** (frammento WP-safe, va in campo `codice_intro`)
6. Concatenare blocchi 03-10 → `pages/{commodity}_testo.html` (frammento WP-safe, va in campo `codice_testo`). Nessun 02 (gap intenzionale).
7. Produrre `pages/{commodity}.html` = preview full (con `<!DOCTYPE>`, `<head>`, `work/seo/design-system/design_tokens.css` linkato) per smoke test locale
8. Eseguire QA gates binari di `../../SPEC.md` + validazione design system (palette, spacing, radius, font, icone). Se `--skip-audit` non passato, invocare `ppn-ux-reviewer` sul preview full. Se `--ux-review` passato, invocare `ui-ux-pro-max` per review aperta.

## Input

- `commodity`: `luce` | `gas` | `fibra` | `mobile` | `acqua`
- `data/{commodity}.json` (letto da filesystem)
- `components/*.html` (letti da filesystem)
- `work/seo/sentiment-energia/insights/{commodity}*` (per blocchi 6-7)
- `../../generali/provider-carousel/` (inlineato nel blocco 09)
- `work/seo/design-system/design_tokens.css` (linkato nel preview full)

## Dipendenze skill

- **`ppn-ux-reviewer`**: audit automatico post-build (default on)
- **`ui-ux-pro-max`** (`personal/skills/ui-ux-pro-max/`): review UX opzionale via flag `--ux-review`. Serve come consulenza, non blocca il build.

## Workflow (da implementare)

```
1. parse args → commodity
2. load data/{commodity}.json
3. validate JSON schema (vedi SPEC.md per contratto per blocco)
4. render block 01 (intro merged):
     read components/01_intro.html
     build podium-items JSON from data.podio (HTML-encode quotes as &quot;)
     inject podium-items attribute + accordion data + placeholders
     → intro_buffer
5. for block in [03, 04, 05, 06, 07, 08, 09, 10]:
     read components/NN_*.html
     render(template, data[block])
     append to testo_buffer
6. write pages/{commodity}_intro.html  ← intro_buffer
7. write pages/{commodity}_testo.html  ← testo_buffer
8. write pages/{commodity}.html        ← preview full (intro + testo + <head>)
9. run QA gates → if fail, stdout the list of failures
```

## Output Contract

File prodotti:
- `pages/{commodity}_intro.html` (frammento, WP-safe, → campo `codice_intro`)
- `pages/{commodity}_testo.html` (frammento, WP-safe, → campo `codice_testo`)
- `pages/{commodity}.html` (preview full, solo locale)

Exit code `0` se tutto ok, `1` se validazione dati fallisce, `2` se componente mancante.

## Test Prompt

1. `python3 assemble.py --commodity luce` con dati completi → 3 file prodotti, QA tutti verdi
2. `python3 assemble.py --commodity gas` con `podio` mancante nel JSON → exit 1, errore chiaro
3. Modificare solo `components/01_intro.html` e rilanciare → `pages/luce.html` cambia solo nella sezione intro, gli altri blocchi sono byte-identici a prima
4. Lanciare su tutte e 5 le commodity → 15 file HTML prodotti, nessuna collisione CSS tra pagine (classi `.pvo-*`)
5. Paste `pages/luce_intro.html` in WP `codice_intro` → render visivo: 3 card podium, CVA al centro highlighted con phone CTA, badge viola partner su Magis+Engie, badge viola outline non-partner su CVA, accordion sotto il podium, 2 CTA block con phone number
