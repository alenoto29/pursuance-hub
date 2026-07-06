# Prompt KIMI — RUN 2 (correzione + approfondimento)

> Da incollare in terminale Kimi dentro `pursuance-hub/`.
> Prompt costruito sui risultati di RUN 1 e sui problemi rilevati.

---

## Contesto per Alessandro

**Cosa è andato storto in RUN 1**:
- Kimi ha prodotto 232 righe totali (escluso Octopus) ma **67-96% delle righe sono mislabeled**: il commento sotto un thread su Octopus veniva taggato come "estra" o "dolomiti" se quel fornitore appariva nel CSV target.
- Dopo cleaning (filtro `nome_fornitore in text.lower()`) → solo **32 commenti validi** per 8 fornitori.
- Causa: Kimi ha fatto bulk search generica "fornitori energia" e poi assegnato suppliers arbitrari alle righe senza verifica per-riga.

**Cosa cambia in RUN 2**:
- Vincolo HARD: ogni riga DEVE menzionare il nome del fornitore nel testo del commento (non solo nel thread title).
- Search PER-FORNITORE separata (mai bulk multi-supplier).
- Skip `octopus` (104 righe già OK) e `dolomiti` (35 righe già sufficienti — 7 dopo cleaning, accettabile).
- Focus: `a2a`, `acea`, `edison`, `sorgenia`, `estra`, `hera`, `illumia` (gap residuo da colmare).

---

## Prompt (copia-incolla integrale)

```
Sei lo stesso agente di scraping della RUN 1. Lavori dentro:

  PATH: ~/Desktop/pursuance-hub/work/seo/recensioni-sentiment/

═══════════════════════════════════════════════════════
LEGGI PRIMA DI INIZIARE (obbligatorio)
═══════════════════════════════════════════════════════

  1. work/seo/recensioni-sentiment/CLAUDE.md
  2. work/seo/recensioni-sentiment/SPEC.md
  3. work/seo/recensioni-sentiment/config.json
  4. work/seo/recensioni-sentiment/PROMPT_EXTERNAL_SCRAPING.md   (RUN 1, contesto)
  5. work/seo/recensioni-sentiment/processed_data/SUMMARY_external.md  (cleaning RUN 1)
  6. work/seo/recensioni-sentiment/external_scraping/{supplier}.csv (tuo output RUN 1)
  7. MAIN SCRAPING RECENSIONI.xlsx → sheet OCTOPUS (gold standard qualità)

═══════════════════════════════════════════════════════
PROBLEMA IDENTIFICATO IN RUN 1 (correggi)
═══════════════════════════════════════════════════════

Hai prodotto 232 righe totali ma 67-96% sono mislabeled:
  - estra.csv: 96% delle righe sono commenti su Octopus/altri, non Estra
  - dolomiti.csv: 71% mislabeled
  - hera.csv: 71% mislabeled
  - sorgenia.csv: 67% mislabeled

Esempi reali di mislabel:
  Riga estra.csv → text="Mi dispiace, devo proprio dire che non conviene..."
                  notes="FIRST Octopus BILL"
                  → questo commento parla di Octopus, NON Estra.
  Riga dolomiti.csv → text=parla di Wattene/Switcho generici
                       notes="Consigli per ottimizzare bollette luce/gas"
                       → nessun riferimento a Dolomiti.

Causa: hai fatto search generica "fornitori energia" e assegnato supplier
arbitrari alle righe in base a... qualcosa che non sappiamo. Dopo cleaning
restano 32 commenti validi su 232 → tasso utile 14%.

═══════════════════════════════════════════════════════
REGOLE INVIOLABILI RUN 2
═══════════════════════════════════════════════════════

REGOLA 1 — VERIFICA PER-RIGA OBBLIGATORIA
  Prima di scrivere QUALSIASI riga in CSV {supplier}.csv:

    assert nome_fornitore.lower() in text.lower()

  dove nome_fornitore = chiave del CSV (es. "sorgenia", "edison", "acea",
  "a2a", "hera", "estra", "illumia"). Se il match fallisce → NON SCRIVERE
  la riga. Mai.

  Caso A2A: testa anche "a2a" senza spazi e "A2A" maiuscolo.
  Caso Edison: escludi "Thomas Edison", "Edison Park" (negative keywords).
  Caso Acea: escludi "Acea Ato", "Acea acqua", "Acea Ambiente".
  Caso Hera: escludi "Hera Ambiente", "Hera rifiuti".

  Negative keywords completi → leggi `keywords_negative` per ogni fornitore
  in config.json.

REGOLA 2 — UNA SEARCH PER VOLTA, UN FORNITORE PER VOLTA
  Mai search "fornitori energia". Mai bulk multi-supplier.
  Per ogni fornitore, esegui:
    a. Apri search dedicate (es. site:reddit.com "Sorgenia" recensione)
    b. Per OGNI commento estratto, verifica REGOLA 1 prima di salvare.
    c. Salva immediatamente in {supplier}.csv (append, non sovrascrivere).
    d. Solo quando finisci un fornitore → passa al successivo.

REGOLA 3 — APPEND, NON SOVRASCRIVERE
  I CSV esistenti contengono già righe valide (poche ma ci sono). NON
  sostituire. Apri in modalità append. Header solo se file vuoto.

REGOLA 4 — DEDUP CONTRO CSV ESISTENTI
  Prima di scrivere riga: carica le righe esistenti, costruisci set di
  chiavi (text_normalized[:120], author). Skip duplicati.

REGOLA 5 — ANTE SCRITTURA: 5-CHECK QUALITÀ
  La riga passa solo se TUTTI questi check OK:
    [ ] nome fornitore presente nel testo (regola 1)
    [ ] testo 30-2000 caratteri
    [ ] italiano (no inglese, no tedesco)
    [ ] esperienza personale ("ho ", "sono ", "mi trovo", "da X mesi/anni",
         "passato a", "cambiato", "bolletta", "tariffa", "assistenza")
    [ ] non è una domanda pura (no "qualcuno conosce X?" senza esperienza)

═══════════════════════════════════════════════════════
TARGET FORNITORI — RUN 2
═══════════════════════════════════════════════════════

PRIORITÀ ALTA (gap >20 dopo cleaning RUN 1):
  - a2a       → kept 4. Gap 16+. Cerca: site:reddit.com "A2A" recensione,
                "A2A energia" bolletta, "A2A luce", "A2A Click"
  - acea      → kept 1. Gap 19+. Cerca: site:reddit.com "Acea Energia"
                (escludi "Acea Ato"), "bolletta Acea Energia"
  - edison    → kept 0. Gap 20+. Cerca: site:reddit.com "Edison Energia"
                (escludi Thomas Edison), "Edison luce", "Edison gas"

PRIORITÀ MEDIA (gap 10-15):
  - illumia   → kept 8. Gap 12. Cerca: site:reddit.com "Illumia"
                recensione, "Illumia luce/gas"
  - hera      → kept 7. Gap 13. Cerca: site:reddit.com "Hera Comm"
                (escludi Hera Ambiente), "bolletta Hera"
  - sorgenia  → kept 4. Gap 16. Cerca: site:reddit.com "Sorgenia"
                recensione, "Sorgenia luce", "Next Energy Sorgenia"

PRIORITÀ BASSA (recupero):
  - estra     → kept 1. Gap 19. Cerca: site:reddit.com "Estra Energie"
                (escludi Estra Reti), "Estra luce/gas"

SKIP COMPLETO:
  - octopus   → 104 righe in RUN 1, già coperto + sheet MAIN OCTOPUS pieno
  - dolomiti  → 35 righe in RUN 1 (7 dopo cleaning, accettabile)
  - enel, plenitude, iren → Fase 1 chiusa, già in MAIN

═══════════════════════════════════════════════════════
FONTI DA USARE (ordine di priorità)
═══════════════════════════════════════════════════════

1. REDDIT (max priorità — recensioni più qualitative + URL stabili)
   Subreddit: r/italy, r/ItaliaPersonalFinance, r/finanzapersonale,
              r/bollette, r/sfoghi, r/casa_italia, r/Roma, r/Milano,
              r/Bologna, r/Torino, r/Napoli, r/Firenze
   Pattern query (sostituisci {f} = nome fornitore):
     site:reddit.com "{f}" recensione
     site:reddit.com "{f}" bolletta
     site:reddit.com "{f}" "mi trovo"
     site:reddit.com "{f}" "passato a"
     site:reddit.com "{f}" "ho cambiato"
     site:reddit.com "{f}" assistenza
     site:reddit.com "{f}" "da X mesi"
     site:reddit.com "{f}" "da X anni"
   Vai in profondità: leggi thread interi, comment_depth ≥ 3.

2. YOUTUBE (commenti su video di confronto/recensione)
   Cerca video italiani 2024+:
     "{f} recensione", "{f} opinioni", "miglior fornitore luce 2025",
     "fornitori energia confronto 2025", "passare a {f}", "switch a {f}"
   Leggi commenti dei video. SOLO commenti che menzionano "{f}" nel testo.

3. X (TWITTER) — se accessibile
   Cerca con e senza @-mention:
     "{f}" lang:it -filter:replies
     "@{handle_fornitore}" disservizio | bolletta
   Skip se Cloudflare blocca.

4. FACEBOOK gruppi pubblici (es. "Truffe Elettriche", "Bollette Pazze")
   Solo commenti che nominano "{f}" nel testo.

NON USARE: Trustpilot, Google Reviews, Trovaprezzi, Segugio, ConfrontaTariffe.

═══════════════════════════════════════════════════════
SCHEMA CSV (identico a RUN 1)
═══════════════════════════════════════════════════════

UTF-8, virgola, escape "":

  supplier,text,author,platform,source_url,date,notes

ESEMPIO BUONO (sorgenia.csv):
  sorgenia,"Sono cliente Sorgenia da 6 mesi e mi trovo bene. Tariffa fissa più bassa dell'incumbent precedente, l'app è chiara, assistenza via chat in 5 min.",MarcoR_82,reddit,https://www.reddit.com/r/bollette/comments/abc/comment/xyz,2025-09-12,thread su confronto fornitori 2025

ESEMPIO CATTIVO (NON SCRIVERE):
  sorgenia,"Mi dispiace, devo proprio dire che non conviene. È da un mese che sono passato a questa compagnia e 11 kWh mi sono costati...",user42,reddit,...,2025-08,FIRST Octopus BILL
  ↑ "sorgenia" non appare nel testo → REJECTED dalla REGOLA 1.

═══════════════════════════════════════════════════════
TARGET QUANTITATIVO RUN 2
═══════════════════════════════════════════════════════

Obiettivo TOTALE post-RUN2 per fornitore (somma RUN1+RUN2 dopo cleaning):
  ≥ 25 commenti che passano la REGOLA 1.

Quindi RUN 2 deve aggiungere (al netto dedup):
  - a2a: ≥ 21 nuovi commenti validi
  - acea: ≥ 24
  - edison: ≥ 25
  - illumia: ≥ 17
  - hera: ≥ 18
  - sorgenia: ≥ 21
  - estra: ≥ 24
  → Totale: ~150 nuovi commenti VALIDI

Se per un fornitore non riesci a trovare 25 commenti reali con nome
fornitore esplicito → STOP per quel fornitore, scrivi nel REPORT che la
visibilità social è troppo bassa. NON inventare. NON gonfiare con commenti
mislabeled.

═══════════════════════════════════════════════════════
OUTPUT FINALE
═══════════════════════════════════════════════════════

1. Append a CSV esistenti in `external_scraping/{supplier}.csv`.

2. Scrivi `external_scraping/REPORT_RUN2_kimi.md`:

   # RUN 2 Kimi — {data}

   ## Volume per fornitore (RUN 1 → RUN 2 → Totale)
   | Supplier | RUN1 | RUN2 nuovi | Dedup skip | Mislabel skip | Totale |
   | a2a | 4 | XX | YY | ZZ | NN |
   | ...

   ## Note metodologiche
   - Quante search per fornitore eseguite
   - Subreddit più produttivi
   - Fornitori con bassa visibilità (motivare)

   ## Auto-validazione
   Per ogni CSV scritto, riporta:
   - Numero righe
   - % righe con nome fornitore in text (deve essere 100%)
   - Esempio riga rappresentativa

═══════════════════════════════════════════════════════
INIZIA
═══════════════════════════════════════════════════════

1. Leggi i 7 file riferimento.
2. Inizia da `edison` (kept=0, gap massimo). Se lo finisci con ≥25 nuovi
   validi, hai dimostrato che il metodo funziona.
3. Procedi nell'ordine: edison → acea → a2a → sorgenia → estra → hera →
   illumia.
4. Aggiorna CSV man mano. Salva ogni 5 righe. Mai aspettare fine totale.
5. Quando finisci tutti i 7 → scrivi REPORT_RUN2_kimi.md e segnala "DONE".

REGOLA 1 È INVIOLABILE. Una sola riga senza nome fornitore nel testo →
RUN 2 fallisce.
```

---

## Note operative (Alessandro)

- Quando Kimi finisce → io rilancio `python3 scripts/10_clean_external.py` → ti aggiorno `SUMMARY_external.md`
- Se ancora gap → procediamo con Apify locale (€5 budget) o aspettiamo DeepSeek
- Skip `octopus` e `dolomiti` per RUN 2 anche se Kimi tenta — sono già OK
