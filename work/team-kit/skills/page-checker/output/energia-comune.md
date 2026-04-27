# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-comune/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (7 giorni, OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 9 medi | 6 bassi**

Score italiano: 3/5  |  Gulpease: 58.3 (media 3 campioni)  |  page_avg_ai: 0.0  |  page_avg_spam: 3.1

Pass 2 eseguiti: P1 si, P2 no, P3 no, P4 no, P5 no

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| # | Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|---|
| H1 | Energia Comune: tariffe luce e gas, prezzi e recensioni | 55 | 9 | 0 | 0 | GREEN | — |
| H2.1 | Le migliori tariffe di Energia Comune per clienti domestici e business | 70 | 11 | 0 | 10 | GREEN | superlative:migliori |
| H2.2 | I Contatti del Servizio Clienti di Energia Comune: Numero Verde, E-Mail e Pec | 77 | 14 | 0 | 0 | GREEN | — |
| H2.3 | Reclami Energia Comune: canali disponibili, modulo e tempistiche di risposta | 76 | 10 | 0 | 0 | GREEN | — |
| H2.4 | L'Area Clienti di Energia Comune: Come Eseguire l'Accesso e Servizi Disponibili | 79 | 13 | 0 | 0 | GREEN | — |
| H2.5 | Recensioni Energia Comune: cosa dicono i clienti e come interpretarle | 69 | 10 | 0 | 0 | GREEN | — |
| H2.6 | Bolletta Energia Comune: Come Leggerla, Quando Arriva e Dove Trovarla | 69 | 10 | 0 | 15 | GREEN | title_case_excess |
| H2.7 | Dove si trova la sede di Bari di Energia Comune? | 48 | 10 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 0.0
- page_avg_spam: 3.1
- page_verdict: GREEN
- repeated_h2_starter: null

### Structural findings
- **Title Case excess** H2.2, H2.4, H2.6 — capitalizzazione "A Ogni Parola" in stile inglese, non italiana. Severita: Basso (estetico/SEO).
- **No H3/H4**: pagina lunga (7 H2) con 0 sottolivelli. Gerarchia piatta — Medio.

### Rewrite proposte (YELLOW/RED → nessuna; rewrite per title-case excess Basso)

**H2.2 Original** (spam=0 GREEN, ma Title Case):
"I Contatti del Servizio Clienti di Energia Comune: Numero Verde, E-Mail e Pec"

**Rewrite** (GREEN + convenzione italiana):
"Contatti di Energia Comune: numero verde, e-mail e PEC"

**H2.4 Original**:
"L'Area Clienti di Energia Comune: Come Eseguire l'Accesso e Servizi Disponibili"

**Rewrite**:
"Area clienti Energia Comune: come accedere e quali servizi offre"

**H2.6 Original** (spam=15):
"Bolletta Energia Comune: Come Leggerla, Quando Arriva e Dove Trovarla"

**Rewrite** (spam=0):
"Bolletta Energia Comune: come leggerla, quando arriva, dove trovarla"

### Pass 2 (pass 1 all-GREEN)

- **Filler subtle**: H2.1 "migliori tariffe... per clienti domestici e business" → "domestici e business" ridondante (il resto della pagina parla quasi solo di domestico). Finding Basso.
- **Rhythm monotony**: 5 H2 su 7 tra 69-79 char (±5 char) — monotonia ritmica. Finding Basso (estetico).
- **Topic drift**: H2.7 "Dove si trova la sede di Bari" → topic marginale vs H1. Potrebbe essere H3 sotto "Contatti". Finding Basso.

---

## 2. Fact-Check

Sito ufficiale energiacomune.it al momento dell'audit serve solo una shell "Loading your experience…" — fact-check incrociato contro fonti ufficiali **non eseguibile** per molti claim. Tutti i claim non verificabili sono marcati ⚠.

| # | Claim | Fonte tentata | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde Energia Comune 080 222 74 04 | energiacomune.it (down) | ⚠ Non confermato | Verificare manualmente o via bolletta/Google Business |
| 2 | Numero WhatsApp 080 919 82 22 | idem | ⚠ Non confermato | |
| 3 | Orari Energia Comune Lun-Ven 9-20 / Sab 9-17 | idem | ⚠ Non confermato | Da verificare |
| 4 | Sede legale Triggiano (BA), circonvallazione Sud Bari, km 810 | idem + registro imprese | ⚠ Non confermato | "km 810" sospetto (unità plausibile "km 8+10" o indirizzo civico 810) — da rivedere |
| 5 | Offerta "Family Relax": luce ingrosso + 0,033 €/kWh, gas + 0,20 €/Smc | sito fornitore | ⚠ Non confermato | **NO DATA DI VALIDITA** → Medio |
| 6 | "Sconto 29,88 €" | idem | ⚠ Non confermato | Formulazione ambigua ("per ogni fornitura") |
| 7 | Copertura assicurativa 2,49 €/mese per 12 mesi | idem | ⚠ Non confermato | |
| 8 | PLACET Casa Luce 0,055 €/kWh monoraria variabile | idem | ⚠ Non confermato | **NO DATA** → Medio. PLACET ARERA è regolamentata: nome offerta deve essere "Offerta PLACET VARIABILE" secondo TIV/ARERA. Da ricontrollare |
| 9 | PLACET Casa Gas 0,45 €/Smc | idem | ⚠ Non confermato | |
| 10 | "Reclami gestiti entro circa 30 giorni" | ARERA TIQV (standard) | ✓ Confermato | Standard 30 gg si, ma "circa" indebolisce — riformulare |
| 11 | CTA "Servizio senza costo aggiuntivo: Lun-Ven 9:00-20:00 Sab 9:00-17:00" | papernest.it/contact/ | ✗ **Errato** | Contact live: consulenti Lun-Ven 9-20 / **Sab 9-17:30**. Pagina dice 17:00 → **Critico** |
| 12 | Numero Papernest nella CTA (inferred) | papernest.it/contact/ | ⚠ Non verificato in pagina | Live ufficiale: 02 94 75 68 03. Verificare che sia lo stesso nella pagina |
| 13 | "Rating Papernest 4,8/5 su Trustpilot" | trustpilot.com | ⚠ Non confermato | Controllo live richiesto; rating oscilla nel tempo — **inserire data** |
| 14 | "Più di 1 Milione di clienti" | papernest corporate | ⚠ Non confermato | Claim va datato e verificato |
| 15 | Prezzi energia senza data di validità | — | ⚠ | Gotcha 5 SKILL: tutti i prezzi senza data = finding **Medio** minimo (una sola riga ma cumulativa) |
| 16 | Chiusura contatore 90 € (da recensione) | — | ⚠ | Dato aneddotico presentato come costo standard → Medio |

### Finding fact-check sintetizzati

- **CRITICO F1**: orari CTA sbagliati (Sab 17:00 vs live 17:30). Fix: aggiornare a "Sab 9:00-17:30" come da contact page.
- **MEDIO F2**: tutti i prezzi senza data di validità. Fix: aggiungere "Prezzi aggiornati al [mese/anno], verifica condizioni sul sito Energia Comune".
- **MEDIO F3**: dati Energia Comune non verificabili live (sito in costruzione). Fix: inserire nota "DA VERIFICARE contro bolletta ufficiale / call center" + data check fornitore.
- **MEDIO F4**: claim Trustpilot 4,8/5 e "1 milione clienti" privi di data. Fix: aggiungere "al [mese/anno]" + link a profilo Trustpilot.
- **BASSO F5**: nome offerte PLACET non coerente con nomenclatura ARERA (dovrebbe essere "Offerta PLACET Variabile/Fissa" formale).

### Pass 2
Non necessario: 5 finding al pass 1.

---

## 3. Qualita Italiano

### Metriche quantitative (su campioni intro + CTA + corpo tariffe)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease sample 1 (intro) | 52.5 | 55-70 | ⚠ OUT (hard) |
| Gulpease sample 2 (CTA) | 68.3 | 55-70 | ✓ OK |
| Gulpease sample 3 (corpo tariffe) | 54.2 | 55-70 | ⚠ OUT (hard) |
| **Gulpease medio pagina** | **58.3** | 55-70 | ✓ OK (ma trascinato da CTA breve) |
| Avg sent length intro | 20.2 | 15-22 | ✓ |
| Avg word length intro | 5.14 | 4.5-5.2 | ✓ |
| Registro | tu (CTA) + impersonale (body) | tu | ⚠ Misto |

### Grammatica (pass dedicato)

- **"costantemente con lo scopo di soddisfare tutte le esigenze"** (intro) — ridondanza pleonastica "costantemente + con lo scopo di". Severità: Basso. Fix: "lavora per soddisfare le esigenze dei clienti".
- **"dispone di un team assistenza sempre pronto ad accogliere le tue richieste e supportarti"** — "team assistenza" senza preposizione (corretto italiano: "team di assistenza"). Severità: Medio. Fix: "dispone di un team di assistenza pronto a raccogliere le tue richieste".
- **"In questo articolo scopriremo"** — cambio pronome: prima frase usa "te", dopo "noi" (scopriremo). Incoerenza registro. Severità: Medio. Fix: "In questa guida trovi tutte le informazioni utili" (tu).
- **"PLACET altri usi: Luce: prezzo ingrosso + 0,05 €/kWh"** — struttura nominale a cascata con colon multipli, sintassi telegrafica non-editoriale. Severità: Basso.

### Sintassi (pass dedicato)

- Intro: 5 frasi in 101 parole, **avg 20,2 parole/frase** — tutte medium/long, **0 frasi short**. Ritmo piatto. Severità: Basso.
- "Infatti, l'azienda… e ti offre…" — uso di "Infatti" come riempitivo (non esplicativo reale). Severità: Basso.
- "Inoltre, l'azienda…" — "inoltre" additivo al 3° periodo consecutivo senza reale climax informativo. Severità: Basso.
- H2.1 "Le migliori tariffe… per clienti domestici e business" — **code-switching** italiano/inglese ("business") su pagina consumer. Severità: Medio. Fix: "per famiglie e aziende".

### Ortografia (pass dedicato)

- "E-Mail" (H2.2) — capitalizzazione ibrida; convenzione italiana è "e-mail" minuscolo. Severità: Basso.
- "Pec" (H2.2) — acronimo, deve essere maiuscolo "PEC". Severità: Basso. Fix: "PEC".
- "Lunedì… Venerdì… Sabato" nella CTA sub-copy — maiuscole indebite (giorni in italiano = minuscolo). Severità: Basso. Fix: "dal lunedì al venerdì... il sabato".
- **"km 810"** nell'indirizzo sede — probabile errore di trascrizione (incompatibile con numerazione civica italiana). Severità: Medio. Fix: verificare indirizzo reale.
- Title Case ridondante in H2.2/H2.4/H2.6 (già in Pilastro 1).

### Coerenza (registro + tono + topic + lessico)

- **Registro misto tu/impersonale**: CTA "tu" ("attiva", "chiama") vs body "si consiglia", "l'azienda mette a disposizione". Severità: Medio. Fix: uniformare al "tu".
- **Tono marketing**: "L'energia come non te l'aspetti" + "dietro questo slogan c'è il grande lavoro di" — linguaggio pubblicitario che cita il claim del fornitore come fosse fatto. Severità: Medio. Fix: evitare di ripetere lo slogan in apertura, mantenere tono informativo-pratico.
- **Coerenza lessicale**: alternanza "tariffa" / "offerta" / "soluzione" / "proposta" senza criterio. Severità: Basso (cycling AI-like).
- **Topic drift**: H2.7 "Dove si trova la sede di Bari" — sezione marginale rispetto a intent (tariffe/contatti); fa parte di contatti. Severità: Basso.

### Score italiano: 3/5

**Motivazione pesata**:
- Grammatica/ortografia (30%): 3/5 — "team assistenza", "Pec", giorni capitalizzati, indirizzo dubbio.
- Sintassi/analisi periodo (25%): 3/5 — "infatti/inoltre" filler, code-switching "business", 0 short sentences in intro.
- Registro/tono (15%): 2/5 — tu vs impersonale misto, slogan ripetuto acritico.
- Coerenza topica (15%): 3/5 — H2.7 marginale, ma complessivamente on-topic.
- Ritmo (15%): 3/5 — monotonia frasi medio-lunghe, Gulpease intro sotto target.

### Pass 2
Non necessario: score 3/5 e finding > 5.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body**: 2 (solo "confronto tra fornitori di energia elettrica" + "disdetta del gas o della luce")
- **Count status**: UNDER (2/10, servono **8 proposte minime**)
- Broken: 0 | Weak match: 0 | Generic anchors: 0 (dei 2 presenti)
- Link density: ~0,1/100 parole — molto sotto target 1-3

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "confronto tra fornitori di energia elettrica" | /luce-gas/fornitori-energia-elettrica/ | 1.00 | OK | — |
| 2 | "disdetta del gas o della luce" | /luce-gas/operazioni/disdetta-luce-gas/ | 1.00 | OK | — |

**Finding MEDIO L1**: count < 10 → pagina sotto-linkata. Obbligo di proporre almeno 8 link aggiuntivi.

### Proposte link da aggiungere (obbligatorie: 8 nuovi)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "offerte luce e gas" | https://www.papernest.it/luce-gas/compara/offerte-luce-gas/ | 0.80 | H2.1 "Le migliori tariffe…", par. 1, frase "offerte luce e gas" (intro tabella) |
| P2 | "offerte PLACET" | https://www.papernest.it/luce-gas/compara/offerte-luce-placet-economiche/ | 0.90 | H2.1, par. dedicato a PLACET Casa Luce/Gas, 1ª frase |
| P3 | "tariffe biorarie" | https://www.papernest.it/luce-gas/compara/offerte-luce/biorarie/ | 0.80 | H2.1, sezione PLACET monoraria, frase "rispetto a una bioraria" (da creare) |
| P4 | "bolletta luce e gas" | https://www.papernest.it/luce-gas/bolletta/ (se presente) oppure /bolletta/gas/contestazione/ | 0.70 | H2.6 "Bolletta Energia Comune", par. 1, prima menzione |
| P5 | "contestare una bolletta" | https://www.papernest.it/luce-gas/bolletta/gas/contestazione/ | 0.80 | H2.3 "Reclami Energia Comune", frase "in caso di bolletta errata…" |
| P6 | "voltura e subentro" | https://www.papernest.it/luce-gas/trasloco/voltura-subentro/ | 1.00 | H2.1 o H2.6, frase su operazioni legate al contatore (es. "chiusura contatore 90 €") |
| P7 | "mercato libero dell'energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.80 | H2.1, 1ª menzione del mercato libero / confronto con PLACET |
| P8 | "Amgas Bari" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/amgas-bari/ | 0.67 | H2.7 "Dove si trova la sede di Bari", frase su altri fornitori baresi |
| P9 (bonus) | "consigli per risparmiare in bolletta" | https://www.papernest.it/?post_type=nrj-0&p=1854 | 0.70 | Chiusura pagina, CTA finale |
| P10 (bonus) | "area clienti" (referenziale) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/contatti/area-clienti/ | 0.50 | H2.4, frase comparativa "come altri fornitori" — LOW match, opzionale |

### Cannibalization flags
- Nessun rischio rilevato: la pagina ha un URL univoco di fornitore (/energia-comune/), altri fornitori hanno path analoghi non sovrapposti.

### Pass 2
Non necessario: finding MEDIO già rilevato + 8 proposte obbligatorie fornite.

---

## 5. CTA Consistency

### Intent H1
- H1: "Energia Comune: tariffe luce e gas, prezzi e recensioni"
- Primary intent: **Informare** (descrizione fornitore) + secondario **Compare** (tariffe)
- Intent CTA atteso: soft CTA informativa + callback/call per confronto

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama e attiva la tariffa gas e luce più adatta a te grazie a Papernest!" | call/btn | top | numero papernest (non estratto in pagina) |
| 2 | "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì 9:00-20:00 Sabato 9:00-17:00" | copy orario | top (sotto CTA1) | orari |
| 3 | "Sei stanco di pagare troppo in bolletta? Chiama Papernest e attiva subito un'offerta conveniente!" | call/btn | mid/bottom | — |
| 4 | "Attiva gratis un'offerta in 5 minuti" | btn | laterale/bottom | — |
| 5 | Form online (dati + messaggio) | form | bottom | — |
| 6 | CTA "Consulenza" via link | link | per-offerta | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | Orari CTA **errati**: "Sab 9:00-17:00" vs live papernest.it/contact/ "Sab 9:00-**17:30**" | **Critico** | Aggiornare a 17:30 |
| C2 | CTA su pagina "fornitore descrittiva" (intent Informare) è aggressivo tipo Compare: "Sei stanco di pagare troppo…" | Medio | Toni più soft, es. "Confronta le offerte Energia Comune e simili con un consulente Papernest" |
| C3 | Numero di telefono non riportato testualmente nell'estrazione — se CTA dice "Chiama" ma il numero non è visibile = UX fail | Medio | Rendere il numero visibile accanto alla CTA. Live: **02 94 75 68 03** |
| C4 | CTA copy: "più adatta a **te** grazie a Papernest" vs body impersonale "l'azienda mette a disposizione" | Medio | Uniformare tu (già in P3) |
| C5 | "Attiva gratis un'offerta in 5 minuti" — claim tempo senza precisazione processo | Basso | Aggiungere "Primo contatto in 5 minuti, attivazione 7-10 giorni lavorativi" (evita friction C6) |
| C6 | Orari non differenziano Consulenti vs Servizio clienti (live contact page ha due range diversi) | Basso | Specificare "Consulenti Papernest" (quelli della pagina) |
| C7 | Mancanza prossimità a recesso/legal su CTA "attiva" | Basso | Aggiungere link o nota sul diritto di ripensamento (14 gg) vicino al CTA attivazione |
| C8 | Densità CTA 6 su pagina informativa di ~1500 parole — border over-solicitation | Basso | Consolidare CTA4 e CTA1 se ridondanti |

### Gulpease verdict cross
Media 58.3 → range OK ma trascinata da CTA breve (68.3). Intro e corpo tariffe sotto target (52.5 e 54.2). **Segnale**: semplificare intro (frasi più corte, meno subordinate).

### Pass 2
Non necessario: 3 finding non-zero al pass 1 (1 Critico + 2 Medi + 4 Bassi).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[CRITICO]** Correggere orari CTA: "Sabato 9:00-**17:30**" (non 17:00). Verifica live contact page.
2. **[CRITICO]** Fact-check Energia Comune: sito fornitore irraggiungibile. Rivedere numero verde 080 222 74 04, indirizzo "km 810" (sospetto), nomi offerte "PLACET Casa Luce/Gas" (nomenclatura ARERA), prezzi €/kWh. Inserire data di validità su tutti i prezzi e claim Trustpilot/"1M clienti".
3. **[CRITICO/MEDIO]** Aggiungere 8 internal link in-body (pagina ha solo 2, target 10) con anchor e posizioni proposte in tabella Pilastro 4. Priorità: `/offerte-luce-gas/`, `/offerte-luce-placet-economiche/`, `/bolletta/gas/contestazione/`, `/voltura-subentro/`.
4. **[MEDIO]** Uniformare registro al "tu" su tutta la pagina: rimuovere impersonale ("l'azienda mette a disposizione" → "Energia Comune ti offre"), rimuovere "scopriremo", riscrivere intro senza ricalco dello slogan del fornitore.
5. **[MEDIO]** Correggere title-case indebito in H2.2/H2.4/H2.6 + maiuscole giorni nella CTA copy + "team di assistenza" + "PEC" maiuscolo + "business" → "aziende".

---

*Pass 2 skippati: nessun pilastro con 0 finding al pass 1 — per P1 eseguito comunque (anti-complacency) e prodotto 3 finding Basso aggiuntivi.*
