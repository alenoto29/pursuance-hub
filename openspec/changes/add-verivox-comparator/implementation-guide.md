# Implementation Guide — add-verivox-comparator

**OBBLIGATORIO: leggere questo file per intero prima di iniziare qualsiasi task. Rileggerlo all'inizio di ogni sessione di apply.**

Questo file esiste perché l'esecuzione è affidata a un modello che NON ha il contesto delle decisioni: qui ci sono path esatti, schemi verificati a mano, formule con esempi numerici e i punti dove è facile sbagliare. In caso di conflitto tra questo file e un'assunzione tua: vince questo file. In caso di ambiguità non coperta: FERMATI e chiedi ad Alessandro, non inventare.

## Regole di esecuzione (non negoziabili)

1. Esegui i task di tasks.md IN ORDINE. Non saltare, non anticipare.
2. Dopo ogni task esegui il comando di verifica indicato qui sotto per la sua fase. Se fallisce, fix prima di proseguire.
3. NESSUN numero (prezzo, rating, punteggio, coefficiente) può nascere da te: ogni valore viene da un file sorgente citato qui o da un calcolo deterministico dello script.
4. Path con spazi SEMPRE quotati: `"work/seo/x or Y/..."`, `"Italy O&R __ Ops offers overview.xlsx"`.
5. Non toccare: `codice_testo.html`, `cta-simulatore*.html`, Google Sheet, skill esistenti. Il comparatore è file nuovi + `tools/` nuovi.
6. Niente librerie esterne nel bundle (no Chart.js, no framework). Python: openpyxl e lxml sono già installati globalmente.
7. Commit dopo ogni gruppo di task completato e verificato, prefisso `add:`/`update:`.

## Mappa file

| Cosa | Path |
|---|---|
| Progetto | `work/seo/landing-risparmio/` |
| Output pipeline | `work/seo/landing-risparmio/tools/build_comparator_data.py` → `tools/.tmp/comparator_data.json` |
| Build bundle | `work/seo/landing-risparmio/tools/build_bundle.py` → `work/seo/landing-risparmio/comparator.html` (deliverable) |
| File curati | `work/seo/landing-risparmio/curated/{ratings,providers,radar_scores}.json` |
| Snapshot ARERA | `work/seo/arera/YYYY-MM-DD/` — **`2026-06-29/` è VUOTO, non usarlo**. Ultimo valido: `2026-06-22/` (auto-detect: dir più recente contenente `PO_Offerte_E_MLIBERO_*.xml`) |
| Parser ARERA riusabili | `work/seo/costanti/lib/arera_parsers.py` — usa `load_snapshot(snapshot_dir, rebrand_map)`, `parse_csv_placet()`, `load_rebrand_map()` |
| O&R xlsx | `work/seo/landing-risparmio/Italy O&R __ Ops offers overview.xlsx` |
| Commenti social | `work/seo/x or Y/commenti social fornitori (2).xlsx` |
| Radar markup sorgente | `work/seo/x or Y/a2a-o-hera/TESTO.html` — cerca `ppn-radar-compare` |
| Form lead da portare | `work/seo/conversion-harness/landing/switch-funnel.html` — segmento anagrafica (nome/cognome/contatti → submit stub) |
| Design token | `work/seo/landing-risparmio/design-system/design_tokens.css` |
| Coefficienti stima consumo | `work/seo/landing-risparmio/cta-simulatore.html` — oggetti JS `CB` (tipo casa), `PM` (persone), `UB` (uso). Copiali identici |
| Numero telefono sales | `0294756803` (da SPEC.md landing, markup ppn-cta) |

## Fonte 1 — ARERA snapshot

- Riusa `load_snapshot()` di costanti per: prezzi componenti, supplier_name normalizzato (gestisce rebrand/PIVA), commodity. NON riscrivere il parsing prezzi.
- `load_snapshot()` NON estrae i campi condizioni. Scrivi un parser aggiuntivo (stesso pattern namespace di `parse_xml_mlibero`) che per ogni `<offerta>` estrae anche: `DURATA`, `GARANZIE`, `TIPOLOGIA_FASCE`, `TIPO_OFFERTA`, `DOMESTICO_RESIDENTE`, `IDX_PREZZO_ENERGIA`, `URL_OFFERTA`, `CondizioniContrattuali/Condizione` (TIPOLOGIA_CONDIZIONE + DESCRIZIONE_CONDIZIONE), `ModalitaAttivazione/MODALITA`, `MetodoPagamento/MODALITA_PAGAMENTO`, `CONSUMO_MIN`/`CONSUMO_MAX`. Prezzi con virgola decimale italiana: `float(x.replace(",", "."))`.
- Join tra i due parser: `COD_OFFERTA`.
- Benchmark "tariffa di riferimento": costanti nel blocco config del dataset, derivate dal foglio O&R "How to calculate the monthly bi" (riga `€/kWH` = 0.1147, `Quota fissa` = 6 €/mese; gas `€/Smc` = 0.4475, `Quota fissa` = 7 €/mese). Etichetta UI: "Tariffa di riferimento (stima papernest)". NON provare a calcolare medie dai CSV PLACET.

## Fonte 2 — O&R xlsx (gotcha grossi)

- openpyxl: `load_workbook(path, read_only=True, data_only=True)`. NON chiamare `ws.calculate_dimension()` (worksheet unsized → ValueError). Itera con `iter_rows(values_only=True)`.
- Nome sheet metodologia è TRONCATO a 31 char: `"How to calculate the monthly bi"` (senza "ll").
- Sheet `Energy`: header alla RIGA 5, dati dalla RIGA 6. Colonne (0-indexed): 1=Vertical, 2=B2C/B2E, 3=Provider, 4=disponibile ("Yes"/"No"), 5=Offer name, 10=CCV mensile (float), 11=prezzo (float `0.1658` OPPURE stringa `"PUN + 0,0332€"` / `"PSV + 0,23"`). Parse stringa variabile con regex: `r"(PUN|PSV)\s*\+\s*([\d.,]+)"` → spread float. Filtra: Vertical ∈ {Electricity, Gas}, B2C, disponibile = Yes.
- Sheet `HL_Energy overview`: header riga 2, dati da riga 3. Partner = righe con `Type of partnership` = "Direct" E `Exp. go live` = "Live". Alla data 2026-07-03: Iren, Engie, Magis, Illumia. ⚠️ Illumia era esclusa dalla landing a marzo (non live) ma il foglio ora la dà Live — includila come partner SOLO se ha offerte in sheet Energy disponibili; segnala nel log del run che Illumia è entrata.
- Sheet metodologia: righe 2-4 = consumi di riferimento (270 kWh/mese, 80 kW meter, 63 Smc/mese). Righe 6-17 = componenti luce in €/MESE al consumo di riferimento; righe 20-30 = gas. La colonna Notes spiega la regola di ogni riga (es. t1 fisso, t2 × potenza, t3 × consumo, esenzione primi 150 kWh, scaglioni accise). **Procedura**: leggi la Notes completa di ogni riga, ricava la tariffa unitaria (valore ÷ quantità di riferimento), parametrizza sul consumo utente. **Validazione obbligatoria**: ricostruisci il totale al consumo di riferimento e confrontalo con la riga TOTALE del foglio (234.26 luce / 74.44 gas), tolleranza ±0.5€. Se una Notes è ambigua e la validazione non torna: FERMATI e chiedi.

## Fonte 3 — Commenti social xlsx

- Sheet = 1 fornitore. ⚠️ Nome sheet `"MAGIS  AGSM"` ha DUE spazi. `"E.ON"` col punto. Normalizza nome sheet → slug fornitore con mapping esplicito nel codice.
- Due schemi colonne (header riga 1):
  - Variante A: `TEXT / AUTHOR / PLATFORM / SOURCE_URL / N [/ DATE|data]`
  - Variante B (ENGIE, MAGIS AGSM): `commento / autore / social / link_commento / data_approssimata / source [/ note]`
- Mapping: text=TEXT|commento, author=AUTHOR|autore, platform=lower(PLATFORM|social), source_url=SOURCE_URL|link_commento. Rileva lo schema dall'header, non dalla posizione.
- Scarta righe con source_url vuoto o testo vuoto. Cap: 6 commenti per fornitore (i primi N validi in ordine foglio — deterministico).
- Piattaforme viste: reddit, x, facebook, facebook_page, youtube. Badge: `r/` (#ff4500), `𝕏` (#000), `f` (#1877f2), `▶` (#ff0000).

## Fonte 4 — Pagine recensioni papernest (task 1.1)

- URL pattern: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/recensioni/`. Slug noti: acea, bluenergy, duferco, edison, engie, eni-plenitude, eon, iren, nen, octopus-energy, poste-energia, pulsee, sorgenia, ... (lista completa: grep `recensioni/` in `work/seo/internal-linking-database.md`).
- Per ogni fornitore del perimetro: fetch della pagina → estrai rating medio, numero recensioni, voti per cluster/categoria COSÌ COME PUBBLICATI (stessi label, stessi valori). Trascrivi in `curated/ratings.json` con `source_url` + `collected_at`.
- Se la pagina non esiste o non mostra rating → ometti il fornitore da ratings.json e loggalo in un commento del file. NON stimare un rating dai commenti social.
- Enel, A2A, Hera, Estra, Illumia, Magis: verificare se la pagina /recensioni/ esiste; se no, il fornitore resta nel comparatore senza stelle (la UI le nasconde, vedi schema).

## Formule (con esempi da verificare nei test)

Costanti config (fonte: `work/seo/compara_podi/build_best_offers.py`, allineate compara giu 2026): `PUN = 0.1195` €/kWh, `PSV = 0.5018` €/Smc. Metti in cima a `build_comparator_data.py` con commento fonte.

- **Quota energia annua (card, ranking, risparmio)**:
  - fisso: `prezzo_unitario × consumo_annuo + CCV_mensile × 12`
  - variabile: `(PUN_o_PSV + spread) × consumo_annuo + CCV_mensile × 12`
  - mensile = annua / 12. Arrotonda SOLO in display (2 decimali), mai nei calcoli intermedi.
- **Esempi di controllo** (usali come assert nei test):
  - Engie Ok Punto Fisso Luce (0.105 €/kWh, CCV 7), consumo 2700 kWh → annua = 0.105×2700 + 84 = 367.50 → 30.63 €/mese
  - Iren 10x3 Luce Verde Variabile (PUN+0.0332, CCV 13), consumo 2700 → (0.1195+0.0332)×2700 + 156 = 568.29 → 47.36 €/mese
- **Risparmio card** = quota energia annua benchmark − quota energia annua offerta (stesso consumo). Se negativo: mostra "—", MAI risparmio negativo spacciato per positivo.
- **Tab Prezzo**: quota energia (identica alla card, al centesimo) + componenti regolate parametrizzate (vedi Fonte 2) = totale bolletta stimata. Il totale DEVE essere > quota energia.

## Schema comparator_data.json (contratto)

```json
{
  "config": {
    "pun": 0.1195, "psv": 0.5018,
    "benchmark": {"luce": {"unit": 0.1147, "fixed_month": 6.0}, "gas": {"unit": 0.4475, "fixed_month": 7.0}},
    "regulated": {"luce": [{"label": "...", "rule": "fixed|per_kwh|per_kw|vat|excise", "value": 0.0}], "gas": ["..."]},
    "consumo_coeff": {"CB": {}, "PM": {}, "UB": {}},
    "snapshot_date": "2026-06-22", "generated_at": "..."
  },
  "providers": [{
    "slug": "iren", "name": "Iren", "partner": true, "brand_color": "#...",
    "rating": {"value": 4.1, "count": 30, "clusters": [{"label": "...", "value": 0}], "source_url": "https://www.papernest.it/.../iren/recensioni/", "collected_at": "2026-07-07"},
    "comments": [{"text": "...", "author": "...", "platform": "reddit", "source_url": "https://..."}],
    "facts": {"sede": "...", "fondazione": "...", "sito": "https://...", "source": "..."},
    "radar": {"notorieta": 85, "servizio_clienti": 62, "prof_luce": 62, "prof_gas": 68, "ranking": 72, "source": "xoy|derived"}
  }],
  "offers": [{
    "id": "iren-luce-fisso", "provider_slug": "iren", "commodity": "luce", "pricing_type": "fisso",
    "name": "...", "unit_price": 0.1658, "spread": null, "ccv_month": 12.0,
    "fasce": "monoraria", "green": false,
    "terms": {"durata": "...", "garanzia_prezzo": "...", "attivazione": ["..."], "pagamento": ["..."], "condizioni": ["..."], "url_offerta": "https://..."},
    "cta_url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/",
    "price_source": "onr|arera"
  }]
}
```
Campi assenti = chiave omessa o null, MAI stringa inventata. `rating` assente → ometti l'oggetto, la UI nasconde le stelle.

## Vincoli bundle (comparator.html)

- UN file HTML. CSS in un solo `<style>`, JS in un solo `<script>`, dataset in `<script id="cmp-data" type="application/json">` iniettato da `build_bundle.py`.
- **ZERO carattere `$` in tutto il file** (collide con costanti WP). `build_bundle.py` esce 1 se `"$" in contenuto`. In JS: niente jQuery-style, niente template literal con `${}` → usa concatenazione o `.replace()`. Questo è il vincolo più violato: controllalo a ogni modifica.
- Max 500KB. Zero fetch/XHR/import. Zero handler inline (`onclick=`): solo `addEventListener`.
- Prefisso CSS `.cmp-` per TUTTE le classi nuove. Radar: puoi tenere le classi `ppn-radar-compare*` copiate da xoy.
- Token CAT: copia le custom properties da `design_tokens.css` dentro il `<style>` (il bundle deve essere self-contained). Primary #5A52FF, teal #00C5AF, navy #1f2340, border #DDE2F7, bg #F8F9FF.
- Compliance wording: MAI "migliore" / "più conveniente in assoluto". Usa "adattata al tuo profilo". Card partner: label "In evidenza — partner di papernest". Stima card etichettata "quota energia" con link "vedi stima completa" che apre il tab Prezzo.
- Schermate a stati (intake → risultati → further → form): pattern switch-funnel = sezioni con id `cmp-s-*`, mostrate/nascoste via classe su container, stato in un oggetto JS unico `CMP_STATE`. Niente routing, niente hash.
- Mobile: breakpoint 768px, sidebar collassa sopra i risultati, touch target ≥ 44px, body ≥ 15px.

## Verifiche per fase (comandi esatti)

```bash
# Fase 2 (pipeline) — dalla dir landing-risparmio:
python3 tools/build_comparator_data.py && cp tools/.tmp/comparator_data.json /tmp/run1.json
python3 tools/build_comparator_data.py && diff /tmp/run1.json tools/.tmp/comparator_data.json && echo "riproducibile OK"
python3 tools/tests/test_pipeline.py          # da scrivere nel task 2.5: assert esempi formule + esclusioni + validazione totali metodologia

# Fase 3+ (bundle):
python3 tools/build_bundle.py                  # deve passare guardie
grep -c '\$' comparator.html                  # DEVE stampare 0
wc -c comparator.html                          # < 500000
python3 -c "import json,re; html=open('comparator.html').read(); m=re.search(r'<script id=\"cmp-data\"[^>]*>(.*?)</script>', html, re.S); json.loads(m.group(1)); print('JSON OK')"
```

Nota sul doppio run: `generated_at` va escluso dal confronto byte-identico (o meglio: rendilo deterministico = data snapshot, non now()).

## VIETATO

- Inventare recensioni, rating, punteggi radar, fatti provider, prezzi. Se manca → ometti + logga.
- Template literal `${}` o qualunque `$` nel bundle.
- Fetch runtime, CDN, librerie.
- Modificare file esistenti della landing (quiz resta intatto fino al cutover, task 7.5).
- "Migliorare" parser di costanti: si importano, non si toccano.
- Procedere su ambiguità della metodologia bolletta se la validazione ±0.5€ non passa.
