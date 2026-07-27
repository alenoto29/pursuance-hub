# Design: update-comparator-v2

## Context

`comparator.html` (1472 righe, bundle Gutenberg autocontenuto, DATA JSON iniettato da `build_bundle.py`, zero fetch runtime, zero `$`) è funzionante ma pre-review. Le 12 modifiche sono state lockate via grill 2026-07-10. Due destinazioni finali: pagina live `/luce-gas/compara/simulatore-bolletta-luce-gas/` (variante lead telefono) + pagina test con funnel conversion-harness (variante switch). Il contenuto testuale live della pagina simulatore esiste già in `codice_testo.html` (sezioni «Mercato libero…» → CTA finale).

## Goals / Non-Goals

**Goals:**
- Chiudere i 12 punti review + cleanup O&R + fix CSS in un solo giro di build.
- Due bundle da un'unica sorgente (no divergenza tra variante lead e variante switch-funnel).
- Deliverable `intro`/`testo` pronti da incollare in WP.

**Non-Goals:**
- Aggancio Salesforce reale (stub only, «chi di dovere collegherà»).
- Refresh dati offerte/snapshot ARERA (si lavora sul dataset esistente; refresh è operazione separata).
- Modifiche a `codice_testo.html` originale o alla pagina check-up esistente.

## Decisions

**D1 — Intake: campo diretto default, stima via toggle.** Rimuovere le 2 radio `cmp-consumo-mode`; campo consumo sempre visibile; sotto, link secondario «Non lo so, aiutami a stimarlo» che apre il pannello stima e nasconde il campo diretto (link diventa «Lo so, lo inserisco io» per tornare). Stato in variabile JS, non radio nascoste — meno markup, validazione più semplice. Alternativa scartata: radio preselezionata «Lo so» (resta un click di troppo e gerarchia visiva pari).

**D2 — Radar scoring xoy-anchored (build-side).** In `build_comparator_data.py`: se il provider ha valori in `curated/radar_scores.json` → usarli as-is (fonte: pagine x-or-y). Altrimenti: derivare il raw score attuale ma riscalarlo linearmente sull'intervallo dei valori curati (min–max xoy), cap duro a 92. Nessun valore in output può essere 100 (assert nel build). Alternativa scartata: fix runtime in JS (curerebbe il sintomo, il bundle continuerebbe a trasportare dati falsi).

**D3 — Radar UI: due card stile x-or-y.** Sostituire il singolo SVG a poligoni sovrapposti con 2 card (header colore brand + nome fornitore, pentagono singolo, score sui vertici). Grid `1fr 1fr` a tutte le larghezze (SVG scala via viewBox). Select «Confronta con» invariato, pilota la seconda card. Geometria pentagono riusata da quella esistente (già copiata da xoy).

**D4 — Condizioni offerte partner: file curato, no fetch runtime.** Nuovo `curated/partner_terms.json`: condizioni raccolte one-shot dai siti fornitore (Engie/Iren/Magis) per le 8 offerte scoperte, con `source_url` + data raccolta + flag `generic` quando sono condizioni tipo del fornitore e non della singola offerta. Il build le merge nei terms; il render mostra nota «condizioni tipo del fornitore» quando `generic`. Vincolo zero-fetch-runtime intatto. Se un'offerta resta senza nulla, il messaggio attuale rimane.

**D5 — Pill Confronta mobile.** Sotto 768px la comparebar sticky attuale è nascosta; al suo posto pill `position:fixed`, bottom offset via CSS var `--cmp-pill-offset` (default ~72px, sopra la CTA sticky di prodotto la cui altezza non controlliamo — var regolabile in testa al CSS senza rebuild). Appare con ≥1 selezione, sparisce a 0; con ≥2 apre il confronto. Desktop invariato.

**D6 — Confronto mobile: card impilate.** `renderCompare()` genera entrambi i layout (tabella + card impilate per offerta con le stesse righe label/valore); CSS media query mostra l'uno o l'altro. Niente listener resize/matchMedia. Troncamento testi garanzia: clamp a ~120 caratteri con ellissi in tabella e card (testo completo resta nel tab Condizioni).

**D7 — Due bundle da una sorgente.** `build_bundle.py` accetta flag/loop varianti: `comparator.html` (further = tel + fatti richiamare, attuale) e `comparator-switch.html` (further = bottone «Prosegui con questa offerta» → form conversion-harness anagrafica+IBAN inline, submit stub console/dataLayer per Salesforce). Il form viene portato dallo switch-funnel (`work/seo/conversion-harness/landing/switch-funnel.html`), riscritto con prefissi `cmp-` per evitare collisioni. Alternativa scartata: copia manuale del file (divergenza garantita al primo fix).

**D8 — Deliverable intro/testo.** Due nuovi file: `deliverable-intro.html` = `<p>` descrizione 2 righe + comparatore intero senza `<h1>`/`cmp-sub` (variante headless del bundle, flag build condiviso con D7); `deliverable-testo.html` = H2 «Cosa rende unico il comparatore di Papernest» + paragrafo show-your-work (confronto in-page, rating da commenti raccolti da noi, pentagoni fornitore — tono non cocky, target E-E-A-T) + sezioni esistenti di `codice_testo.html` da «Mercato libero e mercato tutelato: cosa cambia nel 2026» alla CTA finale, col JS residuo necessario (mappa, torta) e senza il JS del quiz. Verificare drift contro pagina live prima del taglio.

**D9 — Wording O&R.** Le 3 note visibili sostituiscono «metodologia O&R» con «stima papernest sui componenti regolati». Grep finale nel bundle: zero occorrenze `O&R`/`Ops`.

## Risks / Trade-offs

- [Altezza CTA prodotto ignota/variabile] → offset pill in CSS var documentata in testa al file; si tara in pagina test.
- [Condizioni fornitore raccolte a mano invecchiano] → `source_url` + `collected_at` nel JSON curato; nota «condizioni tipo» scarica la responsabilità sulla scheda ufficiale linkata.
- [Riscalatura radar può produrre ordinamenti controintuitivi tra curati e derivati] → eyeball test su tutti i 24 provider prima del lock; assert build: nessun 100.
- [Form switch-funnel dentro bundle comparatore: collisioni classi/ID] → prefisso `cmp-` su tutto il form importato; mai le classi `.ckq-` originali.
- [Drift `codice_testo.html` vs pagina live] → fetch della pagina live in fase di implementazione, diff, si parte dal contenuto live.
- [Due bundle = doppio QA] → landing-validator su entrambi; le varianti condividono il 95% via build.

## Migration Plan

1. Build + QA locale entrambe le varianti (preview browser, mobile 375px).
2. Pagina test A (lead) e pagina test B (switch-funnel) su WP — incollaggio manuale Alessandro.
3. Cutover pagina live simulatore: `intro` + `testo` deliverable — dopo validazione test.
4. Rollback: la pagina live attuale resta intatta finché il cutover non è approvato; i vecchi file non vengono toccati.

## Open Questions

- Testo esatto `<p>` intro e paragrafo show-your-work: draft in implementazione, review Alessandro (+ italian-proofreader pre-publish).
- Quali step esatti del form switch-funnel entrano nella variante B (da anagrafica in poi, come da change precedente — confermare sul file harness in implementazione).
