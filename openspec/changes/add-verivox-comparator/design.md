# Design: add-verivox-comparator

## Context

La landing risparmio ("Check-up Bollette") vive su WP tema Flavor, campo `codice_testo`, alimentata da Google Sheet. Il quiz 5-step mostra solo 3 offerte partner. Riferimento UX: pagina Verivox salvata in `work/seo/landing-risparmio/codice_testo_verivox.html` (comparison completa: benchmark box, sidebar filtri, card offerta con rating/bonus/garanzie, tab dettagli, compare checkbox, Further summary).

Precedente architetturale interno: `work/seo/conversion-harness/landing/switch-funnel.html` — HTML unico incollato in blocco Gutenberg, vanilla JS, dati iniettati a build-time da script Python (`build_catalog.py`), zero richieste di rete a runtime, vincolo zero `$` nel file (collisione con costanti WP `$...$`).

Fonti dati verificate leggibili:
- `work/seo/arera/2026-06-22/PO_Offerte_E_MLIBERO_*.xml` + `_G_` + PLACET CSV (snapshot `2026-06-29/` è vuoto — non usarlo)
- `work/seo/landing-risparmio/Italy O&R __ Ops offers overview.xlsx` — sheet `Energy` (39 offerte partner con CCV/prezzi), `HL_Energy overview` (stato partnership), `How to calculate the monthly bill` (metodologia bolletta completa luce+gas: materia, trasporto t1/t2/t3, oneri ASOS+ARIM, imposte con esenzioni/scaglioni, IVA)
- `work/seo/x or Y/commenti social fornitori (2).xlsx` — ~20 sheet fornitore (TEXT/AUTHOR/PLATFORM/SOURCE_URL/data, schema colonne variabile tra sheet)
- Pagine `papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/recensioni/` — rating medio + voti per cluster (raccolta one-shot)
- Radar `ppn-radar-compare` in `work/seo/x or Y/a2a-o-hera/TESTO.html` — 5 assi (Notorietà brand, Servizio clienti, Profondità offerte luce, Profondità offerte gas, Ranking fornitore), score 0-100

## Goals / Non-Goals

**Goals:**
- Comparatore Verivox-style completo in un unico blocco Gutenberg sulla pagina landing risparmio esistente (sostituisce il quiz).
- Dataset 100% deterministico generato a build-time — "i numeri non li decide un LLM".
- ~15-20 fornitori noti, 1-2 offerte curate per pricing_type per commodity (~30-40 card).
- Tab dettagli con breakdown bolletta completa, condizioni ARERA, recensioni reali sourced, scheda fornitore con radar compare.
- Further summary con CTA telefono + form lead riusato dal conversion-harness.

**Non-Goals:**
- Filtro geografico da CAP (CAP = solo raccolta dato).
- Tab energy sources (dati mix energetico non affidabili per l'Italia).
- Endpoint lead reale (il form riusa lo stub switch-funnel; endpoint arriva con la fase 2 del conversion-harness).
- Aggiornamento automatico prezzi (refresh = rilancio script + re-paste blocco).
- Mobile app / pagine fornitore nuove / modifiche al Google Sheet esistente.

## Decisions

### D1 — Bundle Gutenberg single-file, pattern switch-funnel
Un solo `comparator.html` deliverable, incollato in blocco HTML Gutenberg sulla pagina esistente. Vanilla JS + CSS inline, zero librerie, zero fetch runtime, zero `$` nel file. Alternativa scartata: restare su Flavor `codice_testo` (vincoli radio-gate/setTimeout più duri, e Alessandro ha scelto Gutenberg); Google Sheet live (dipendenza runtime, il perimetro dati è troppo ricco per un Sheet).

### D2 — Pipeline dati: `build_comparator_data.py` + file curati
Script Python deterministico in `work/seo/landing-risparmio/tools/`:
```
ARERA XML (ultimo snapshot valido, auto-detect dir più recente non vuota)
O&R xlsx (Energy + HL overview + bill methodology)
commenti social xlsx (normalizzazione colonne per sheet)
curated/ratings.json      (rating + voti cluster da pagine /recensioni/ — raccolti one-shot, con source URL e data raccolta)
curated/providers.json    (info fornitore: sede, anno, clienti, sito — one-shot, sourced)
curated/radar_scores.json (punteggi xoy esistenti + derivati per i mancanti, con campo "source": "xoy" | "derived")
      ↓
comparator_data.json  →  build_bundle.py inietta nel <script> di comparator.html
```
Selezione offerte deterministica: per fornitore × commodity × pricing_type, l'offerta domestica residente attivabile con stima mensile più bassa. Fornitori inclusi = intersezione (presente in ARERA snapshot) ∩ (ha sheet recensioni o rating raccolto). Partner e prezzi partner: fonte di verità O&R xlsx (non ARERA) quando divergono. Alternativa scartata: parsing LLM delle fonti (non riproducibile).

### D3 — Doppia formula di stima
- **Card e ranking**: `materia energia = prezzo_unitario × consumo_annuo + CCV × 12` (variabile: `(PUN|PSV + spread) × consumo`), coerente con `calcEstimate()` esistente e pagine podio.
- **Tab Prezzo**: breakdown Verivox-style riga per riga — materia (dalla card) + componenti regolate parametrizzate sul consumo utente secondo la metodologia O&R (trasporto: quota fissa t1 + quota potenza t2 + quota energia t3; oneri ASOS+ARIM; imposte con esenzione primi 150 kWh/mese residenti e scaglioni accise gas; IVA 10%). Totale = stima bolletta completa mensile.
- PUN/PSV correnti: costanti nel dataset build-time (aggiornate a ogni rilancio script).
Nota UI: la card dichiara "solo quota energia" con link/anchor al breakdown per evitare che la stima parziale sembri la bolletta piena.

### D4 — Benchmark editabile
Default: tariffa di riferimento ARERA (PLACET/tutela dal CSV snapshot) per il consumo dichiarato. Box benchmark in cima ai risultati (stile Verivox "your comparison tariff") con bottone modifica → popup: dropdown fornitore → dropdown offerta (dal dataset) → il risparmio di ogni card si ricalcola client-side contro il benchmark scelto.

### D5 — Sort partner-first con disclosure
Ordine default: partner (Iren/Engie/Magis, da O&R HL overview) in testa con label "In evidenza — partner di papernest", poi gli altri per stima mensile crescente. Sort utente (prezzo/rating/nome) rimescola tutto senza boost. Il testo metodologia va aggiornato: il disclaimer attuale dice "ranking indipendente da accordi commerciali" e sarebbe falso per il default. Da validare con Legal (Alice Lesage) prima del publish.

### D6 — Step 1 (intake) come schermata iniziale dello stesso bundle
Gate CSS/JS interno al bundle (pattern switch-funnel screens, non pagine separate): CAP (validazione formale 5 cifre, salvato in stato JS per lead/analytics), toggle luce/gas, consumo annuo diretto ("lo so") oppure stima da size appartamento + persone (coefficienti dal profilo consumo già usato nel quiz/CTA simulatore). Il valore stimato resta modificabile dal benchmark box.

### D7 — Riuso componenti
- **Radar**: markup/geometria `ppn-radar-compare` copiati da xoy, resi data-driven (JS disegna polygon da `radar_scores.json`); dropdown secondo fornitore ridisegna il secondo pentagono.
- **Form lead**: dal `switch-funnel.html` si riusa il segmento anagrafica-in-poi (nome, cognome, contatti → submit stub), innestato come schermata finale del Further. Stesso comportamento stub: nessun dato lascia la pagina finché non c'è endpoint reale.
- **Recensioni in tab**: top N commenti per fornitore (cap fisso, es. 4-6) con badge piattaforma + link fonte, pattern già validato nell'accordion attuale; rating + distribuzione cluster dalle pagine `/recensioni/`.

### D8 — Prefisso CSS nuovo `.cmp-`
Il bundle è un contesto nuovo: prefisso dedicato `.cmp-` (comparator) per non collidere né con `.ckq-`/`.tk` (se la pagina conserva altri blocchi) né con classi tema. Design token CAT da `design-system/design_tokens.css` copiati come CSS custom properties nel bundle.

## Risks / Trade-offs

- [Partner-first contraddice il disclaimer metodologia esistente] → label disclosure sulle card partner + riscrittura sezione metodologia + ok Legal prima del publish. Verivox stessa usa label "Advertisement": il pattern è difendibile solo se esplicito.
- [Dati one-shot (rating, provider, radar) invecchiano] → ogni file curated porta `collected_at` + source URL; lo script warna se > 90 giorni. Refresh = ricompilare i JSON, non toccare codice.
- [Bundle pesante: 30-40 card + recensioni + breakdown inline] → cap commenti per fornitore, dettagli tab renderizzati lazy da JSON (non HTML statico duplicato), target < 400KB totali. Se sfora: ridurre commenti inline.
- [Vincoli Gutenberg meno noti dei vincoli Flavor] → precedente switch-funnel già live in staging come blocco HTML; smoke test su pagina di prova WP prima del cutover. Vincolo zero `$` enforcement nello script di build (exit 1 se trovato).
- [Snapshot ARERA vuoto o stale (2026-06-29 è vuoto)] → auto-detect ultimo snapshot non vuoto + warning se > 30 giorni; refresh snapshot è già routine del progetto arera.
- [Stima "solo materia" sulla card può sembrare la bolletta intera] → copy esplicito sulla card + breakdown completo a un click; disclaimer metodologia aggiornato.
- [Skill locali (wp-page-builder, landing-validator) non coprono il nuovo bundle] → i QA gate della change definiscono i check equivalenti (WP-compat Gutenberg, zero `$`, prezzi vs fonte, link, italiano); adeguamento skill è follow-up separato.

## Migration Plan

1. Pipeline + bundle sviluppati in parallelo, quiz attuale intatto.
2. Smoke test del bundle su pagina WP di prova (blocco Gutenberg).
3. Ok Legal su sort partner-first + testo metodologia.
4. Cutover: sulla pagina live si sostituisce il quiz col blocco nuovo. `codice_testo.html` resta nel repo come legacy (rollback = re-paste del vecchio contenuto).
5. Post-live: aggiornare CLAUDE.md/SPEC.md del progetto (architettura Gutenberg, pipeline dati) e valutare pensionamento Google Sheet.

## Open Questions

- Ok Legal (Alice Lesage) su partner-first + wording disclosure — bloccante per publish, non per build.
- Endpoint lead reale: arriva dal conversion-harness fase 2; fino ad allora submit stub.
- Loghi fornitori: monogramma fallback (pattern switch-funnel) o URL media library WP da popolare.
