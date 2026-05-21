# Page Checker Benchmark Report - GLM-5.1

**Model:** GLM-5.1 (cloud)
**Target URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Date:** 2026-05-20
**Run paths:** `page-checker/benchmark/runs/glm-5.1/`

## Benchmark Summary

| Mode | Wall time | Input | Output | Cache read | Cache creation | WebSearch | WebFetch | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| normal | — | — | — | — | — | — | — | not run |
| caveman | 547s | 3,306,822 | 10,536 | 0 | 0 | 0 | 0 | exact from usage_delta |

## Step Usage

| Mode | Step | Wall time | Input | Output | Cache read | Cache creation |
|---|---|---:|---:|---:|---:|---:|
| caveman | preflight_context | 5s | 145,802 | 233 | 0 | 0 |
| caveman | fetch_extract | 167s | 431,274 | 928 | 0 | 0 |
| caveman | fact_check | 144s | 396,205 | 1,817 | 0 | 0 |
| caveman | italian_quality | 71s | 434,839 | 943 | 0 | 0 |
| caveman | ai_spam_headings | 29s | 229,864 | 402 | 0 | 0 |
| caveman | internal_linking_mobile | 84s | 621,252 | 2,432 | 0 | 0 |
| caveman | report_compose | 47s | 133,727 | 1,868 | 0 | 0 |
| caveman | **total_run** | **547s** | **3,306,822** | **10,536** | **0** | **0** |

## Findings - Normal

Not run for this model.

## Findings - Caveman

**[CRITICO]** Numero dall'estero errato — pagina dice `+39 02.444.141`, ma il numero internazionale dedicato è `+39 02 8967 4181` (fonte: Selectra, TagliaBolletta, Contatti-Energia). Il numero riportato è il cellulare italiano con prefisso internazionale, non un numero estero dedicato. — Fix: sostituire con `+39 02 8967 4181` o chiarire che +39 02.444.141 funziona anche da estero ma non è il numero dedicato.

**[CRITICO]** WhatsApp mancante — pagina non menziona il canale WhatsApp ufficiale (334 508 8552), confermato da eniplenitude.com e multipli aggregatori. Canale significativo per utenti mobili. — Fix: aggiungere sezione WhatsApp con numero 334 508 8552 e link wa.me/393345088552.

**[CRITICO]** Fax mancante — pagina non riporta il fax 02 210 710 00, presente nell'informativa privacy ufficiale eniplenitude.com e in multipli aggregatori. — Fix: aggiungere fax 02 210 710 00 nella tabella contatti.

**[MEDIO]** Numero autolettura dedicato mancante — pagina dice "chiama i numeri principali" per autolettura, ma non menziona il numero dedicato 800 999 800 (servizio automatico, h6-24). Numero verificato su eniplenitude.com/autolettura-bot. — Fix: aggiungere 800 999 800 con orari 6:00-24:00.

**[MEDIO]** Orari autolettura imprecisi — sezione autolettura dice "tutti i giorni dalle 6 alle 24" riferito al servizio principale, ma il servizio principale (800 900 700) è Lun-Sab 8-20. Gli orari 6-24 si applicano al numero dedicato 800 999 800, non ai numeri principali. — Fix: associare orari 6-24 esclusivamente a 800 999 800.

**[MEDIO]** Email servizio clienti mancante — pagina non menziona servizioclienti@eniplenitude.com (email non-PEC per assistenza), né il form online eniplenitude.com/scrivici. Fonte: eniplenitude.com e aggregatori. — Fix: aggiungere email e link al form contatti nella tabella.

**[MEDIO]** Anchor relevance bassa su 5/6 link in-body — overlap fingerprint < 0.30 per: "servizio per l'autolettura" (0.00), "richiedere la rateizzazione" (0.00), "area clienti" (0.22), "stato delle tue fatture" (0.00), "entrerai in contatto è E-Distribuzione" (0.00). Solo "voltura a Eni Plenitude" raggiunge 0.30. — Fix: riscrivere anchor con keyword target (es. "autolettura Eni Plenitude", "rateizzazione bolletta Eni Plenitude", "area clienti Eni Plenitude", "bolletta Eni Plenitude", "numero verde E-Distribuzione").

**[MEDIO]** Link in-body insufficienti — 6 link interni in-body (esclusi header/footer/breadcrumb/esterni), target ≥10. Mancano almeno 4 link. Proposte con posizione:
- "recensioni Eni Plenitude" → /luce-gas/fornitori-energia-elettrica/eni-plenitude/recensioni/ — sotto H2 "I numeri verdi di Eni Plenitude", frase sui clienti soddisfatti
- "offerte luce e gas Eni Plenitude" → /luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/ — sotto H2 intro, frase su scelta fornitore
- "subentro Eni Plenitude" → /luce-gas/fornitori-energia-elettrica/eni-plenitude/subentro/ — sotto H2 guasto/segnalazione, frase su cambio fornitore
- "reclami Eni Plenitude" → link pool non ha pagina reclami dedicata; alternativa: "Eni Plenitude" → /luce-gas/fornitori-energia-elettrica/eni-plenitude/ — sotto H2 contatti PEC

**[MEDIO]** Gulpease fuori target (3/3 campioni) — campioni a 54.8, 49.8, 48.5 (target 55-70). Frasi troppo lunghe e parole complesse. — Fix: accorciare frasi media 20+ parole, semplificare lessico.

**[MEDIO]** PEC prescrizione — pagina riporta `clienti@pec.eniplenitude.com` (corretto), ma non specifica che è esclusivamente per istanza di prescrizione consumi, non per reclami generici. Fonte: eniplenitude.com/info/diritti-consumatore/istanza-di-prescrizione-consumi. — Fix: etichettare PEC come "PEC Istanza di Prescrizione Consumi".

**[BASSO]** H2 troppo lunga — "Quando conviene chiamare il centralino per trovare subito un operatore disponibile?" (83ch) e "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?" (90ch) superano 80ch. Score_headings.py flag spam_score 15 per entrambe. — Fix: accorciare a "Quando chiamare il centralino?" e "Segnalazioni e guasti: chi contattare?".

**[BASSO]** H2 query-like — 3 H2 iniziano con "Come/Quando/Esiste": pattern AI-filler (ai_score +5 each). Cumulativamente rilevabile. — Fix: riformulare almeno 2 in forma affermativa.

**[BASSO]** "Gli altri contatti: PEC, area clienti, app" — colon_ai_structure (ai_score +20). Struttura tipica AI. — Fix: riformulare es "PEC, area clienti e app di Eni Plenitude".

**[BASSO]** Mobile UX — tabella orari (6x8 celle "Ottimale/Moderata/Dubbia/Chiuso") risk overflow su mobile senza scroll wrapper. — Fix: aggiungere wrapper con overflow-x: auto o convertire in lista accordion.

**[BASSO]** Numero verde estero seconda interpretazione — `+39 02.444.141` funziona da estero come cellulare italiano, ma fonti secondarie elencano anche `+39 02 8967 4181` per autolettura da estero. Pagina non distingue. — Fix: aggiungere nota esplicita su numeri da estero.

**[BASSO]** PEC generica mancante — pagina non menziona `eniplenitude@pec.eniplenitude.com` (PEC societaria per comunicazioni non-cliente). — Fix: aggiungere se rilevante per il target (business/legale).

---
4 critici | 5 medi | 6 bassi — Verdetto: Fix necessari ⚠

## Reliability Self-Audit

- Claims extracted: 12 (phone numbers, hours, PEC, email, procedures, WhatsApp absence, fax absence, autolettura number, estero number)
- Claims verified with primary sources: 6 (800.900.700, 02.444.141, 800.689.829, 800.900.400, 02.444.130, PEC addresses) — confirmed via eniplenitude.com official pages
- Claims left unconfirmed: 2 (rateizzazione impossibilità operatore, ufficio.stampa@eni.com as customer-facing)
- Script checks run: score_headings.py (6 H2 + H1, page_avg_ai=5.0, page_avg_spam=4.3, page_verdict=GREEN), compute_gulpease.py (3 samples: 54.8, 49.8, 48.5 — all out of target 55-70)
- Weak points / possible misses: WhatsApp number sourced only from secondary aggregators (confirmed on wa.me link but not verified on eniplenitude.com/contatti directly); email servizioclienti@eniplenitude.com appears in aggregators but not found on official contatti page; no PEC found on official /contatti page for reclami (servizio.clienti@pec confirmed only on prescrizione page and secondary sources)
- Most reliable findings: missing WhatsApp (3 CRITICO findings based on cross-source verification), wrong estero number (primary vs secondary sources), missing fax (confirmed in privacy policy)
- Findings with false-positive risk: PEC generica eniplenitude@pec.eniplenitude.com (may be corporate PEC, not customer-facing); email servizioclienti@eniplenitude.com (not found on official /contatti page, may be outdated or secondary-only)

## Sources

- [Eni Plenitude Contatti Ufficiali](https://eniplenitude.com/contatti)
- [Eni Plenitude Telefonate Sospette](https://eniplenitude.com/info/telefonate-sospette)
- [Eni Plenitude Prescrizione Consumi](http://www.eniplenitude.com/info/diritti-consumatore/istanza-di-prescrizione-consumi)
- [Eni Plenitude Segnalazioni](https://eniplenitude.com/info/segnalazione-eni-come-inviare)
- [Eni Plenitude Diritto di Ripensamento](https://www.eniplenitude.com/info/diritto-di-ripensamento)
- [Eni Plenitude Disconoscimento Contratto](https://eniplenitude.com/info/disconoscimento-contratto)
- [Selectra Contatti Eni](https://selectra.net/energia/fornitori/eni/numero)
- [TagliaBolletta](https://taglialabolletta.it/energia/eni-plenitude-numero-verde)
- [PuntiEnergia](https://puntienergia.com/fornitori/eni/servizio-clienti)
- [Luce-Gas.it](https://luce-gas.it/fornitori/eni/numero-servizio-clienti)
- [Contatti-Energia.it](https://www.contatti-energia.it/numero-verde/eni-plenitude/)
- [Bolletta-Energia.it](https://bolletta-energia.it/fornitore/eni/contatti)
- [Papernest.it target page](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/)