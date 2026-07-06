# SPEC — tool-storico (Simulatore Risparmio Storico)

## Intent

Tool interattivo embeddabile in pagine WordPress verticali Papernest (es. "offerte luce prezzo fisso"). Permette all'utente di rispondere alla domanda: **"Se avessi sottoscritto la migliore offerta fissa a {mese}, quanto avrei risparmiato rispetto al mercato libero di oggi, sul mio consumo annuo?"**

- **Obiettivo**: leva emotiva ("peccato non averlo fatto prima") → push verso CTA "vedi offerte fisse oggi"
- **Successo v1**: tool single-file pronto per incolla in WP, design coerente con Papernest, formula corretta, dati fittizi realistici, UX mobile-first OK
- **Scope v1**: solo luce. Gas in v2 clonando.

## Inputs

| Input | Tipo | Default | Range | Fonte |
|---|---|---|---|---|
| mese | dropdown `<select>` | `2024-01` (Gennaio 2024) | 28 mesi: gen 2024 → apr 2026 | `data/luce_storico.json` |
| consumo_annuo | slider `<input type=range>` | 2700 kWh/anno | 1500 → 5000, step 100 | user input |

## Outputs

Card risultato con:
- **Risparmio annuo stimato**: numero prominente `€ 91,80 / anno` (animato su change)
- **Dettaglio offerta**: "Con *Luce Fissa 12M* di *Fornitore A* a *€0,2510/kWh*"
- **Confronto**: "Contro il mercato libero medio di quel mese (*€0,2850/kWh*)"
- **CTA**: "Vedi le offerte fisse attuali →" (link placeholder `#` in v1)

## Formula risparmio

```
best_fisso       = data.months[mese_scelto].best_fisso_kwh
mercato_medio    = data.months[mese_scelto].mercato_libero_medio_kwh
consumo          = slider.value (kWh/anno)

risparmio_annuo  = max(0, (mercato_medio - best_fisso) * consumo)
```

**Narrative v1**: confronto **puntuale sullo stesso mese** — "a gennaio 2024, il migliore fisso era €0,2510/kWh mentre il mercato libero medio era €0,2850/kWh. Sul tuo consumo annuo avresti risparmiato €X". La formula cumulativa "quanto totalmente avresti risparmiato dal mese scelto a oggi" è v2 (richiede serie storica ARERA reale + somma delle differenze mese-per-mese).

Se `risparmio_annuo ≤ 0` → mostrare "Nessun risparmio stimato per questo mese" (no numero negativo).

## Data contract (`data/luce_storico.json`)

```json
{
  "commodity": "luce",
  "unit_consumo": "kWh/anno",
  "unit_prezzo": "€/kWh",
  "source": "FAKE_DATA_v1 — sostituire con snapshot ARERA aggregati",
  "generated_at": "2026-04-13",
  "months": [
    {
      "month": "2024-01",
      "label_it": "Gennaio 2024",
      "best_fisso_kwh": 0.2510,
      "provider_migliore": "Fornitore A",
      "nome_offerta": "Luce Fissa 12M",
      "mercato_libero_medio_kwh": 0.2850
    }
  ]
}
```

Validazione al load: se `months` è vuoto/malformato → mostrare fallback UI + errore in console.

## Gotchas

- **WordPress Flavor**: JS deve stare in `setTimeout(function(){try{...}catch(e){}}, 300)` — qualsiasi errore JS blocca l'intero script block.
- **No inline handlers**: solo `addEventListener`. WP può strippare `onclick`/`onchange`.
- **Classi prefissate**: usare `.tk-storico-*` per evitare collisioni con altri blocchi WP (`.ppn-deal`, `.ckq-*`, ecc.).
- **JSON embedded, non fetch**: il file `data/luce_storico.json` non è accessibile via `fetch()` da WP (cross-origin + path relativo rotti). Il dato va inlinato come `<script type="application/json" id="tk-storico-data">...</script>` dentro lo stesso file, e parsato via `JSON.parse(document.getElementById('tk-storico-data').textContent)`.
- **Formattazione italiano**: numeri con virgola decimale e punto migliaia (`€ 1.248,50` non `$1,248.50`). Usare `toLocaleString('it-IT', {minimumFractionDigits:2, maximumFractionDigits:2})`.
- **Label dropdown**: mesi in italiano capitalizzato ("Gennaio 2024") — precalcolati nel JSON come `label_it`, non calcolati da JS (evita mismatch locale).
- **Slider touch**: thumb ≥ 22×22px per touch target sufficiente (min 44×44 hit area via padding).
- **H2/headline**: font-weight 700 (mai 800 — memory `feedback_h2_font_weight.md`).
- **Risparmio negativo**: se per qualche motivo `best_fisso > mercato_attuale`, mostrare "Nessun risparmio stimato" invece di `€-50`.
- **Dati fittizi visibili**: aggiungere piccolo disclaimer "*Valori a scopo illustrativo*" sotto la card risultato finché non alimentato da ARERA reale.

## Runtime Rules

1. Leggere sempre questo SPEC prima di modificare `index.html`
2. Qualsiasi cambio formula → aggiornare sezione "Formula risparmio" qui + commento JS
3. Qualsiasi cambio data contract → aggiornare schema JSON + validazione load
4. Mai rimuovere il disclaimer "*Valori a scopo illustrativo*" finché `source` nel JSON è `FAKE_DATA_v1`
5. Design tokens obbligatori da [work/seo/landing-risparmio/design-system/design_tokens.css](../../../landing-risparmio/design-system/design_tokens.css) — NO valori CSS hardcoded per palette/spacing
6. **Heading level**: il titolo del tool è `<h3 class="tk-storico-h2">` di default (la classe mantiene lo stile grande). Se la pagina verticale ospitante ha bisogno di un H2, cambiare il tag in `<h2>` mantenendo la classe — il CSS supporta entrambi. Non introdurre mai un H1 dentro il tool (quello è della pagina WP)
7. Quando arriveranno i dati ARERA reali (v2): aggiornare il testo del disclaimer in "*Fonte: elaborazione Papernest su dati ARERA, aggiornati mensilmente*"

## Test Prompt (regression)

**Test funzionali**:
- [ ] Dropdown mostra 28 mesi formattati italiano ("Gennaio 2024" → "Aprile 2026")
- [ ] Slider default 2700 kWh, range 1500-5000, step 100
- [ ] Cambiando mese → risparmio si aggiorna + offerta/provider cambiano
- [ ] Cambiando slider → risparmio si aggiorna (no altro)
- [ ] Apr 2026 selezionato (ultimo mese) → risparmio ≈ 0 (confronto con se stesso)
- [ ] Gen 2024 + consumo 5000 → risparmio max del tool, valore plausibile (€400-500/anno)
- [ ] Mobile 340px: layout non rompe, slider usabile al tocco, typography leggibile

**Test degeneri**:
- [ ] JSON con 1 solo mese → dropdown mostra solo quello, no crash
- [ ] JSON malformato → fallback UI + errore console (no white screen)
- [ ] `best_fisso_kwh > mercato_libero_medio_kwh` → "Nessun risparmio stimato"
- [ ] `months` array vuoto → "Dati non disponibili" (no crash)

**Copia-incolla WP test**:
- [ ] Incollare `index.html` in campo `codice_testo` di una pagina WP test → verifica che non rompa altri blocchi (`ppn-deal`, `ppn-cta`, quiz `.ckq-*`) presenti nella stessa pagina

## Input
- `data/luce_storico.json` (v1: fake)

## Workflow
1. Leggi SPEC.md (questo file)
2. Verifica `data/luce_storico.json` esista e sia valido
3. Modifica `index.html` con Edit tool
4. Smoke test in browser
5. Pre-publish: invocare `ppn-ux-reviewer` su `index.html`

## Output
- `index.html` pronto per copia-incolla in WP `codice_testo`

## QA Gates

- [ ] Classi CSS tutte prefissate `.tk-storico-*`
- [ ] Zero handler inline (`onclick`, `onchange`, `oninput`)
- [ ] JS wrappato in `setTimeout + try/catch`
- [ ] Design tokens Papernest usati (purple 500, teal 500, stone 100/200, navy, Avenir)
- [ ] H2 font-weight 700 (non 800)
- [ ] Formato numeri italiano (virgola decimale)
- [ ] Disclaimer "*Valori a scopo illustrativo*" presente
- [ ] Slider thumb ≥ 22px
- [ ] Dropdown con label visibile sopra
- [ ] Risparmio negativo gestito come "Nessun risparmio"
- [ ] Fallback UI per JSON malformato
- [ ] Mobile 340px: layout integro

---

v1.0 (2026-04-13) — Prima versione, solo luce, dati fittizi hand-crafted, formula semplificata vs mercato attuale.
