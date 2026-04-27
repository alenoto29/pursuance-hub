# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/allaccio/contatore-esistente/
**Data analisi**: 2026-04-24
**Link pool version**: `data/link_pool.json` — mtime 2026-04-17 (7 giorni, OK < 30)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 8 medi | 5 bassi**

| Metric | Valore |
|---|---|
| Score italiano | 3.5 / 5 |
| Gulpease media (3 campioni) | 54.6 (target 55-70) |
| page_avg_ai | 0.9 |
| page_avg_spam | 9.1 |
| page_verdict heading | GREEN (con 1 H1 YELLOW) |

Pass 2 eseguiti: **P1 sì** (0 H2 RED/YELLOW → pass 2 filler/monotony), **P2 no** (finding al pass 1), **P3 no** (finding al pass 1), **P4 no** (count < 10 → obbligo proposte), **P5 no** (finding al pass 1).

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Enel Attivazione Contatore Esistente: la guida completa" | 55 | 7 | 0 | 30 | **YELLOW** | kw_stuffing density 0.57 |
| H2#1 "Subentro Enel con contatore già esistente: cosa fare" | 52 | 8 | 0 | 15 | GREEN | kw_heavy 0.38 |
| H2#2 "Prima attivazione Enel con contatore già installato: quando serve" | 65 | 9 | 0 | 0 | GREEN | — |
| H2#3 "Attivazione con contatore Enel già esistente: tutta la procedura completa" | 73 | 10 | 0 | 15 | GREEN | kw_heavy 0.40 |
| H2#4 "Che documenti sono necessari per un'attivazione se il contatore Enel è già esistente?" | 85 | 14 | 0 | 15 | GREEN | too_long 85ch |
| H2#5 "I costi del subentro con Enel se il contatore già esiste" | 56 | 11 | 0 | 0 | GREEN | — |
| H2#6 "Quanto ci vuole per un'attivazione con Enel se il contatore esiste già?" | 71 | 13 | 0 | 0 | GREEN | — |
| H2#7 "Subentro, Allaccio e voltura con Enel: cosa cambia?" | 51 | 8 | 10 | 0 | GREEN | double_structure |
| H2#8 "Valutazione Enel contro altri fornitori" | 39 | 5 | 0 | 0 | GREEN | — |
| H2#9 "Gestione del contatore Enel" | 27 | 4 | 0 | 15 | GREEN | kw_heavy 0.50 |
| H2#10 "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short |

### Aggregates
- page_avg_ai: 0.9 | page_avg_spam: 9.1 | page_verdict: GREEN
- repeated_h2_starter: nessuno (variety ok)
- H2#4 e H2#6 usano quasi la stessa formula interrogativa semantica ("…se il contatore Enel è già esistente/esiste già") → near-duplicate concettuale, **Medio**
- Hierarchy ok: H3 sotto H2#3 ("Come fare il subentro Enel online") e 3 H3 sotto H2#9

### Rewrite proposte

**H1 Original** (ai=0 spam=30 YELLOW, kw_stuffing):
"Enel Attivazione Contatore Esistente: la guida completa"
→ 4 token su 7 sono keyword primaria ("enel","attivazione","contatore","esistente") + filler "la guida completa" (AI-ish).

**H1 Rewrite** (ai=0 spam=10 GREEN):
"Attivare un contatore Enel già esistente: come fare e quanto costa"
- rimuove filler "la guida completa"
- aggiunge intento ricerca reale ("come fare", "quanto costa")
- keyword preservate, density scende sotto 50%

### Pass 2 (pagina con 0 H2 YELLOW/RED)
- **Filler subtle**: "la guida completa" in H1 (flag già dato) + "tutta la procedura completa" in H2#3 — ridondante, proposta H2#3 → "Procedura passo passo per attivare il contatore" (Basso)
- **Rhythm monotony**: 5 H2 su 10 usano la stessa struttura con "Enel" + "contatore" + "esistente/installato" → **Basso**, ripetizione lessicale
- **Topic drift**: H2#8 "Valutazione Enel contro altri fornitori" esce dal topic attivazione (drift verso comparazione generica) — **Medio**

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Costo indicativo subentro ~64€ | SOStariffe, Energia-Luce | ✓ Confermato | 64,51 € = 25,51 + 23 + 16 |
| 2 | Contributo fisso ARERA 25,51 € | fonti settore 2026 | ✓ | valore stabile multi-anno |
| 3 | Oneri amministrativi ~23 € | idem | ✓ | |
| 4 | Imposta di bollo 16 € | normativa DPR 642/72 | ✓ | |
| 5 | Tempi subentro 5-7 giorni lavorativi | ARERA TIV | ✓ | standard massimo 7gg |
| 6 | Numero verde Enel 800 900 860 | enel.it | ✓ Confermato | |
| 7 | Orari Enel 7:00-22:00 | enel.it | ✓ | tutti i giorni esclusi festivi |
| 8 | WhatsApp Enel +39 329 871 0714 | — | ⚠ Non confermato | non trovato su fonti ufficiali accessibili, **DA VERIFICARE** |
| 9 | Orari Papernest "lun-ven 9-20, sab 9-17:00" | papernest.it/contact/ LIVE | ⏰ **Obsoleto** | live dice "sab 9:00-17:30" (consulenti) — finding Medio |
| 10 | Prezzi subentro senza data validità esplicita | — | ⚠ | **Medio minimo** (gotcha #5 SKILL) — aggiungere "aggiornato ad aprile 2026" |
| 11 | Numero verde Enel: pagina NON cita il numero 140 (nuovo riferimento Enel Energia in transizione 2026) | enel.it / sostariffe | ⚠ **Obsoleto in arrivo** | Aggiungere nota "140 nuovo gratuito, 800 900 860 in transizione" — **Medio** |

---

## 3. Qualità Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease (media 3 campioni) | 54.6 | 55-70 | ⚠ OUT (2 campioni su 3 sotto soglia) |
| Avg sent len | 18.4 parole | 13-21 | ✓ |
| Registro | tu | tu | ✓ |
| Tono | informativo-pratico | informativo-pratico | ✓ |

Campioni Gulpease:
- Intro H1: 56.2 OK
- H2#3 primo paragrafo: 52.8 OUT (frasi tecniche con parole lunghe "distributore", "pratica", "anagrafici")
- H2#7 primo paragrafo: 54.7 OUT (vocaboli tecnici "subentro/allaccio/voltura")

### Grammatica
Nessun errore gravissimo rilevato sui paragrafi campionati. Controllo dedicato su intro + 3 paragrafi sotto-H2:
- OK concordanze, OK reggenze ("approfittare dell'offerta" non presente), OK pronomi.

### Sintassi
- H2#4 heading interrogativo con **soggetto nominale sfocato** ("un'attivazione se il contatore Enel è già esistente"): costruzione farraginosa, 14 parole. **Basso**, rewrite: "Quali documenti servono per attivare un contatore Enel già esistente?"
- Intro: 4 frasi, distribuzione S/M/L buona. OK.

### Ortografia
- Intro/H1 citati: "già" con accento grave OK.
- "circa 64€" nel testo: **spazio mancante tra numero e unità** (raccomandazione tipografica `64 €`) → **Basso**
- "Codice POD" con "Codice" maiuscolo nel body (una volta): coerente. OK.

### Coerenza
- Ripetizione concetto "contatore Enel già esistente/installato" martellante (9 H2 su 10 lo contengono): drift verso over-SEO → **Basso** stilistico
- Alternanza "subentro" / "attivazione" / "prima attivazione" — tecnicamente corretta (sono cose diverse) ma il lettore rischia di confonderle nei primi paragrafi → **Medio** (chiarire la distinzione in box riepilogativo all'inizio)

### Score: 3.5 / 5
Motivazione pesata: grammatica 30% × 4.5 + sintassi 25% × 3.5 + registro 15% × 5 + coerenza 15% × 3 + ritmo 15% × 3 = **3.67** arrotondato a **3.5**.
Penalizzazione principale: 2/3 campioni Gulpease fuori target + heading pattern monotono + H2#4 interrogativa pesante.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body: 10** (contando `/luce-gas/contatore/luce/pod/` una volta — 2 occorrenze con stesso target)
- **Count status: OK ≥ 10** (al limite; una delle due occorrenze POD è ridondante, target-diversity 9/10)
- Broken: 0 | Weak match: 0 | Generic anchors: 1 ("telefonicamente" per `/enel/numero-verde-contatti-assistenza/` — debole)
- Link density: ~0.3 / 100 parole (pagina ~3000 parole) — sotto range 1-3 → **Basso** (under-linking in termini di densità, nonostante count 10)

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "subentro con Enel" | /enel/subentro/ | 0.67 | OK | — |
| 2 | "telefonicamente" | /enel/numero-verde-contatti-assistenza/ | 0.00 | **Medio** | Anchor generico → sostituire con "numero verde Enel" |
| 3 | "offerta" | /enel/offerte/ | 1.00 token ma singolo → debole | Basso | Espandere in "offerta Enel" |
| 4 | "Codice POD" | /contatore/luce/pod/ | 1.00 | OK | — |
| 5 | "PDR" | /contatore/gas/pdr/ | 0.50 (1/2) | Basso | "codice PDR" completo |
| 6 | "Area Clienti Enel" | /enel/area-clienti/ | 1.00 | OK | — |
| 7 | "Allaccio con Enel" | /enel/allaccio/ | 1.00 | OK | — |
| 8 | "Voltura con Enel" | /enel/voltura/ | 1.00 | OK | — |
| 9 | "rimborsi Enel" | /enel/rimborso/ | 1.00 | OK | — |
| 10 | "POD" (seconda occorrenza) | /contatore/luce/pod/ | duplicato target#4 | **Medio** | Rimuovere o linkare `/contatore/luce/` invece |

### Proposte link (5 upgrade/aggiunte — count=10 borderline, target diversity 9)

| # | Anchor suggerito | Target | Match | Posizione |
|---|---|---|---|---|
| 1 | "contatore luce" (sostituto al POD duplicato) | /luce-gas/contatore/luce/ | 1.00 | Sotto H2#9 "Gestione del contatore Enel", paragrafo 1, frase 1 ("contatore Enel") |
| 2 | "prima attivazione luce" | /luce-gas/trasloco/prima-attivazione-luce/ (se nel pool, altrimenti /trasloco/allacciamento-contatore/luce/) | 0.80 | Sotto H2#2 "Prima attivazione Enel…", paragrafo 1, frase 1 |
| 3 | "differenza voltura e subentro" | /luce-gas/trasloco/voltura-subentro/ | 1.00 | Sotto H2#7 "Subentro, Allaccio e voltura…", paragrafo intro, prima menzione "subentro" |
| 4 | "scegliere la potenza del contatore" | /luce-gas/fornitori-energia-elettrica/enel/contatore/scegliere-potenza/ | 1.00 | Sotto H2#9 H3 "Come scegliere la potenza del contatore Enel", paragrafo 1 (self-link contestuale all'approfondimento) |
| 5 | "morosità del precedente intestatario" | /luce-gas/operazioni/cessazione-amministrativa/ (target correlato) | 0.60 | Sotto FAQ#1, risposta, prima menzione "morosità" |

### Cannibalization
Possibile sovrapposizione lieve con `/enel/subentro/` (H1 "Subentro Enel Energia: guida completa"): 3+ token condivisi ("subentro","enel","contatore"). Intent differenziato (questa pagina = *contatore esistente* come filtro, l'altra = subentro generico) → **flag leggero Basso**, monitorare SERP a 6 settimane.

---

## 5. CTA Consistency

### Intent H1
Primary intent: **Attivare** (H1 contiene "Attivazione Contatore Esistente" → utente vuole fare il subentro/prima attivazione).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn header | header | Papernest call |
| 2 | "Attiva gratis un'offerta in 5 minuti" | banner | inizio articolo | conversion |
| 3 | "Chiama Papernest e scopri le migliori offerte" | call-box | post-intro | 02 94 75 68 03 (assunto) |
| 4 | "Scopri le offerte più convenienti" | banner | mid-article | conversion |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | CTA #2 "Attiva gratis un'offerta in 5 minuti" promette attivazione in 5 min, ma la pagina stessa dichiara **5-7 giorni lavorativi** → **friction statement contradditoria** (rule C6) | **Critico** | Cambiare in "Attiva un'offerta Enel in pochi minuti con un consulente" (5 min = chiamata, non attivazione) |
| C2 | CTA #4 "Scopri le offerte più convenienti" è generica, non pertinente al topic "attivazione contatore" (rule C1) | Medio | "Confronta le offerte Enel per il tuo subentro" |
| C3 | Orari Papernest citati nel body ("lun-ven 9-20, sab 9-17:00") sono **datati rispetto a contact live** (sab 9:00-**17:30**) — gotcha #7 SKILL | **Medio** | Aggiornare a "sab 9:00-17:30" + distinguere consulenti vs servizio clienti |
| C4 | Telefono papernest non verificabile nel contenuto estratto (CTA #3 phone number non esposto letterale) | Basso | Verificare in-HTML sia `02 94 75 68 03` (numero live contact) |
| C5 | Nessuna mention di recesso/condizioni legali vicino al CTA conversion (rule C7) — offerta energia → obbligatorio almeno link a condizioni/dettaglio | Medio | Aggiungere riferimento "Termini e condizioni" sotto ogni banner |
| C6 | Mismatch numero Enel: pagina usa 800 900 860 ma 140 è il nuovo riferimento 2026 in transizione | Medio | Aggiungere nota "oppure 140, nuovo numero gratuito" |

### Verdict
**Misaligned ⚠** (Critico C1 + 3 Medi).

---

## Fix Prioritari (top 3 cross-pilastro)

1. **[Critico — P5]** CTA "Attiva gratis un'offerta in 5 minuti" confligge con la tempistica dichiarata nel body (5-7 giorni lavorativi). Riformulare in "Parla con un consulente in 5 minuti" o rimuovere il timing: frena conversioni perché copia contraddittoria.
2. **[Critico — P2]** Prezzi subentro (25,51 € / 23 € / 16 € / ~64,51 €) e orari Papernest citati senza data di validità e con sab 17:00 datato vs contact live 17:30. Aggiungere footer "Prezzi aggiornati ad aprile 2026" + correggere orario sabato.
3. **[Medio — P1 + P4]** H1 kw_stuffing YELLOW ("Enel Attivazione Contatore Esistente: la guida completa") + anchor "telefonicamente" generico. Riscrivere H1 in "Attivare un contatore Enel già esistente: come fare e quanto costa" + sostituire anchor con "numero verde Enel". Entrambi low-effort, alto impatto SEO/UX.

---

*Generato dalla skill page-checker v2 — 5 pilastri + anti-complacency pass documentato su P1.*
