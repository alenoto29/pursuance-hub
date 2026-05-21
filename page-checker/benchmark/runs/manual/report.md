# Page Checker Report — Hera Comm Numero Verde Contatti Assistenza

**Target:** `input/intro.html` + `input/testo.html` (Hera Comm contatti papernest.it)
**Date:** 2026-05-21
**Model:** v4pro (caveman full)

---

**[CRITICO]** Rateizzazione: "60 giorni" errato — H2 "💰 Contratti, bollette e costi", dettaglio "Requisiti da soddisfare" — Il contratto ufficiale Hera Comm (Art. 8.9 CGC) fissa il termine a **10 giorni** dalla scadenza bolletta, non 60. I 60 giorni si riferiscono alla rettifica di fatturazione (Art. 20.2), contesto diverso. Rischio disinformazione: utente che legge "60 giorni" perde il diritto alla rateizzazione. Fix: sostituire "scaduta da più di 60 giorni" con "scaduta da più di 10 giorni" e linkare fonte ufficiale.

**[CRITICO]** Rateizzazione: struttura inventata — stessa sezione, "Che struttura ha il piano rateale" — Il testo descrive "massimo 3 rate mensili", scadenze differenziate (5gg bollettino / 20gg SDD), e "2 piani per bollettino, 3 per SDD". I termini ufficiali (Art. 8.9 CGC) dicono: prima rata 50% (o 1/3), durata massima **10 mesi**, interessi TUR BCE. Non c'è traccia delle scadenze differenziate né del limite 2/3 piani. Fix: riscrivere la sezione basandosi sul contratto ufficiale Hera Comm o rimuovere i dettagli non verificabili.

**[CRITICO]** CAP Bari errato — H2 "🕒 Orari, giorni e contatti", tabella sportelli, riga "Hera Bari" — CAP 71025 = **San Giovanni Rotondo (FG)**, non Bari. CAP Bari = 70121–70132. Indirizzo fuorviante. Fix: verificare indirizzo corretto dello sportello e aggiornare CAP.

**[CRITICO]** Email con punto finale — intro.html, tabella contatti, riga "E-mail famiglie" — `clienti.famiglie@gruppohera.it.` ha un punto dopo `.it` che invaliderebbe un mailto link. Fix: rimuovere il punto finale.

**[MEDIO]** Ultima Istanza 2023–2025: info obsoleta — H2 "🕒 Orari", dettaglio "Cos'è il servizio di ultima istanza" — Il periodo FUI 1/10/2023–30/9/2025 è scaduto. L'asta FUI GAS 2025/2027 è stata assegnata ad altri operatori (Enel, A2A). **Hera non ha vinto lotti** nella nuova gara. Il claim "Hera Comm è l'esercente designato" non è più valido. Fix: aggiornare con esito asta 2025/2027 o rimuovere la sezione.

**[MEDIO]** Gulpease fuori target — corpo pagina — 2 campioni su 3 fuori range 55-70 (76.0 troppo facile, 54.0 troppo difficile). Testo non uniforme: alterna periodi brevi e tecnici. Fix: livellare complessità, spezzare periodi lunghi (>25 parole) nella sezione rateizzazione e ultima istanza.

**[MEDIO]** Internal linking al minimo — tutta la pagina — Esattamente 10 link in-body papernest.it. Nessun buffer. Se un link si rompe, si scende sotto soglia. Fix: aggiungere 2-3 link a pagine correlate (es. "offerte Hera Comm", "recensioni Hera").

**[BASSO]** "autoritá" accento acuto — H2 "💰 Contratti", dettaglio "Sono moroso" — "Come definito dall'autoritá ARERA" usa accento acuto (á) invece di grave (à). Fix: `autorità`.

**[BASSO]** H1 flagged RED (title_case_excess + kw_stuffing) — score_headings.py — L'H1 "Hera Comm Numero Verde Contatti Assistenza" matcha esattamente il primary_keyword, triggering `kw_stuffing:density=1.00`. Falso positivo (è il title tag della pagina), ma indica keyword nel titolo troppo verbatim. Fix: nessuno necessario, ma verificare che il title tag HTML sia identico.

**[BASSO]** Formato telefoni con punto — tutte le tabelle contatti — Notazione `800.999.500` (punto stile inglese) invece di `800 999 500` (spazio stile italiano). Non è un errore funzionale ma viola la convenzione italiana. Papernest lo usa come standard; da valutare se uniformare.

---

4 critici | 3 medi | 3 bassi — **Verdetto: Da revisionare ✗**

## Fonti
- [Contatti Hera Comm ufficiali](https://heracomm.gruppohera.it/contatti)
- [Servizio Ultima Istanza Gas Hera Comm](https://heracomm.gruppohera.it/servizio-ultima-istanza-gas)
- [CGC Hera Comm — Art. 8.9 Rateizzazione](https://heracomm.gruppohera.it/documents/83408/0/Condizioni+generali+di+contratto_clienti+domestici+non+vulnerabili+%281%29.pdf)
- [Esito FUI GAS 2025/2027 — Hera nessun lotto](https://www.websim.it/notizie/blue-chip/italia/hera-ad-hera-nessun-lotto-nell-asta-fui-per-il-2025-2027-20250915051516/)
- [CAP Bari ufficiali](https://www.nonsolocap.it/cap/bari/)
- [Diario dei Consumi Hera Comm](https://heracomm.gruppohera.it/casa/soluzioni-sostenibili/diario-consumi)
- [GenHERAZIONI programma fedeltà](https://heracomm.gruppohera.it/news/genherazioni-il-nuovo-programma-del-gruppo-hera-che-premia-le-azioni-sostenibili)
