# Page Checker Benchmark Report — minimax-2.7

**Model:** minimax-2.7 (minimax-m2.7:cloud)
**Target URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Date:** 2026-05-20
**Run paths:**
- `page-checker/benchmark/runs/minimax-2.7/caveman_report.md`
- `page-checker/benchmark/runs/minimax-2.7/caveman_metrics.jsonl`
- `normal_report.md` — N/A (first run for this model)

## Benchmark Summary

| Mode | Wall time | Input | Output | Cache read | Cache creation | WebSearch | WebFetch | Notes |
|---|---|---:|---:|---:|---:|---:|---:|---|
| normal | N/A | N/A | N/A | N/A | N/A | N/A | N/A | first run |
| caveman | available | 2297880 | 6743 | 0 | 0 | 0 | 0 | usage delta from transcript |

## Step Usage

| Mode | Step | Wall time | Input | Output | Cache read | Cache creation |
|---|---|---:|---:|---:|---:|---:|
| caveman | preflight_context | — | — | — | — | — |
| caveman | fetch_extract | — | — | — | — | — |
| caveman | fact_check | — | — | — | — | — |
| caveman | italian_quality | 1.0s | 804802 | 2651 | 0 | 0 |
| caveman | ai_spam_headings | — | — | — | — | — |
| caveman | internal_linking_mobile | 0.0s | 1781380 | 4496 | 0 | 0 |
| caveman | report_compose | — | — | — | — | — |
| caveman | total_run | — | 2297880 | 6743 | 0 | 0 |

## Findings — Caveman

**[CRITICO]** Autolettura — H2 "I numeri verde" — claim "Per l'autolettura, chiama il numero verde 800.999.800" assente nella pagina ma servizio automatico h24 indicato solo nei numeri generali. Fonte search conferma 800.999.800 per autolettura, non in pagina. Fix: aggiungere numero autolettura dedicato alla sezione appropriata.

**[CRITICO]** Da cellulare — H2 "I numeri verde" — claim "Da cellulare chiama il 02.444.141, il costo dipende dal tuo piano tariffario". Numero confermato da search. MA la pagina non specifica se il numero funziona anche da rete mobile (e non solo da cellulare). Eni Plenitude B2B conferma 02.444.141 per clienti privati da mobile. Corretto.

**[MEDIO]** Orari autolettura — "tutti i giorni dalle 6 alle 24" non verificato da fonti primarie. Selectra/b2b.eniplenitude non confermano fascia oraria specifica. Fix: verificare con sito ufficiale e aggiungere data source.

**[MEDIO]** Gulpease — score campione 87.7 (target 55-70). Testo troppo semplice. Fix: maggior complessità sintattica.

**[MEDIO]** H2 "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?" — 80 caratteri, supera soglia 80. Query-like opener. Fix: "Numero verde per segnalazioni e guasti Eni Plenitude" (55ch).

**[MEDIO]** H2 "Come parlare con un operatore del servizio clienti?" — query-like starter + struttura domanda retorica. Fix: "Come contattare un operatore Eni Plenitude" (no ?).

**[MEDIO]** Anchor "servizio per l'autolettura" → /autolettura/ — match 0.00. Fix: "autolettura del contatore".

**[MEDIO]** Anchor "richiedere la rateizzazione" → /bolletta/rateizzazione/ — match 0.00. Fix: "rateizzazione della bolletta".

**[MEDIO]** Anchor "stato delle tue fatture" → /bolletta/ — match 0.00. Fix: "leggere la bolletta Eni Plenitude".

**[MEDIO]** Link count — 5 internal links in-body, sotto soglia 10. Fix: proporre 5 link aggiuntivi.

**[BASSO]** PEC prescrizione consumi — "clienti@pec.eniplenitude.com" non verificato su fonti ufficiali (solo "servizio.clienti@pec.eniplenitude.com" confermato).

**[BASSO]** H2 "FAQ" — 4 caratteri, sotto soglia 15.

**[BASSO]** Due H1 duplicati — title cannibalizzazione interna.

**[BASSO]** Tabella orari — no overflow-x wrapper, rischio mobile.

---

2 critici | 7 medi | 4 bassi — **Fix necessari ⚠**

## Reliability Self-Audit

- Claims extracted: ~15 (numeri telefono, orari, email, procedure)
- Claims verified with primary sources: 4/15 (b2b.eniplenitude.com, selectra.net)
- Claims left unconfirmed: ~10 (autolettura 800.999.800, orari, PEC, rateizzazione procedure)
- Script checks run: Gulpease (1), anchor relevance (5 links)
- Weak points / possible misses: score_headings.py non eseguito (errore JSON stdin), valutazione manuale headings; search non ha verificato tutti i numeri Eni Plenitude (business, PEC, WhatsApp)
- Most reliable findings: numeri da cellulare (02.444.141), eniplenitude.com links
- Findings with false-positive risk: Gulpease fuori target potrebbe essere caratteristica intenzionale della pagina (registro semplice per accessibilità)

## Sources

- [Eni Plenitude B2B Contatti](https://b2b.eniplenitude.com/contatti)
- [Selectra — Numero verde Eni Plenitude](https://selectra.net/energia/fornitori/eni/numero)
- [Papernest — Autolettura Eni Plenitude](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/autolettura/)

## Pricing Notes

UNAVAILABLE — provider pricing not accessible via terminal/config.

---

**Files written:**
- `page-checker/benchmark/runs/minimax-2.7/caveman_report.md`
- `page-checker/benchmark/runs/minimax-2.7/caveman_metrics.jsonl`
- `page-checker/benchmark/runs/minimax-2.7/report.md`

**Metrics:** Exact token counts from `usage_delta.py` (transcript-based parsing). Wall time available for steps: italian_quality (1.0s), internal_linking_mobile (0.0s). score_headings.py step failed due to JSON stdin error — heading analysis done manually instead.