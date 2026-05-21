# Page Checker — Caveman Ultra Report

**Target:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Date:** 2026-05-20

---

**[MEDIO]** Numero internazionale non confermato da fonte primaria — H2 "I numeri verde", claim "+39 02.444.141" — fonte ufficiale `eniplenitude.com/contatti` non elenca numero per estero. Alcune fonti secondarie riportano +39 02.8967.4181. Fix: cercare conferma su fonte primaria o rimuovere claim non verificato. Confidence: medium.
Evidence: `eniplenitude.com/contatti` — zero riferimenti a numero internazionale.
Pillar: fact_check | Verdict: ⚠ Non confermato

**[MEDIO]** PEC elencate ma assenti da pagina contatti/segnalazioni ufficiale — H2 "Gli altri contatti: PEC, area clienti, app" — `servizio.clienti@pec.eniplenitude.com`, `clienti@pec.eniplenitude.com` non compaiono su `eniplenitude.com/contatti` né su `eniplenitude.com/info/segnalazione-eni-come-inviare`. Sito ufficiale spinge web form. PEC probabilmente ancora valide ma prominence ufficiale ridotta. Fix: verificare validità attuale o linkare pagina ufficiale segnalazioni. Confidence: medium.
Evidence: `eniplenitude.com/info/segnalazione-eni-come-inviare` — zero PEC, solo web form.
Pillar: fact_check | Verdict: ~ Approssimato

**[MEDIO]** Solo 6 link interni in-body (target ≥10) — intera pagina — contati 6 link interni escludendo footer/breadcrumb/nav. Mancano 4+. Proposte:
- Eni Plenitude: tutto ciò che c'è da sapere → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/` — sotto H2 "I numeri verde"
- Recensioni Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/recensioni/` — sotto H2 FAQ
- Subentro Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/subentro/` — sotto H2 FAQ
- Offerte Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/` — sotto H2 "Come parlare con un operatore"
- Eni Plenitude Business → `/luce-gas/business/eni-plenitude/` — sotto H2 "I numeri verde", menzione numeri business
Fix: aggiungere 4+ link da pool. Confidence: high.
Evidence: script count + `link_pool.json` (42 Eni Plenitude entries).
Pillar: internal_linking

**[BASSO]** Gulpease campione 3 fuori target — sezione "Quando conviene chiamare il centralino" — indice 52.8 (target 55-70). Frasi troppo lunghe (media 20.5 parole/frase). Fix: spezzare frasi, ridurre subordinazione. Confidence: high.
Evidence: `compute_gulpease.py` output: words=82, sentences=4, avg_sent_len=20.5.
Pillar: italian_quality

**[BASSO]** H2 "Quanto costa chiamare Eni Plenitude?" spam_score 45 (YELLOW) — title_case_excess + kw_heavy density 0.40. Fix: lowercase "chiamare". Confidence: high.
Evidence: `score_headings.py` — reasons: title_case_excess, kw_heavy:density=0.40.
Pillar: ai_spam_headings

**[BASSO]** H2 "FAQ" — 3 caratteri, too_short per screen reader. Fix: espandere a "Domande frequenti su Eni Plenitude". Confidence: high.
Evidence: `score_headings.py` — too_short:3ch.
Pillar: ai_spam_headings

**[BASSO]** Nessun riferimento normativo (ARERA, MIMIT, delibere) — intera pagina — pagina contatti senza riferimenti a diritti consumatore (Delibera ARERA 426/2020, testo unico recesso, ecc.). Fix: aggiungere box "I tuoi diritti" con link a fonte ufficiale ARERA. Confidence: high.
Evidence: scansione completa pagina — zero occorrenze ARERA/MIMIT/delibera.
Pillar: fact_check | Verdict: ⚠ Non confermato (assenza)

**[BASSO]** Tabella disponibilità operatori senza wrapper responsive — H2 "Quando conviene chiamare" — tabella 7 colonne × 6 righe. Su mobile ≤375px rischio scroll orizzontale. Fix: wrapper `overflow-x:auto` o riprogettare in stacked layout. Confidence: medium.
Evidence: ispezione struttura (tabella giorno × fascia oraria, 7 colonne).
Pillar: mobile_ux

**[BASSO]** Anchor "entrerai in contatto è E-Distribuzione" sintatticamente debole — H2 "Esiste un numero verde per inviare una segnalazione". Fix: "contattare E-Distribuzione per guasti alla rete". Confidence: high.
Evidence: page excerpt.
Pillar: internal_linking

---
2 critici (0 reale — max severity MEDIO) | 3 medi | 6 bassi — Verdetto: Da revisionare ✗

**Nota severity massima:** nessun CRITICO. Massima severity = MEDIO (fact-check international number, PEC non su fonte primaria, link in-body insufficienti).

**Fonti:**
- [Contatti Eni Plenitude](https://eniplenitude.com/contatti)
- [Segnalazioni Eni Plenitude](https://eniplenitude.com/info/segnalazione-eni-come-inviare)
- [Telefonate Sospette Plenitude](https://eniplenitude.com/info/telefonate-sospette)
- [Guida al Cliente Plenitude](https://eniplenitude.com/info/guida-al-cliente)
