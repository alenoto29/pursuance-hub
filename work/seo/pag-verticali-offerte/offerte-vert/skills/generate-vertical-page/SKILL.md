---
name: generate-vertical-page
description: "Pipeline end-to-end per generare una pagina verticale offerte papernest (luce/gas/luce-gas × fisso/variabile) a partire da input JSON (podio + tabella + cluster + fornitori). Produce codice_intro + codice_testo + metadata + audit. v0.6 2026-04-23: URL injection rules (`references/url-injection-rules.md`) pool body-core vs FAQ-pool per commodity, body≠FAQ topic split, max 1 link per FAQ answer, whitelist URL da `work/seo/internal-linking-database.md`. v0.5: intro link bold non-underlined, date shortcode `$IT_today_date$`, table banner+th slim, clusters desktop-closed/mobile-first-open + desc gas-specific non-overlap con luce, fornitori ordine partner-first Eni+Iren+Engie con Eni open, H2 §05 'Conviene di più un prezzo fisso o variabile?', simulatore shortcode sotto H3 'Come si calcola'. Trigger: 'genera pagina verticale', 'crea pagina offerte {commodity}', 'offerte-vert build {commodity}-{tariffa}'"
---

# generate-vertical-page

## Intent

- **Obiettivo**: da input JSON (podio 3 + tabella 12 + cluster 6×3 + fornitori) produrre 4 file per una pagina verticale offerte: `codice_intro.html` (blocco 01 WP), `codice_testo.html` (blocchi 03-09 WP), `metadata.json` (H1/title/meta/slug/schema JSON-LD incl. FAQPage) e `audit.md` (report page-checker).
- **Ottimizza per**: (a) italiano eccellente umanizzato — pass italian-proofreader + anti-AI ban list, (b) accuratezza fattuale — tutti i dati visibili (prezzi, numeri, claim) derivano da input utente, mai generati; (c) freshness cross-page — 5 pagine stesso template ma testi varianti (copy library) + internal linking non sovrapposto (no-overlap cross-page); (d) WordPress compat — componenti stock ppn-* + gotchas wpautop/shadow DOM già validati sulla pagina luce-fisso.
- **Sacrifica**: velocità one-shot (pipeline 5 step bloccanti con gate umano per wording) e varietà visiva (template fisso — differenziazione sta nei dati, non nel layout).
- **Successo**: file build superano QA gates automatici (page-checker: 0 critici, ≤2 medi, Gulpease 55-70, score italiano ≥4/5, ≥10 internal link pertinenti) e user accetta wording dopo review.
- **Fallimento**: inventare prezzi/numeri/offerte non presenti in input; produrre 2 pagine con blocco 05/08/10 testo identico (cannibalizzazione); superare pass AI detection < 20 su page_avg_ai; rompere WP con blank lines in `<style>`/`<script>`.

## Commodity × Tariffa matrix (5 pagine totali)

| # | Commodity | Tariffa | URL finale | Blocchi codice_testo |
|---|---|---|---|---|
| 1 | luce | fisso | `/luce-gas/compara/offerte-luce/prezzo-fisso/` | 03, 04, 05, 06, 07, 08, 09, 10 |
| 2 | luce | variabile | `/luce-gas/compara/offerte-luce/prezzo-variabile/` | 03, 04, 05, 06, 07, 08, 09, 10 |
| 3 | gas | fisso | `/luce-gas/compara/offerte-gas/prezzo-fisso/` | 03, 04, 05, 06, 07, 09, 10 (no 08) |
| 4 | gas | variabile | `/luce-gas/compara/offerte-gas/prezzo-variabile/` | 03, 04, 05, 06, 07, 09, 10 (no 08) |
| 5 | luce-gas (dual) | fisso | `/luce-gas/compara/offerte-luce-gas/prezzo-fisso/` | 03, 04, 05, 06, 07, 08, 09, 10 |

## Filosofia — fotocopia fedele della pagina live + refinements v0.3

Il template `pages/luce_testo.html` è **gold standard visuale** (pagina live luce-fisso). La skill produce **fotocopia adattata** con le evoluzioni v0.3 (2026-04-21):

- **Block 04 cluster → accordion-per-card**: le 6 card cluster diventano accordion indipendenti (head clickable con icon+H3+arrow, body hidden con desc+3 offerte). **Desktop: tutte chiuse di default**. **Mobile (<600px): solo la prima aperta** (via JS `matchMedia('(max-width:600px)')`, set `data-open=true` + `aria-expanded=true` + rimuove `hidden` dal body). Multi-open ammesso via click. Classi `.pvo-cluster-card[data-open]`, `.pvo-cluster-head`, `.pvo-cluster-body[hidden]`, `.pvo-cluster-arrow`. JS handler in script globale.
- **Cluster descrizioni gas-specific**: evitare match >75% con le desc della pagina luce omologa (stessa tariffa). Ogni `descrizione_breve` deve citare elementi gas (Smc/anno, quota fissa €/anno, riscaldamento autonomo, PSV, compensazione CO₂ via crediti Gold Standard/VCS) invece di formulazioni generiche. Check: se la desc gas funziona identica su pagina luce, riscriverla.
- **H2 §05 wording**: "Conviene di più un prezzo fisso o variabile?" (sostituisce il vecchio "Prezzo fisso o variabile: quale conviene oggi per la {commodity}?"). H3 chart card interno: "Gli scenari per i prossimi mesi".
- **Block 05 semplificato** — **NON più preservato byte-identico**. Struttura ridotta: H2 "Prezzo fisso o variabile..." + 1 paragrafo intro + 2 tabelle `pvo-compare-wrap` fisso/variabile + **nuova H2** "Come si calcola il prezzo {tariffa} in bolletta" + paragrafo breakdown bolletta. Rimossi: 5 H3 sotto-sezioni + SVG chart scenari (calm/escalation/volatile). CSS `.pvo-chart-*` e JS chart handler restano (dead code safe, no side effect).
- **Accordion fornitori** ("Le principali offerte dei fornitori a prezzo {tariffa}") tra Block 04 e Block 05. 1 item per fornitore unique con toggle indipendente. Pricing format: `PUN + X €/kWh [ · quota Y €/mese]` per variabile (trasparente) o `€ XX,XX/mese` per fisso. **Ordine obbligatorio: partner per primi (Eni, Iren, Engie, Magis, Illumia), poi non-partner**. Primo item (Eni) ha attributo `open` di default sul `<details>` (il resto chiuso). Intro paragraph: "Abbiamo analizzato oltre 20 fornitori e le loro offerte... Papernest reputa più interessanti ad {mese} {anno}." (niente "cinque fornitori del mercato libero").
- **Simulatore shortcode** `$IT_NRJ0_simulatore_bolletta_fullwidth$` iniettato **sotto la H3 "Come si calcola il prezzo {tariffa} in bolletta"** (dentro `.pvo-testo`, dopo il `</p>` del paragrafo breakdown bolletta, prima del comment Block 06 sentiment). Riga singola, no wrapper. **NON più dopo Block 08** (posizione cambiata v0.5 — il CTA simulatore ha più senso narrativo dopo la spiegazione formula bolletta).
- **Block 09 carousel**: placeholder testuali colorati (span con bg hex brand + codice 3-4 lettere) invece di `<img>` loghi. `<p class="pvo-provider-heading">` invece di H2 sopra il carousel. Marquee CSS infinite scroll (10 original + 10 `aria-hidden` duplicate).
- **Block 10 FAQ**: H2 + 7×(H3+P), plain, no accordion. Metadata.json contiene FAQ strutturate per schema JSON-LD.
- **Block 03/06/07/08**: swap dati + rewrites tariffa su H2/heading, struttura identica.

### Ordine finale (2026-04-23 v0.5)

1. H2 "Le migliori offerte {tariffe} per il {commodity}" (Block 03 tabella, banner "Le migliori offerte {commodity} prezzo {tariffa}", th "Nome offerta / Nome Fornitore / Stima mensile")
2. H2 "Le migliori offerte su misura per te" (Block 04 cluster accordion 6×3, desc gas-specific)
3. H2 "Le principali offerte dei fornitori a prezzo {tariffa}" (fornitori accordion, partner-first, Eni open)
4. H2 "Conviene di più un prezzo fisso o variabile?" (Block 05 semplificato + 2 tabelle compare + H3 chart "Gli scenari per i prossimi mesi")
5. H3 "Come si calcola il prezzo {tariffa} in bolletta" (+ p breakdown formula) + `$IT_NRJ0_simulatore_bolletta_fullwidth$` shortcode
6. H2 "Cosa pensano davvero gli utenti del prezzo {tariffa}" (Block 06 sentiment donut + themes)
7. H2 "Commenti reali da Reddit e YouTube" (Block 07 carousel testimonial)
8. H2 "Offerte {commodity} {tariffa}: monoraria, bioraria, multioraria" (Block 08, skip per gas)
9. `<p class="pvo-provider-heading">` "I principali fornitori di energia in Italia" (Block 09 carousel marquee, **NO H2**)
10. FAQ in `metadata.json` (7 Q/A 4+3). **Banlist wording**: niente "quale conviene nel 2026?" (stantio e generico). Preferire formulazioni specifiche commodity+tariffa.

## Dipendenze

- **Template offerte-vert**: `work/seo/pag-verticali-offerte/offerte-vert/components/` (HTML blocchi) + `SPEC.md` (contratto) + `pages/luce_testo.html` (reference build validato).
- **Sentiment**: `work/seo/sentiment-energia/insights/` (riusato cross-commodity stessa tariffa — vedi `references/sentiment-mapping.md`).
- **Internal linking DB**: `work/seo/skills/internal-linking/query.py` (API: `suggest_links`, `get_anchors`, `url_exists`). NON leggere `work/seo/internal-linking-database.md` direttamente.
- **SEO frame**: chiamata in-pipeline a `work/seo/skills/seo-audit/` per H1/title/meta e heading tree (1 audit per combo commodity+tariffa).
- **QA gates**: `work/seo/team-kit/skills/italian-proofreader/` + `work/seo/team-kit/skills/page-checker/` (5 pilastri).
- **Design system**: `work/seo/design-system/CLAUDE.md` (gate HTML/CSS obbligatorio).

## Gotchas

1. **Input data hardcoded è errore**: nessun prezzo, numero, fornitore, claim va generato dalla skill. Tutto viene da `input.json`. Se un campo manca → `validate_input.py` fallisce, pipeline stop. Non improvvisare mai.
2. **Sentiment cross-commodity stessa tariffa**: luce-fisso ↔ gas-fisso usano stessi commenti/donut/verbatim; luce-variabile ↔ gas-variabile idem. Variabile è **complementare** a fisso (angle opposto: hedging al rialzo vs. cogliere ribassi). Vedi `references/sentiment-mapping.md`. Mai re-scrapare.
3. **wpautop trap (critico)**: zero righe vuote dentro `<style>` e `<script>`. Lo script `run_gates.py` esegue check awk obbligatorio post-build. Se trova blank line → fail. Root cause documentato in `offerte-vert/CLAUDE.md § Lezioni apprese`.
4. **Cluster titoli fissi, desc variabili per commodity**: i 6 titoli restano cross-commodity; le **descrizioni_breve** devono invece essere gas-specific (Smc, PSV, CO₂ certificata) o luce-specific (kWh, PUN, biorarie). **Check anti-overlap**: se la desc gas match >75% con la desc luce omologa, riscriverla. Esempio gas `consumo_alto` → "€/Smc competitivo per riscaldamento autonomo oltre 1.200 Smc/anno" (NON "consumo alto di energia"). Titolo diverso dall'elenco fisso → fail.
5. **Anti-overlap blocchi 05/08**: 5 pagine stesso template rischiano testo identico. Skill usa `references/copy-library.md` (≥3 varianti per blocco per commodity+tariffa) e **rotazione deterministica**: hash(commodity+tariffa) → indice variante. Stessa combo → stessa variante (idempotente). Diverse combo → varianti diverse.
6. **Anti-AI wording**: ban list `references/anti-ai-banlist.md` contiene filler che avvelenano page_avg_ai del page-checker. Esempi: "nel mondo di oggi", "strumento utile", "guida completa", "soluzione efficace", "scegliere con consapevolezza", "esplora le migliori opzioni", "senza promesse vaghe", "con i numeri alla mano", "pensate davvero per quel caso", "nessuna testimonianza costruita", "solo voci di utenti verificati", "così puoi giudicare se il prezzo bloccato è davvero un buon affare", "cosa sentono, ma cosa li convince". **Em-dash ` — `** nel body: vietato (eccezioni: verbatim quote attribution `— Reddit/YouTube` OK, header comment banner OK). Sostituire con virgole o parentesi. Pre-check regex prima del gate.
7. **Link internal no-overlap cross-page**: ogni pagina usa ≥10 internal link ma **subset diverso** dalle altre 4. Lo script `pick_internal_links.py` mantiene `state/links_used.json` (per pagina) + pool globale per commodity. Evita che luce-fisso e luce-variabile si linkino le stesse 10 URL.
   - **Fonte autorevole URL**: `work/seo/skills/internal-linking/query.py` → `url_exists(url)` per validare, `suggest_links(source, keywords, k)` per selezionare. NON leggere `work/seo/internal-linking-database.md` direttamente. Mai inventare URL: se non presente nel DB, non linkarlo (stub `<strong>` o rimuovi l'anchor).
   - **Distribuzione**: body (codice_testo) ≥10 link ripartiti in modo che **ogni H2 section ne abbia almeno 1**, mai più di 3 per paragrafo. FAQ answers in `metadata.json` ≥5 link, **max 1 link per risposta** (gotcha #13).
   - **Anchor text**: mai URL nudo, mai "clicca qui". Anchor = concetto chiave del link (es. `<a href=".../psv/">PSV</a>`, `<a href=".../consumo-medio-gas/">consumo medio gas</a>`).
   - **Cross-page dedup**: la stessa URL può comparire in body **o** FAQ di una pagina ma non in entrambe (duplica la link equity interna).
8. **Gas no blocco 08**: gas non ha monoraria/bioraria/multioraria. Skill salta blocco 08 quando `commodity==gas`. Non provare a reinterpretarlo come "fasce consumo" o simili, buttare.
9. **Intro link style (codice_intro / `<ppn-intro>`)**: `<a>` dentro `ppn-intro` usano inline `style="color:inherit;text-decoration:none;font-weight:700"` (font papernest, grassetto, NON sottolineato). Mai colore viola `#5a52ff` + underline sul tag `<ppn-intro>` host (interferisce con il font dello stock component).
10. **Data dinamica**: badge ARERA dentro codice_intro usa costante WP `$IT_today_date$`, MAI una stringa hardcoded tipo "22 April 2026". Idem `{{ITALY_MESE_ANNO}}` viene interpolato come `$italy_mese_anno$` (costante WP).
11. **FAQ wording**: le 7 Q in `metadata.json` non devono contenere formulazioni stantie tipo "quale conviene nel 2026?". Preferire domande specifiche (es. "Conviene di più un prezzo fisso o variabile sul gas?", "Cosa succede alla scadenza dei 12 mesi di prezzo bloccato sul gas?"). Cross-commodity: niente FAQ identica tra luce/gas per la stessa tariffa.
12. **Table banner e column headers**: banner =  "Le migliori offerte {commodity} prezzo {tariffa}" (secco, no emoji 🔥, no claim tipo "scegli quella più adatta"). Th column: "Nome offerta / Nome Fornitore / Stima mensile" (parole bi-words per restare su una riga mobile).
13. **FAQ topic + URL injection**: le 7 FAQ in `metadata.json` devono coprire **topic NON citati nel body** della stessa pagina (complementarietà, non ridondanza). Esempio gas-fisso: body cita PSV/ARERA/materia gas/distributori/PLACET → FAQ coprono tutele graduali, bonus sociale gas, consumo medio Smc, conguaglio/autolettura, deposito cauzionale, FUI (fornitura ultima istanza), voltura/subentro trasloco. **Max 1 link per risposta** (pulizia grafica + focus). Ogni link ancorato a una parola chiave specifica, URL da `work/seo/skills/internal-linking/query.py` (NON dal .md direttamente). No URL duplicati tra body e FAQ della stessa pagina.
14. **URL whitelist da database**: nessuna skill inventa URL. Ogni `<a href="...">` in body o metadata va validato via `url_exists(url)` da `work/seo/skills/internal-linking/query.py`. Se non esiste nel DB: (a) cerca variante simile con `suggest_links`, (b) rimuovi l'anchor se nessun match pertinente. Lo script `pick_internal_links.py` usa il modulo condiviso invece di parsare il .md direttamente.

## Runtime Rules (max 8)

1. **Input obbligatorio**: `input.json` validato contro `schemas/input.json`. 3 podio + 12 tabella + 6×3 cluster + N fornitori + commodity + tariffa. Campo mancante = stop.
2. **Pipeline sequenziale 5 step**, checkpoint `.tmp/` tra ogni step. Fallimento → rilanciare dallo step fallito, non dall'inizio.
3. **Gate umano obbligatorio dopo step 4** (wording). User deve accettare il draft testuale prima del freeze. Skill NON pubblica autonomamente.
4. **Gate QA automatico step 5** (page-checker). Se critici>0 o medi>2 → build marcata `NEEDS_FIX`, non `READY`. User decide se forzare o iterare.
5. **Idempotenza**: stesso input.json → stesso output byte-identico. Hash input nel metadata per traceability. Rebuild senza modifiche = no-op.
6. **Zero inventi**: prezzo/numero/fornitore assente da input → NON rimpiazzare con placeholder né valore plausibile. Fail esplicito.
7. **Font-family: inherit !important** su tutto il `.pvo-testo` (regola validata in WP). Mai hardcodare `'Avenir'`.
8. **WP hygiene post-build**: awk check blank lines `<style>`/`<script>` + check inline style <500 char + check `addEventListener` (no `onclick`/`onchange`). Fail automatico.

## Test Prompt

**Test 1 — luce-variabile build completo**:
Input: `examples/luce_variabile_input.json` valido.
Atteso: 4 file in `output/luce_variabile/` (intro, testo, metadata, audit). Audit Gulpease 55-70, score IT ≥4/5, page_avg_ai <20, ≥10 link pertinenti. Testo blocco 05 variante #2 (hash luce+variabile), blocco 08 variante #2, nessuna frase dalla ban list. Sentiment donut riuso dati luce-variabile (complementare a luce-fisso).

**Test 2 — gas-fisso senza blocco 08**:
Input valido per gas-fisso.
Atteso: codice_testo contiene blocchi 03-07 + 09 (niente blocco 08 nel DOM, niente heading "Monoraria/bioraria"). Sentiment donut riuso dati luce-fisso. URL metadata = `/luce-gas/compara/offerte-gas/prezzo-fisso/`.

**Test 3 — input degenere**:
Input con `cluster[2].offerte.length == 2` (invece di 3).
Atteso: `validate_input.py` esce con code 1, messaggio chiaro, nessun file prodotto.

**Test 4 — idempotenza**:
Stesso input 2 volte → output byte-identico (diff = 0).

**Test 5 — anti-overlap cross-page**:
Build luce-fisso poi luce-variabile. Internal link list luce-variabile ha ≤30% overlap con luce-fisso. Testo blocco 05 luce-fisso ≠ luce-variabile (Levenshtein distance alta).

## Input

**Obbligatorio** (`input.json`, validato contro `schemas/input.json`):

```json
{
  "commodity": "luce" | "gas" | "luce-gas",
  "tariffa": "fisso" | "variabile",
  "pun_kwh": "0,23000",   // obbligatorio se commodity=luce + tariffa=variabile
  "psv_smc": "0,XX",       // obbligatorio se commodity=gas + tariffa=variabile
  "podio": [
    {
      "pos": 1, "fornitore": "", "logo_url": "",
      "nome_offerta": "",
      "prezzo_mese": "25,16",   // obbligatorio per tariffa=fisso, calcolato per variabile
      "f1_kwh": "0,042",          // obbligatorio per luce+variabile (può essere 0)
      "ccv_anno": "48,00",        // obbligatorio per luce+variabile
      "partner": false, "highlighted": true,
      "cta_call": { "label": "", "url": "" },
      "cta_app":  { "label": "", "url": "" }
    }
  ],
  "tabella": {
    "banner": "",
    "visibili": [ { "offerta": "", "fornitore": "", "stima_mensile": "€ XX,XX" } ],
    "accordion": [ { "offerta": "", "fornitore": "", "stima_mensile": "€ XX,XX" } ]
  },
  "cluster": [
    {
      "titolo": "Offerte green" | "Offerte prezzo bloccato" | "Offerte partita IVA" | "Offerte seconda casa" | "Offerte casa/famiglia" | "Offerte business" | "Offerte PLACET" | "Offerte consumo alto" | "Offerte digital",
      "icona": "leaf|shield|home|briefcase|zap|monitor|users|lock|building",
      "descrizione_breve": "",
      "offerte": [
        { "fornitore": "", "nome": "", "prezzo": "",
          "f1_kwh": "0,042", "ccv_anno": "48,00",
          "cta_url": "" }
      ]
    }
  ],
  "fornitori": [ { "nome": "", "logo_url": "", "url": "" } ],
  "seed_consumi": {
    "kwh_annui": 2700,       // preferred (famiglia 4 persone italiane)
    "smc_annui": 1400,       // gas
    "profilo": "famiglia 4 persone"
  }
}
```

**Formula pricing variabile** (applicata automaticamente per `tariffa=variabile`):

```
stima_mensile_eur = ((F1 + PUN/PSV) × consumo_annuo + CCV) / 12
```

Dove F1 può essere 0 (offerta solo-indice senza spread). Output inserito in `prezzo_mese` (podio), `stima_mensile` (tabella), `prezzo` (cluster).

**Conteggi esatti** (enforcement in `validate_input.py`):
- `podio.length == 3` (uno deve avere `highlighted: true`)
- `tabella.visibili.length == 7` + `tabella.accordion.length == 5` → 12 totali
- `cluster.length == 6`, ogni `cluster[i].offerte.length == 3`
- `cluster[].titolo` ∈ 6 titoli fissi (no drift)
- `fornitori.length >= 8`
- `commodity`/`tariffa` dal dominio consentito (no `commodity=="gas" && tariffa=="X"` arbitrario)

**Errore se manca**: qualsiasi campo obbligatorio o conteggio sbagliato → `validate_input.py` exit 1 con messaggio puntuale. Nessun fallback, nessun default per dati di prezzo/fornitore.

## Workflow

Pipeline 5 step, checkpoint in `.tmp/{commodity}_{tariffa}/`:

### Step 1 — validate_input

```bash
python3 scripts/validate_input.py --input input.json
```

- Check schema + conteggi (sopra).
- Check commodity/tariffa combo (`gas` → `tariffa` ∈ {fisso, variabile}; `luce-gas` → `tariffa` == `fisso` obbligatorio).
- Check URL logo_url raggiungibili (HEAD request, timeout 3s, skip se offline).
- Output: `.tmp/{c}_{t}/01_validated.json` (normalizzato, UTF-8, campi trimmed).

### Step 2 — seo_frame

Invocare skill `work/seo/skills/seo-audit/` con query:
- `offerte {commodity} prezzo {tariffa}` (es. `offerte gas prezzo variabile`)

Output dell'audit → `.tmp/{c}_{t}/02_seo.json`:
```json
{
  "h1": "Migliori offerte {commodity} a prezzo {tariffa} di {mese} {anno}",
  "title": "Offerte {commodity} prezzo {tariffa} {mese} {anno}: le migliori | papernest",
  "meta_description": "",
  "heading_tree": [ { "level": 2, "text": "" } ],
  "primary_keyword": "",
  "secondary_keywords": [],
  "faq_candidates": []
}
```

> Se `seo-audit` output è stale (>30 giorni) o mancante → flag WARNING nel metadata finale ma non bloccare pipeline.

### Step 3 — assemble

Build draft HTML dei blocchi del codice_testo da `components/` + `02_seo.json` + `01_validated.json`.

Per ogni blocco attivo secondo la matrix commodity×tariffa:
- Leggere template `components/NN_*.html`
- Sostituire placeholder: `{{H2}}`, `{{PODIO[N].*}}`, `{{TABELLA.*}}`, `{{CLUSTER[N].*}}`, `{{FORNITORI[N].*}}`, `{{ITALY_MESE_ANNO}}`, `{{IT_TODAY_DATE}}`, `{{CONSUMO_REF}}`.
- Per blocco 05 (fisso vs variabile): pick variante da `references/copy-library.md § 05-{commodity}-{tariffa}` usando hash deterministico.
- Per blocco 08 (orari): skip se `commodity == gas`; pick variante se `luce` o `luce-gas`.
- Per blocchi 06/07 (sentiment): inject dati da `sentiment-energia/insights/` secondo mapping `references/sentiment-mapping.md`.

Selezione internal link:
```bash
python3 scripts/pick_internal_links.py \
  --commodity {c} --tariffa {t} \
  --db work/seo/internal-linking-database.md \  # deprecated, ora usa query.py internamente
  --state state/links_used.json \
  --min 12 --out .tmp/{c}_{t}/03_links.json
```

Merge link selezionati nei blocchi (regex substitution di key testuali → `<a class="pvo-link" href="...">anchor</a>`, max 1 link per paragrafo).

Output: `.tmp/{c}_{t}/03_codice_intro.html` + `03_codice_testo.html` (draft).

### Step 4 — wording_guard

Pass 1: **ban list anti-AI** (`references/anti-ai-banlist.md`).
```bash
python3 scripts/check_banlist.py --in .tmp/{c}_{t}/03_codice_testo.html
```
Fail → sostituzione automatica con alternativa dalla ban list (mapping in file), re-check.

Pass 2: **italian-proofreader**.
```bash
python3 -m skill_runner italian-proofreader \
  --file .tmp/{c}_{t}/03_codice_testo.html
```
Skill legge file + produce in-place correzioni accenti/grammatica/registro `tu`.

Pass 3: **umanizzazione** — prompt LLM dedicato per variare sentence length (distribuzione Paisa-like: 27/28/25/19% S/M/L/VL), evitare monotonie connettori, mantenere registro `tu`. Output HTML finale.

**🛑 GATE UMANO**: skill stampa summary delle modifiche (diff unificato) e chiede conferma. User ha 3 opzioni:
- `accept` → prosegue step 5
- `retry` → rilanciare step 4 con seed diverso
- `manual` → user edita `.tmp/{c}_{t}/04_codice_testo.html` a mano, poi `accept`

Output: `.tmp/{c}_{t}/04_codice_intro.html` + `04_codice_testo.html` (approvato).

### Step 5 — audit_gate

```bash
python3 scripts/run_gates.py --dir .tmp/{c}_{t}/
```

Esegue:
- WP hygiene: awk blank-lines check, inline style <500, no inline handler, `setTimeout(..., 300)` wrapper presente.
- **page-checker 5 pilastri** su HTML assemblato (intro+testo uniti in preview temporaneo).
- Verdetto automatico:
  - `READY`: 0 critici, ≤2 medi, Gulpease 55-70, score IT ≥4, page_avg_ai <20, ≥10 link.
  - `NEEDS_FIX`: violazione qualsiasi gate sopra.

Output finale (solo se `READY` o user forza):
- `output/{c}_{t}/codice_intro.html`
- `output/{c}_{t}/codice_testo.html`
- `output/{c}_{t}/metadata.json`
- `output/{c}_{t}/audit.md`

## Output

**`codice_intro.html`** — blocco 01 da paste in campo WP `codice_intro`. Contenuto: `<ppn-intro>` + ARERA badge + `<ppn-podium>` + `<ppn-accordion>` + `<ppn-cta-block-double>` ×2. Vedi `offerte-vert/pages/01_intro.html` come reference validato WP.

**`codice_testo.html`** — blocchi attivi (vedi matrix) da paste in campo WP `codice_testo`. Include `<style>` local scope `.pvo-testo`, markup blocchi, `<script>` con feature registrate indipendentemente (carousel + chart scenari + accordion blocchi specifici).

**`metadata.json`**:
```json
{
  "commodity": "luce",
  "tariffa": "variabile",
  "url": "/luce-gas/compara/offerte-luce/prezzo-variabile/",
  "slug": "offerte-luce-prezzo-variabile",
  "h1": "",
  "title": "",
  "meta_description": "",
  "og_image": "",
  "faq": [
    { "domanda": "plain text", "risposta_html": "<p>...</p>" }
  ],
  "schema_jsonld": "{...@graph con Organization + WebSite + WebPage + Article + ItemList + FAQPage + BreadcrumbList...}",
  "input_hash": "sha256:...",
  "build_timestamp": "2026-04-21T...",
  "copy_variant_block_05": "v2",
  "copy_variant_block_08": "v1",
  "internal_links_used": [ "https://www.papernest.it/..." ]
}
```

FAQ: **7 Q/A totali** (4 generali cross-commodity + 3 nicchia specifiche commodity+tariffa). Formato: `domanda` plain text, `risposta_html` wrappata in `<p>` (permette markup link/strong).

**`audit.md`** — report page-checker completo (5 pilastri + verdetto + fix prioritari).

## QA Gates

| # | Check | Pass condition | Script |
|---|---|---|---|
| 1 | Input valido | Schema + conteggi esatti | `validate_input.py` |
| 2 | Commodity×tariffa combo consentita | Matrix sopra | `validate_input.py` |
| 3 | Cluster titoli = 6 fissi | Nessun drift | `validate_input.py` |
| 4 | Nessun campo dati inventato | Tutti i campi testuali visibili derivano da input | `audit_trace.py` |
| 5 | Ban list AI assente | Zero match regex | `check_banlist.py` |
| 6 | Italian-proofreader pass | Zero errori accenti/grammatica/registro | skill italian-proofreader |
| 7 | page-checker verdict | `Pubblicabile` o user force | skill page-checker |
| 8 | WP hygiene | No blank line in `<style>`/`<script>`, no inline handler, inline style <500 char | `run_gates.py` |
| 9 | Sentiment mapping rispettato | luce-fisso↔gas-fisso, luce-var↔gas-var, fonte documentata | `sentiment-mapping.md` |
| 10 | Internal link ≥10 + no-overlap cross-page | `links_used.json` overlap ≤30% con altre combo | `pick_internal_links.py` |
| 11 | Copy variant deterministica | Hash(commodity+tariffa) → indice variante in metadata | `metadata.json` |
| 12 | Idempotenza | Rebuild stesso input → output byte-identico | diff test |
| 13 | FAQ 7 Q/A (4+3) solo in metadata | Nessun blocco 10 nel codice_testo | `run_gates.py` |
| 14 | Design system tokens | No hex custom, H2 weight 700, Avenir via inherit | `ppn-design-system` (leggere work/seo/design-system/CLAUDE.md prima) |
| 15 | URL pattern | `/luce-gas/compara/offerte-{commodity}/prezzo-{tariffa}/` | `validate_input.py` |

## File referenziati

- `references/anti-ai-banlist.md` — filler da evitare + mapping sostituzioni
- `references/copy-library.md` — varianti testo blocchi 05/08 (legacy, ora Block 05 preservato 1:1)
- `references/sentiment-mapping.md` — regola riuso dati luce↔gas per tariffa
- `references/url-injection-rules.md` — pool URL per commodity/tariffa, regole body vs FAQ, anchor text, cross-page no-overlap. **Leggere allo step 3 e 4.**
- `schemas/input.json` — JSON schema validation
- `scripts/validate_input.py` — step 1
- `scripts/pick_internal_links.py` — step 3 link selection
- `scripts/assemble.py` — step 3 main builder (fotocopia template + data swap + nuovi blocchi)
- `scripts/check_banlist.py` — step 4 pass 1
- `scripts/run_gates.py` — step 5 orchestrazione gate
- `examples/luce_variabile_input.json` — reference input
- `input/luce_variabile.json` — input reale prima pagina (replicabile per altre 3)

---

*v0.2 — 2026-04-21. Fotocopia fedele pagina live luce-fisso. Block 05 preservato byte-identico. Accordion fornitori + tabella comparativa fisso/var + carousel marquee + FAQ H2+H3+P allineati live. Variable pricing formula `((F1+PUN)×consumo+CCV)/12`. Consumo default 2700 kWh/anno luce.*

*v0.3 — 2026-04-21. Refinements post-review user su luce-variabile: (1) Block 04 cluster accordion-per-card (6 card indipendenti toggle), (2) Block 05 semplificato — rimossi 5 H3 sotto-sezioni + chart SVG PUN/PSV, aggiunta nuova H2 "Come si calcola il prezzo {tariffa} in bolletta", (3) accordion fornitori riscritto con 1 item per fornitore + pricing formula trasparente (`PUN+X €/kWh · quota Y €/mese`), (4) shortcode `$IT_NRJ0_simulatore_bolletta_fullwidth$` iniettato dopo Block 08 dentro `.pvo-testo`, (5) Block 09 carousel loghi → placeholder testuali colorati (match fisso live). Block 05 NON più byte-identico cross-tariffa. Reference build: `output/luce_variabile/codice_testo.html` (1725 righe).*

*v0.4 — 2026-04-21. Audit + fix `output/luce_variabile/codice_testo.html`: (1) rimosso `</div>` prematuro che chiudeva `.pvo-testo` prima di Block 05-10 — tutti i token CSS `--pvo-*` non propagavano ai blocchi 05-10; (2) rimosso chart SVG `#pvo-chart-01` residuo (non rimosso in v0.3); (3) riscritte 7 FAQ answers (erano tutte placeholder identiche); (4) rimosso H2 non-spec prima del shortcode simulatore; (5) fix mobile `.pvo-off-mtop`: `justify-content:space-between` per allineare stima a destra su ≤680px. Template `luce_variabile` validato — pronto WP. Gotchas documentati in `offerte-vert/CLAUDE.md §Lezioni apprese` §8-9.*

*v0.6 — 2026-04-23. URL injection rules formalizzate: nuovo `references/url-injection-rules.md` con (a) pool URL per commodity (gas/luce/dual) diviso body-core vs FAQ-pool, (b) regola body≠FAQ topic split + dedup URL cross-surface, (c) max 1 link per FAQ risposta, (d) anchor text rules (keyword preferred, no URL nudo/clicca qui), (e) cross-page no-overlap via `state/links_used.json`. Aggiunto Gotcha #13 (FAQ topic + URL injection) e #14 (URL whitelist da `work/seo/internal-linking-database.md`). Esteso Gotcha #7 con distribuzione body vs FAQ. Reference build `output/gas_fisso/metadata.json`: 7 FAQ con 1 link ciascuna, topic complementari al body.*

*v0.5 — 2026-04-23. Post-review user su `output/gas_fisso/`: (1) **Intro links**: rimosso `color:#5a52ff;text-decoration:underline`, sostituito con `color:inherit;text-decoration:none;font-weight:700` per tenere font papernest + grassetto non-underlined. (2) **Date constant**: badge ARERA `22 April 2026` → `$IT_today_date$`. (3) **AI-spam cut**: rimosse frasi "Così capisci in pochi minuti... con i numeri alla mano", "così puoi giudicare se il prezzo bloccato è davvero un buon affare", "Nessuna testimonianza costruita, solo voci di utenti verificati", "pensate davvero per quel caso". (4) **Em-dash ` — ` → virgole/parentesi** nel body (eccezione quote attribution). (5) **Table Block 03**: banner "Le migliori offerte {commodity} prezzo {tariffa}" (no emoji 🔥), th "Nome offerta / Nome Fornitore / Stima mensile" per stare su una riga mobile. Footnote "sotto la media ARERA di 1.400 Smc/anno" rimosso. (6) **Cluster Block 04**: H2 "Le migliori offerte su misura per te", intro "scelte ad hoc per le varie tipologie". Desktop tutte chiuse, mobile (<600px) prima aperta via `matchMedia`. Descrizioni riscritte gas-specific per evitare overlap >75% con pagina luce-fisso omologa. (7) **Fornitori**: intro "Abbiamo analizzato oltre 20 fornitori...", ordine partner-first (Eni, Iren, Engie) poi non-partner (Enel, Edison). Primo item (Eni) `<details open>`. (8) **H2 Block 05**: "Conviene di più un prezzo fisso o variabile?" (sostituisce "Prezzo fisso o variabile: quale conviene oggi per la {commodity}?"). Body: "shock geopolitici o situazioni di instabilità" sostituisce "quando la domanda invernale tira"; "6 parametri principali" esplicitato. (9) **H3 chart scenari**: "Gli scenari per i prossimi mesi". (10) **Simulatore shortcode** `$IT_NRJ0_simulatore_bolletta_fullwidth$` spostato sotto la H3 "Come si calcola il prezzo {tariffa} in bolletta" (prima era post-Block 08). (11) **FAQ metadata**: banlist "quale conviene nel 2026?", domande riscritte gas-specific. Reference build aggiornato: `output/gas_fisso/` 2026-04-23.*
