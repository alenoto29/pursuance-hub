---
name: xy-page-builder
model_tier: opus-xhigh
model_rationale: "Orchestrator pagine nuove. Richiede ragionamento su pattern editoriali, scelta offerte reali, scoring competitor, validazione template-trap (>=3 elementi unici). Step deterministici (estrazione prezzi, calcolo stime mensili via formula, render template) delegabili a sonnet subagent dentro workflow."
---

# XY Page Builder

Genera una pagina X-or-Y completa (`INTRO.html`, `TESTO.html`, `YOAST.md`) per Papernest dal nome di due fornitori. Codifica TUTTI i pattern editoriali validati da Alessandro nel ciclo di pagine 2026.

Skill complementare a:
- **xy-review-carousel** — fornisce il carousel recensioni e [reviews.json](../xy-review-carousel/data/reviews.json)
- **xy-prepub-audit** — audita la pagina prima della pubblicazione

## Intent

- **Obiettivo**: produrre 3 file canonical (`INTRO.html`, `TESTO.html`, `YOAST.md`) coerenti col template canonico [enel-o-edison/TESTO.html](../../enel-o-edison/TESTO.html) e [enel-o-edison/INTRO.html](../../enel-o-edison/INTRO.html), con offerte REALI dai siti dei fornitori e stime mensili calcolate
- **Ottimizza per**: qualità editoriale + accuratezza fattuale + tono comparativo neutrale > velocità
- **Sacrifica**: varietà strutturale (template-based, niente creatività libera)
- **Successo**: Alessandro dà 2 nomi + focus keyword → riceve `INTRO.html`, `TESTO.html`, `YOAST.md` pronti per WP, audit READY al primo colpo
- **Fallimento**: pagina con SEO-internal data nel body, FAQ block, claim editoriali vaghi, citazioni utenti nei pros/cons, prezzi non verificati

## Gotchas (LEGGERE PRIMA DI INIZIARE)

### Tono e contenuto

1. **Tono comparativo neutrale obbligatorio** (eredita Gotcha #9 di xy-review-carousel)
   - VIETATO: "tra i più riconoscibili", "uno dei più completi", "praticamente imbattuto", "tra le più mature del settore"
   - OK: "catalogo ampio sul Portale Offerte ARERA", "presenza nazionale omogenea", dati specifici

2. **Pochi numeri nel body** — i numeri €/X stanno SOLO nei subtitle delle card offerte
   - p_verdetto, pros/cons, offer notes, expert_p, expert_box → qualitativi
   - Eccezione: 1-2 numeri chiave sono ammessi nel verdetto se essenziali (es. "circa 200 €/anno di gap"), MAI ripetuti più volte

3. **Niente SEO-internal data nel testo user-facing**
   - VIETATO: "200 ricerche/mese su Ahrefs", "AI Overview SERP", "People Also Ask", "secondo Ahrefs", "query molto cercata su Google", "score 89/100 nel nostro indice di notorietà"
   - I dati Ahrefs/GSC stanno nell'audit report, NON nelle pagine

4. **Recensioni utenti SOLO nel carousel** — le citazioni con nome/handle (gaspy75, Ok_Gold_2107, r/ItaliaPersonalFinance) vengono dalla [reviews.json](../xy-review-carousel/data/reviews.json) e appaiono SOLO nel carousel. MAI nei pros/cons o nelle offer notes. Per riferirsi a un feedback nei pros/cons usare "alcuni utenti segnalano" generico.

5. **Niente FAQ block, calc box, identity block** — il template di [enel-o-edison/TESTO.html](../../enel-o-edison/TESTO.html) NON ha FAQ, NON ha box calcolo bolletta annua, NON ha sezione "stessa cosa/acquisizione". Non aggiungere queste sezioni.

6. **Niente score "89/100 nel nostro indice"** ripetuto nel testo. Il valore appare SOLO come numerino sul radar nell'INTRO.

7. **Claim factuali non verificati VIETATI**
   - Esempi di errori passati: "170 punti Spazio Enel" (numero non verificato), "Gruppo Suez azionariato Acea" (errato), "Ministero Economia partecipa Enel" (parziale/datato)
   - Regola: se non hai certezza, usa qualitativo ("rete capillare", "azionariato diffuso")

### Offerte e prezzi

8. **Offerte REALI dai siti fornitori** — niente offerte inventate o copiate da pagine vecchie senza verifica
   - Workflow: WebFetch del sito ufficiale del fornitore → estrai prezzo €/kWh, €/Smc, canone, durata
   - Verifica eventualmente su [Portale Offerte ARERA](https://www.ilportaleofferte.it) o tramite snapshot in `work/arera/{data}/`

9. **Stima mensile editoriale formula**
   - Profilo standard: **1.200 kWh/anno** luce, **800 Smc/anno** gas
   - Luce: `(prezzo_kWh × 1200 + canone_anno) × 1.5 / 12`
   - Gas: `(prezzo_Smc × 800 + canone_anno) × 1.4 / 12`
   - I moltiplicatori 1.5 e 1.4 incorporano oneri di sistema, distribuzione, accise, IVA medi
   - Le stime sono **editoriali**, NON simulazioni ARERA ufficiali — dichiararlo sempre come tale

10. **Subtitle delle card offerte** — formato fisso, NIENTE Fonte
    ```
    Stima mensile · {prezzo €/kWh|€/Smc} fisso 12 mesi · Canone {N} €/anno · Profilo {1.200 kWh|800 Smc}/anno
    ```
    - Niente "(con sconto X € primo anno = Y €/anno effettivi)" verbose
    - Niente "Fonte: dominio.it aprile 2026" (rimosso)
    - Aggiungere flag distintivi se rilevanti (es. "100% green") come badge separato

11. **Nome offerta** — usare il nome commerciale, non codici tecnici ARERA. Se si usa un codice (es. LUCEBUSINESSESSENTIAL), affiancarlo al nome leggibile o ometterlo

### Radar chart

12. **Valori radar canonici** — prendere i valori dalle pagine esistenti dove esistono. NON inventare.
    - Eni Plenitude: `[93, 62, 70, 51, 77]` (da [eni-o-enel](../../eni-o-enel/INTRO.html))
    - Acea Energia: `[68, 59, 70, 76, 52]` (da [acea-o-enel](../../acea-o-enel/INTRO.html))
    - Enel Energia: `[96, 57, 85, 85, 72]` (da [enel-o-edison](../../enel-o-edison/INTRO.html))
    - A2A Energia: `[85, 62, 62, 68, 72]` (da [a2a-o-hera](../../a2a-o-hera/INTRO.html))
    - Edison Energia: `[82, 64, 77, 85, 81]` (da [enel-o-edison](../../enel-o-edison/INTRO.html))
    - Hera Comm: `[74, 61, 54, 34, 68]` (da [enel-o-hera](../../enel-o-hera/INTRO.html))
    - Sorgenia: `[88, 73, 15, 17, 85]` (da [eni-o-sorgenia](../../eni-o-sorgenia/INTRO.html))
    - Iren: `[70, 61, 70, 68, 75]` (da [enel-o-iren](../../enel-o-iren/INTRO.html))

13. **Numerini sul radar** — devono essere DENTRO il grafico, posizionati a ciascun vertice del poligono dei valori, con piccolo offset per leggibilità (vedi `scripts/build_page.py` funzione `radar_svg`). Format identico a [enel-o-edison/INTRO.html](../../enel-o-edison/INTRO.html).

14. **Ordine cards e CSS class** — la prima card usa class `--enel` (purple) e ospita il `vals_a` (poly[0]). La seconda card usa class `--eni` (teal) e ospita `vals_b` (poly[1]). Il nome `--enel`/`--eni` è cosmetico, NON il fornitore reale.

### Struttura pagina

15. **Struttura TESTO obbligatoria** (5 H3 + 2 H2)
    1. H2 verdetto principale
    2. p_verdetto (tradeoff qualitativo)
    3. p link interni (mercato libero, costo kWh, prezzo gas Smc)
    4. Tabella pros/cons (3 bullet × supplier × pro/contro = 12 bullet totali)
    5. `$IT_NRJ_CTA_fullwidth_general_nrj0$` (CTA papernest — DOPO tabella, PRIMA H2 confronto offerte)
    6. H2 confronto offerte
    7. p_offerte (intro alle card)
    8. p link interni (cambio fornitore, voltura, subentro)
    9. H3 luce: deal cards + offer notes
    10. H3 gas: deal cards + offer notes
    11. H3 reviews + carousel
    12. Script setTimeout carousel
    13. Expert card Daniele Pjetri (verdict + 4 box)
    14. Footer ARERA disclaimer
    15. CTA finale (open + closed) con `$IT_*` placeholder

16. **Struttura INTRO obbligatoria**
    1. `<ppn-intro>` con frase intro 4-5 righe
    2. CSS radar
    3. 2 cards radar con SVG (numerini inclusi)
    4. Methodology accordion
    5. CTA block (open + closed)

17. **CSS classes da preservare** — `ppn-list-clean`, `ppn-pros-cons-table`, `ppn-supplier`, `ppn-deals-row`, `ppn-deal`, `ppn-offer-note ppn-offer-note--enel`, `ppn-offer-note ppn-offer-note--eni`, `ppn-review-carousel`, `ppn-review-slide`, `expert-grid`, `expert-item--enel|--eni`, `review-card`, `author-box`. Tutti i pattern usati da [enel-o-edison/TESTO.html](../../enel-o-edison/TESTO.html).

### Sicurezza e compliance

18. **Placeholder `$IT_*` intatti** — `$IT_NRJ_BOX_Orari_Apertura$`, `$IT_CTA_Info_Hover_Text$`, `$IT_CTA_Testo$`, `$IT_today_date$`, `$IT_NRJ_CTA_fullwidth_general_nrj0$` MAI modificare.

19. **Partner Papernest aggiornati** — partner: `Iren`, `Engie`, `Magis`, `Illumia`. Tutti gli altri sono non partner, inclusi `Eni Plenitude`, `Enel`, `Edison`, `A2A`, `Acea`, `Hera`, `Sorgenia`, `Dolomiti`, `Estra`, `Octopus`.

20. **CTA info-text finale corretto per partner/non partner** — non usare più automaticamente "Papernest non è partner di A né di B". Se uno dei due fornitori è partner, il legal text deve dirlo esplicitamente e indicare l'altro come non partner. Se entrambi sono partner, non dichiarare non partnership.

21. **No inline JS handlers** — solo `addEventListener`, wrap script in `setTimeout(fn, 300) + try/catch`.

21b. **`<ppn-deal>` con UNA SOLA CTA** — ogni card offerta deve avere una sola CTA.
   - Partner (`Iren`, `Engie`, `Magis`, `Illumia`): solo CTA telefono, `cta-left-href="tel:0282953724"`, testo con "Chiama", nessuna CTA secondaria.
   - Non partner: mai `tel:` e mai numero di telefono nella card. La CTA va alla pagina `/offerte/` del fornitore se esiste nel database interno; altrimenti alla pagina madre fornitore.
   - Correggere link doppi, `iren-2`, sottopagine prodotto usate come CTA generica e link autoreferenziali.
   Pattern partner:
   ```
   cta-left-color="primary" cta-left-text="Chiama per confrontare le offerte" cta-left-href="tel:0282953724" cta-left-href-app="tel:0282953724"
   ```
   Pattern non partner:
   ```
   cta-left-color="secondary-reverse" cta-left-text="Scopri l'offerta" cta-left-href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/offerte/"
   ```

22. **Citazioni recensioni testuali NON modificare** — i `<p class="ppn-review-text">` contengono citazioni letterali da `reviews.json`. Anche se citano "Eni" senza "Plenitude" o usano forme grammaticali strane, vanno lasciate intatte.

### Internal linking (post 2026-04-28)

**Fonte autorevole**: `work/skills/internal-linking/query.py` — API link interni (auto-gen da SF crawl, ADR 2026-05-26). Funzioni: `suggest_links(source_url, topic_keywords, k)`, `get_anchors(url)`, `url_exists(url)`. NON leggere `work/internal-linking-database.md` direttamente.

**Regole**:
1. **PRIMA di scegliere link interni** chiamare `suggest_links(source_url, topic_keywords, k=6)` da `work/skills/internal-linking/query.py` — non hardcodare URL nuovi
2. Per ogni paragrafo di link interni nel testo X-or-Y, scegliere 3 link da categorie pertinenti (es. mercato-energetico, operazioni, trasloco)
3. Anchor text dalla lista del database (variare tra le 6 alternative suggerite per evitare anchor stuffing cross-pagina)
4. Target minimo 6 link interni nel TESTO (3 + 3 nei due paragrafi link), distribuiti su categorie diverse
5. Link FAQ aggiuntivi (se presenti) attingere dalla stessa fonte

**Link canonici X-or-Y attuali** (gia' in `build_page.py`, verificare validita' contro database):
- `/luce-gas/mercato-energetico/mercato-libero/`
- `/luce-gas/mercato-energetico/costo-kwh/`
- `/luce-gas/mercato-energetico/prezzo-gas-smc/`
- `/luce-gas/operazioni/cambio-fornitore-luce-gas/`
- `/luce-gas/trasloco/voltura-contatore/`
- `/luce-gas/trasloco/subentro-contatore/`

Se uno di questi 404 nel database, sostituire con alternativa coerente.

### H2/H3 anti-spam (post 2026-04-28)

23. **H2 corti e non spammy** — pattern canonico:
    - H2 verdetto: `"{A} o {B}: il verdetto"` (max 6 parole)
    - H2 offerte: `"Le offerte luce e gas a confronto"` (max 7 parole)
    - VIETATO: "Confronto offerte luce e gas, recensioni e convenienza" / "Conviene di pi&ugrave; X o Y? Offerte luce e gas a confronto" — page-checker classifica spam_score alto
    - VIETATO vague intensifier nei heading: "davvero", "veramente", "tantissimo" → ai_score alto
    Verifica con `score_headings.py`: target page_avg_ai < 20, page_verdict GREEN

24. **H3 corti e descriptive** — pattern:
    - H3 luce: `"Luce: {offerta A} vs {offerta B}"`
    - H3 gas: `"Gas: {offerta A} vs {offerta B}"`
    - H3 reviews: `"Recensioni e opinioni reali dei clienti"` (no nomi fornitori)

### Radar visibility (post 2026-04-28)

25. **Numerini radar 20px font-weight 800 + FUORI dal polygon** — i 12px erano illeggibili, e dentro al polygon si confondono col fill. Format obbligatorio:
    ```
    font-size="20" font-weight="800" stroke="#fff" stroke-width="0.6" paint-order="stroke fill"
    ```
    Posizionamento radial-outward: distanza dal centro = `R*v/100 + 22` lungo l'asse del vertice. OGNI numero al proprio vertice, FUORI dall'area colorata, leggibile su sfondo bianco. Vedi `radar_svg()` in `scripts/build_page.py`.

### Italiano e leggibilità (post 2026-04-28)

26. **Registro "tu" obbligatorio** — VIETATO "puo' consultare", "Lei può", forme impersonali. Usare `puoi`, `trovi`, `usa`, `scegli`. italian-proofreader fallisce su registro misto.

27. **Frasi < 25 parole** — Gulpease target 55-70 (band easy/standard). Frasi > 25 parole → band hard, splittare con punto fermo. Verifica con `compute_gulpease.py` su 3+ paragrafi corposi.

28. **Pre-pub checks OBBLIGATORI** prima di consegnare:
    1. `score_headings.py` H1+H2 → page_verdict GREEN, page_avg_ai < 20
    2. `compute_gulpease.py` 3+ paragrafi → media 55-70
    3. italian-proofreader scan: registro tu, accenti, no doppi spazi
    4. xy-prepub-audit (opzionale ma consigliato) → score >= 80
    Se uno fallisce → fix nel config, rebuild, ri-verifica. Vedi Workflow Step 8.

29. **Nessun escape RTF visibile** — prima di consegnare, gli HTML canonical non devono contenere residui come `\'80`, `\'93`, `\'94`, `\'92`, `\'95`, `\'e0`, `\'f2`, `\'f9` o parole rotte tipo `pi\'f9`, `qualit\'e0`, `pu\'f2`. Convertire solo errori evidenti, senza riscrittura editoriale massiva.

30. **Recensioni responsive** — carousel e box recensioni devono restare dentro il contenitore su mobile e desktop: niente overflow laterale, testo invisibile, box sovrapposti, meta/autore/fonte illeggibili. Aggiungere guard CSS scoped se necessario.

31. **Archive duplicati pagina** — ogni cartella pagina deve mantenere solo `INTRO.html`, `TESTO.html`, `YOAST.md` come file canonical. Duplicati/vecchi file pagina (`FINAL_*`, `{SLUG}_INTRO.html`, `{SLUG}_TESTO.html`, review standalone, `WP_METADATA.md`) vanno spostati in `_archive_pre_cleanup/`, non cancellati.

## Runtime Rules

1. **Leggere PRIMA di iniziare**: [CLAUDE.md root](../../../../CLAUDE.md), [CLAUDE.md x or Y](../../CLAUDE.md), [SKILL.md xy-review-carousel](../xy-review-carousel/SKILL.md), [reviews.json](../xy-review-carousel/data/reviews.json) per i fornitori coinvolti
2. **Verificare** che entrambi i fornitori siano in `reviews.json`. Se mancano, fermarsi e chiedere ad Alessandro
3. **WebFetch** dei siti ufficiali dei 2 fornitori per estrarre offerte reali (luce + gas flagship)
4. **Match** opzionale su Portale Offerte ARERA o snapshot `work/arera/{data}/`
5. **Calcolare** le stime mensili con la formula documentata
6. **Riempire** il config Python (vedi `examples/`) con tutti i campi richiesti
7. **Eseguire** `python3 scripts/build_page.py` per generare i 3 file canonical
8. **Validare** struttura: 2 H2, 5 H3, $IT_* preservati, deal CTA partner/non partner corrette, no SEO-internal data
9. **Pre-pub checks OBBLIGATORI** (vedi Gotcha #28):
   - `score_headings.py` su H1+H2 → page_verdict GREEN, page_avg_ai < 20, page_avg_spam < 20
   - `compute_gulpease.py` su 3+ paragrafi (>30 parole) → media in 55-70
   - italian-proofreader scan (registro tu, accenti, doppi spazi, frasi lunghe)
10. **Audit** con [xy-prepub-audit](../xy-prepub-audit/SKILL.md) → score >= 80, 0 CRITICAL
11. **Non aggiungere** sezioni extra (FAQ, calc box, identity block, score nel testo) anche se sembrano utili

## Test Prompt

### Happy path
1. "Crea pagina x-or-y per Eni Plenitude vs Acea con focus keyword 'meglio eni o acea'"
2. "Crea pagina x-or-y per Enel vs A2A con focus keyword 'meglio enel o a2a'"

### Stress test
3. "Uno dei due fornitori non è in reviews.json — lo skill si ferma e chiede di aggiungerlo?"
4. "L'utente fornisce un fornitore con offerte non verificabili online — lo skill flagga il problema invece di inventare?"

### Regressione (da Gotchas)
5. "L'output contiene 'Ahrefs', 'ricerche/mese', 'AI Overview', 'People Also Ask'? (devono essere assenti)"
6. "L'output contiene FAQ block, calc box, identity block? (NO)"
7. "L'output contiene 'score 89/100 nel nostro indice' o simili nel body? (NO, solo nei numerini radar)"
8. "Il pros/cons cita utenti specifici tipo @gaspy75, Ok_Gold_2107? (NO, solo nel carousel)"
9. "I subtitle delle card hanno il pattern semplice senza '(con sconto X € primo anno = Y €/anno effettivi)' e senza 'Fonte:'? (SI)"
10. "I numerini sul radar sono presenti (10 per pagina = 5 × 2)?"
11. "Le citazioni nel carousel sono letterali da reviews.json, non modificate?"
12. "$IT_*$ placeholder tutti intatti?"

## Input

### Obbligatorio
- **supplier_a_name**: nome fornitore A (es. "Eni Plenitude")
- **supplier_a_slug**: slug URL fornitore A (es. "eni-plenitude")
- **supplier_b_name**: nome fornitore B (es. "Acea Energia")
- **supplier_b_slug**: slug URL fornitore B (es. "acea")
- **focus_keyword**: keyword principale (es. "meglio eni o acea")

### Auto-fetch (in-skill)
- **offerta luce + gas** per ciascun fornitore — WebFetch dei siti ufficiali
- **canoni e prezzi** — WebFetch + verifica ARERA opzionale
- **recensioni** — caricate da `reviews.json`
- **valori radar** — presi dalle pagine esistenti (vedi Gotcha #12)

## Workflow

### Step 1 — Verifica reviews.json
```python
import json
with open('work/x or Y/skills/xy-review-carousel/data/reviews.json') as f:
    reviews = json.load(f)
for s in ['eni', 'acea']:  # o slug equivalente
    assert s in reviews, f"Manca {s} in reviews.json — fermarsi e chiedere"
```

### Step 2 — Fetch offerte reali (parallelo)
```
WebFetch(supplier_a_offer_page, prompt="estrai nome offerta, prezzo €/kWh, prezzo €/Smc, canone, durata")
WebFetch(supplier_b_offer_page, prompt="estrai nome offerta, prezzo €/kWh, prezzo €/Smc, canone, durata")
```

URL flagship offer pages note (aggiornare se cambiano):
- Eni Plenitude: `https://eniplenitude.com/offerta/casa/gas-e-luce`
- Acea: `https://www.aceaenergia.it/offerte-casa/acea-fix`
- Enel: `https://luce-gas.it/fornitori/enel/offerte` (luce-gas.it è secondaria affidabile)
- A2A: `https://www.a2a.it/casa/a2a-click`

### Step 3 — Calcola stime mensili
```python
def stima_luce(prezzo_kwh, canone_anno, kwh_anno=1200):
    return round((prezzo_kwh * kwh_anno + canone_anno) * 1.5 / 12)

def stima_gas(prezzo_smc, canone_anno, smc_anno=800):
    return round((prezzo_smc * smc_anno + canone_anno) * 1.4 / 12)
```

### Step 4 — Compila config
Creare un dict Python con tutti i campi richiesti (vedi esempio in `examples/eni_o_acea_config.py`).

### Step 5 — Esegui generatore
```bash
python3 scripts/build_page.py {config_file}
```

### Step 6 — Output
3 file canonical scritti in `work/x or Y/{folder}/`:
- `INTRO.html`
- `TESTO.html`
- `YOAST.md`

Se trovi file legacy già presenti (`{SLUG}_INTRO.html`, `{SLUG}_TESTO.html`, `FINAL_*`, `WP_METADATA.md`, review standalone), promuovere i contenuti più aggiornati a canonical e spostare i legacy in `_archive_pre_cleanup/`.

### Step 7 — Audit opzionale
Eseguire [xy-prepub-audit](../xy-prepub-audit/SKILL.md) per verificare che la pagina sia READY.

## Output Contract

```
work/x or Y/{slug}/
├── INTRO.html               # intro/radar/methodology/CTA iniziale
├── TESTO.html               # corpo pagina, 2 H2, 5 H3, deal cards, recensioni, expert card, CTA finale
├── YOAST.md                 # H1, title, meta description, focus keyword, slug, canonical URL, note compliance partner/non partner
└── _archive_pre_cleanup/    # solo duplicati legacy della pagina, mai cancellati
```

### Validazione strutturale post-generazione
```python
import re
for f in [intro_path, testo_path]:
    c = open(f).read()
    assert c.count('<div') == c.count('</div>'), "Div sbilanciati"
    assert len(re.findall(r'\$IT_[A-Za-z0-9_]+\$', c)) >= 6, "Placeholder mancanti"
    # Anti-regression
    forbidden = ['Ahrefs', 'ricerche/mese', 'AI Overview', 'People Also Ask',
                 'class="ppn-faq"', 'Bolletta annua a confronto', 'sono dello stesso gruppo',
                 'score \\d+/100 nel nostro indice']
    for f_pat in forbidden:
        assert not re.search(f_pat, c), f"VIETATO trovato: {f_pat}"
    assert not re.search(r"\\'80|\\'9[2345]|\\'e0|\\'f2|\\'f9", c), "Escape RTF visibile"
```

## QA Gates

- [ ] reviews.json contiene entrambi i fornitori (≥2 recensioni ciascuno)
- [ ] Offerte estratte da siti ufficiali (URL fornito), non inventate
- [ ] Stime mensili calcolate con formula documentata (1200 kWh + 800 Smc)
- [ ] Subtitle deal cards in formato semplice senza "Fonte:" e senza "(sconto verbose)"
- [ ] Tabella pros/cons: 3 bullet per card, 0 citazioni utente specifiche
- [ ] Numeri €/X nel body: solo nei subtitle deal cards
- [ ] Niente FAQ, niente calc box, niente identity block, niente score nel testo
- [ ] Radar values canonici dalle pagine esistenti
- [ ] Numerini sul radar (10 per pagina) presenti e dentro il grafico
- [ ] Tono comparativo neutrale: nessun "tra i più", "uno dei", "praticamente imbattuto"
- [ ] $IT_* placeholder intatti (6 INTRO + 8 TESTO = 14), nuovo nome `$IT_NRJ_CTA_fullwidth_general_nrj0$` (non più `_MLluce_fullwidth_convenienti`)
- [ ] Costante `$IT_NRJ_CTA_fullwidth_general_nrj0$` posizionata DOPO tabella pros/cons, PRIMA H2 confronto offerte
- [ ] Partner Papernest applicati: Iren, Engie, Magis, Illumia
- [ ] Ogni `<ppn-deal>` ha una sola CTA
- [ ] Partner: solo CTA telefono `tel:0282953724`, nessuna CTA secondaria
- [ ] Non partner: nessun `tel:`/telefono nella card, CTA a `/offerte/` verificata o pagina madre se `/offerte/` non esiste
- [ ] Nessun link CTA errato (`//`, `iren-2`, sottopagine prodotto generiche, link autoreferenziali)
- [ ] Nessun escape RTF visibile negli HTML canonical
- [ ] Recensioni/carousel stabili su mobile e desktop
- [ ] Duplicati pagina archiviati in `_archive_pre_cleanup/`
- [ ] Carousel: prima slide con `--active`, recensioni letterali da reviews.json
- [ ] Expert card Daniele Pjetri con 4 box qualitativi
- [ ] CTA finale con info-text partner/non partner corretto
- [ ] No inline JS handlers (solo addEventListener), script in setTimeout + try/catch
- [ ] YOAST.md generato con H1, title tag, meta description, focus keyword, slug, canonical URL, note compliance partner/non partner
- [ ] Div balanciati, HTML valido
- [ ] **H2/H3 anti-spam**: pattern corto canonico, no suffisso "Confronto offerte luce e gas, recensioni e convenienza", no vague intensifier
- [ ] **score_headings.py GREEN**: page_avg_ai < 20, page_avg_spam < 20, page_verdict GREEN
- [ ] **Gulpease 55-70** medio su 3+ paragrafi corposi
- [ ] **Registro tu**: nessun "puo'", "Lei", forma impersonale
- [ ] **Radar numerini**: font-size 20, font-weight 800, stroke #fff (10 numerini totali, dentro polygon)

## Lessons learned (perché esistono questi vincoli)

| Vincolo | Origine |
|---|---|
| Niente "Ahrefs" nel body | Aprile 2026 — Alessandro: "hai scritto di volumi in pagina" |
| Niente FAQ block | Aprile 2026 — Alessandro: "leva tutte le faq" |
| Niente "score nel testo" | Aprile 2026 — Alessandro: "leva tutte queste 'Score 89/100 nel nostro indice'" |
| Subtitle senza Fonte | Aprile 2026 — Alessandro: "leva la fonte" + 2026-05-04: "leva robe tipo Fonte: enel.it aprile 2026" |
| Costante `$IT_NRJ_CTA_fullwidth_general_nrj0$` | 2026-05-04 — Alessandro: nuovo placeholder CTA fullwidth, sostituisce `$IT_NRJ0_MLluce_fullwidth_convenienti$`. Posizione: dopo tabella pros/cons, prima H2 confronto offerte |
| Una sola CTA card offerte, differenziata partner/non partner | 2026-06-17 — partner Papernest ricevono solo CTA telefono; non partner ricevono solo CTA pagina fornitore/offerte |
| Pochi numeri nel body | Aprile 2026 — Alessandro: "leva tutte queste stime numeriche, lasciane poche" |
| Citazioni utenti solo nel carousel | Aprile 2026 — Alessandro: "la citazione del commento id youtube nella tabella, sistemale bene" |
| Numerini DENTRO il radar | Aprile 2026 — Alessandro: "i numerini li hai messi dentro il grafico?" |
| Valori radar dalle pagine esistenti | Aprile 2026 — Alessandro: "i valori del radar prendili da eni o enel" + "devono essere uguali" a enel-o-edison |
| Offerte vere dai siti fornitori | Aprile 2026 — Alessandro: "modifica le offerte prendendo offerte reali sui siti dei fornitori" |
| Eni → Eni Plenitude ovunque | Aprile 2026 — Alessandro: "eni deve diventare eni plenitude dappertutto" |
| Tono comparativo neutrale | Gotcha #9 di xy-review-carousel — pre-esistente |
| Niente claim factual non verificati | Aprile 2026 — Alessandro: "(controllato dal Comune di Roma e dal Gruppo Suez)" Suez non è azionista |
| H2/H3 corti non spammy | 2026-04-28 — Alessandro: "h2 non troppo spammy" su a2a-o-sorgenia. page-checker spam_score alto su pattern lungo |
| Numerini radar 20px font-weight 800 | 2026-04-28 — Alessandro: "numeri piu grandi in modo che si vedano bene" (12px illeggibili) |
| Registro tu obbligatorio | 2026-04-28 — page-checker italiano: "puo' consultare" → "puoi consultare" |
| Pre-pub checks mandatory (heading scoring + Gulpease + proofreader) | 2026-04-28 — Alessandro: "fai passare il codice sempre dalle skill page-checker e italian-proofreader" |
