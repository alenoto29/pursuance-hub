# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: `data/link_pool.json` — 2026-04-17 (7 giorni, OK)
**Verdetto**: **Fix necessari** ⚠

---

## Riepilogo

**2 critici | 6 medi | 5 bassi**

Score italiano: 3.5/5  |  Gulpease medio (4 campioni): 55.75  |  page_avg_ai: 0.8  |  page_avg_spam: 2.5

Pass 2 eseguiti: P1 **si** (heading tutto GREEN), P2 **no** (findings al pass 1), P3 **no**, P4 **no**, P5 **no** (findings al pass 1)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Numero verde Enel da fisso e mobile per assistenza clienti, voltura e reclami" | 77 | 13 | 0 | 0 | GREEN | — |
| H2 #1: "I numeri verde di Enel Energia per assistenza sulla fornitura" | 61 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "Quali sono gli orari di maggiore disponibilità del centralino?" | 62 | 9 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Qual è il numero verde per i clienti del mercato tutelato?" | 58 | 11 | 0 | 0 | GREEN | — |
| H2 #4: "Esiste un numero di Enel per segnalare un problema al contatore o alla rete elettrica?" | 86 | 15 | 0 | 15 | GREEN | too_long:86ch |
| H2 #5: "Truffe telefoniche: come riconoscerle e tutelarsi" | 49 | 6 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 0.8
- page_avg_spam: 2.5
- page_verdict: GREEN
- repeated_h2_starter: null

### Pass 2 — anti-complacency (eseguito perché P1 all-GREEN)

- **Subtle filler**: H3 "Approfondimenti utili su Enel Energia" → filler generico SEO (`approfondimenti utili` = formula boilerplate). **Finding Basso**, rewrite: "Guide correlate: voltura, fasce orarie e area clienti Enel".
- **Rhythm monotony**: H2 variano 49-86 char (range 37ch) → OK.
- **Topic drift**: H2 #5 "Truffe telefoniche" va fuori-intent (pagina è "numero verde", le truffe sono collaterali). Resta accettabile come ultima sezione, ma la sua presenza dilata il topic. **Finding Basso** — valutare spostamento a pagina `/truffe-come-evitare/` già esistente.
- **H2 #4 troppo lungo** (86ch) → **Finding Basso** (già flaggato da spam=15): accorciare. Rewrite proposto: "Guasti al contatore o alla rete: chi contattare?" (50ch).
- **Plurale "numeri verde"** (H2 #1): la forma corretta nell'uso lessicografico italiano è "numeri verdi" (aggettivo concorda) → **Finding Basso**. Rewrite: "I numeri verdi di Enel Energia per assistenza sulla fornitura".

### Rewrite proposte

**Original** H2 #4 (ai=0 spam=15 GREEN ma too_long):
"Esiste un numero di Enel per segnalare un problema al contatore o alla rete elettrica?"
**Rewrite** (ai=0 spam=0 GREEN): "Guasti al contatore o alla rete: chi contattare?"

**Original** H2 #1 (lessicale):
"I numeri verde di Enel Energia per assistenza sulla fornitura"
**Rewrite**: "I numeri verdi di Enel Energia per assistenza sulla fornitura"

---

## 2. Fact-Check

| # | Claim | Fonte verifica | Stato | Note |
|---|---|---|---|---|
| 1 | Numero 140 gratuito fisso/mobile | enel.it/it-it/assistenza | ✓ | Confermato. |
| 2 | Orario 140: "dalle 7:00 alle 22:00" (corpo testo) | enel.it/it-it/assistenza | ✓ | Confermato (Lun-Dom 7-22, festività escluse). |
| 3 | 800.900.860 ancora attivo in transizione | enel.it | ⚠ | Enel sito ufficiale non lo menziona più: verifica stato attuale (potrebbe essere già dismesso). |
| 4 | Numero SEN 800.900.800 mercato tutelato | enel.it / arera.it | ✓ | Numero storico del Servizio Elettrico Nazionale, corretto. |
| 5 | E-Distribuzione 803.500 attivo 24/24 per guasti | e-distribuzione.it | ✓ | Confermato (storicamente stabile). |
| 6 | "02.911.55.155" come numero internazionale E-Distribuzione | e-distribuzione.it | ⚠ | Da verificare: il numero dall'estero ufficiale E-Distribuzione è +39 02 3901 3000 (da controllare). |
| 7 | Autolettura 800.900.837 | enel.it | ⚠ | Numero storico, da verificare validità 2026. |
| 8 | Cambiamento 140 voluto dal MIMIT | mimit.gov.it | ⚠ | Non confermato: il piano "Risorse di numerazione" è di AGCOM, non MIMIT. **Possibile errore fattuale**. |
| 9 | Business Enel 800 069 419 (presente su enel.it) NON citato | enel.it | ⚠ | Finding: pagina copre solo domestico, business completamente assente. |
| 10 | **FAQ**: "numero verde Enel 140 per caldaia attivo 7 giorni su 7 dalle 8:00 alle 21:00" | — | ✗ | **CONTRADDICE** corpo pagina (7:00-22:00 festività escluse). Inoltre il 140 non è dedicato a caldaie: Enel Servizio Caldaie ha canali separati. **CRITICO**. |

### Pass 2 (non eseguito — findings presenti al pass 1)

---

## 3. Qualità Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease medio (4 campioni) | 55.75 | 55-70 | ⚠ borderline |
| Sample 1 (intro) | 67.0 | 55-70 | ✓ |
| Sample 2 (orari) | 46.5 | 55-70 | ✗ hard |
| Sample 3 (truffe) | 50.3 | 55-70 | ✗ hard |
| Sample 4 (E-Distribuzione) | 59.2 | 55-70 | ✓ |
| Registro | tu ma con ibridi impersonali | tu | ⚠ |
| Banda complessiva | easy/hard mista | easy | ⚠ |

### Grammatica (pass dedicato)

- **"associatogli erroneamente"** (sezione E-Distribuzione): enclitico pesante + reggenza dubbia (associare a → "associato ad esso"). **Finding Basso**, correzione: "spesso associato erroneamente a Enel".
- **"onde evitare di rimanere in attesa"**: costruzione con `onde + infinito` = registro burocratico, fuori tono papernest. **Finding Medio**, correzione: "così eviti attese prolungate".
- **"le Risorse di numerazione"**: maiuscola non motivata su sostantivo comune tecnico. **Finding Basso**, normalizzare lowercase: "le risorse di numerazione".

### Sintassi (pass dedicato)

- Periodo in sez. Orari: "Tuttavia, è consigliabile rivolgersi all'assistenza clienti nelle fasce di maggior disponibilità degli operatori, onde evitare di rimanere in attesa per tempi prolungati" → 25 parole, `onde` + due incisi, registro alto. **Finding Medio**: spezzare + riscrivere.
- FAQ 1 risposta: "Se trovi linee occupate o tempi di attesa lunghi, puoi utilizzare l'assistenza digitale tramite chat, app o Area Clienti" → "linee occupate o tempi di attesa lunghi" = zeugma leggero (un aggettivo, "occupate", non regge "tempi"). **Finding Basso**.

### Ortografia (pass dedicato)

- Accenti tipografici `è` (grave) e `è` verbo: uso corretto nel corpo.
- **"mercato tutelato" vs "Servizio di Maggior Tutela"** nella stessa pagina: due denominazioni diverse per lo stesso concetto (coerenza lessicale). **Finding Basso**, unificare. Inoltre dal 2024 il Servizio di Maggior Tutela per domestici non vulnerabili non esiste più: è stato sostituito dal **Servizio a Tutele Graduali (STG)** → **Finding Medio** (claim datato).

### Coerenza (registro + tono + topic + lessico)

- Registro misto: "ti dice", "sarai messo in attesa", "contattarti" (tu) ma "è consigliabile rivolgersi", "onde evitare", "gestibile tramite" (impersonale formale). **Finding Medio**: rettificare a `tu` coerente.
- Tono: complessivamente informativo. Sezione "Truffe" ha inciso motivazionale-allarmistico accettabile.

### Score: **3.5/5**

Motivazione rubrica pesata:
- Grammatica 30% → 3.5 (errori minori + burocratismi)
- Sintassi 25% → 3.5 (periodo denso in 2 sezioni)
- Registro 15% → 3 (tu/impersonale mischiati)
- Coerenza topica 15% → 3.5 (claim datato Maggior Tutela, denominazioni multiple)
- Ritmo 15% → 4 (varietà Gulpease 46-67)

Media pesata: 3.5/5.

### Pass 2 (non eseguito — score < 4)

---

## 4. Internal Linking

### Summary
- **Total internal in-body links**: 9 (target ≥ 10)
- **Count status**: **UNDER** (9/10, serve 1 proposta minimo, ma skill richiede min(max(10-N,10)) = 10 proposte se < 10)
- Broken: 0 | Weak match: 1 | Generic anchors: 0
- Link density: ~1.5/100 parole (OK)
- Link pool version: 2026-04-17 (fresh, 7 giorni)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Enel" | /luce-gas/fornitori-energia-elettrica/enel/ | 1.0 | OK | — |
| 2 | "Numero del Servizio Elettrico Nazionale" | /luce-gas/mercato-energetico/sen/numero-verde-contatti-assistenza/ | 0.75 | OK | — |
| 3 | "numero del distributore E-Distribuzione" | /luce-gas/distributori/e-distribuzione/numero-verde-contatti-assistenza/ | 0.80 | OK | — |
| 4 | "truffe telefoniche" | /luce-gas/fornitori-energia-elettrica/enel/truffe-come-evitare/ | 0.50 | Weak | Anchor più specifico: "truffe telefoniche Enel". |
| 5 | "autolettura" | /luce-gas/fornitori-energia-elettrica/enel/contatore/autolettura/ | 0.80 | OK | — |
| 6 | "voltura con Enel" | /luce-gas/fornitori-energia-elettrica/enel/voltura/ | 1.0 | OK | — |
| 7 | "area clienti" | /luce-gas/fornitori-energia-elettrica/enel/area-clienti/ | 1.0 | OK (duplicato, vedi L9) | — |
| 8 | "Contattare Enel via PEC: indirizzo e modalità" | /luce-gas/fornitori-energia-elettrica/enel/pec/ | 0.70 | OK | — |
| 9 | "Fasce orarie Enel: guida semplice alla tariffazione" | /luce-gas/fornitori-energia-elettrica/enel/fasce-orarie/ | 1.0 | OK | — |

**Redundancy**: "area clienti" + "Area Clienti Enel: cosa puoi fare e come accedere" puntano allo stesso target (#7 e #10 della lista raw → uno rimosso). Conto reale: **9 link in-body unici**.

### Proposte link da aggiungere (target: portare a ≥10, minimo 10 per regola)

| # | Anchor suggerito | Target URL | Match | Posizione |
|---|---|---|---|---|
| 1 | "Servizio Elettrico Nazionale" (sostituzione ripetizione) | /luce-gas/mercato-energetico/sen/ | 0.80 | Sotto H2 #3, par. 1, frase "il numero del Servizio Elettrico Nazionale" |
| 2 | "Enel guasti" | /luce-gas/fornitori-energia-elettrica/enel/guasti/ | 0.85 | Sotto H2 #4, par. 1, frase "Enel non si occupa di guasti al contatore o alla rete elettrica" |
| 3 | "subentro Enel" | /luce-gas/fornitori-energia-elettrica/enel/subentro/ | 0.90 | Sotto H2 #1, bullet "Effettuare un subentro, riattivando un contatore disattivato" |
| 4 | "differenza Enel ed E-Distribuzione" | /luce-gas/guida/differenza-enel-e-distribuzione/ | 0.75 | Sotto H2 #4, par. 1, ultima frase (contesto ente distributore) |
| 5 | "Enel X contatti" | /luce-gas/fornitori-energia-elettrica/enel/enel-x/contatti/ | 0.80 | Sotto H3 "Approfondimenti", lista (nuova voce) |
| 6 | "offerte Enel" | /luce-gas/fornitori-energia-elettrica/enel/offerte/ | 0.90 | Sotto H2 #1, bullet "Modificare l'offerta luce e gas attiva" |
| 7 | "disdetta Enel" | /luce-gas/fornitori-energia-elettrica/enel/disdetta/ | 0.85 | Sotto H3 "Reclami", par. finale (contesto cessazione contratto) |
| 8 | "numero verde Enel X" | /luce-gas/fornitori-energia-elettrica/enel/enel-x/contatti/ | 0.80 | Sotto H2 #1, ultima frase (cross-sell divisione business) |
| 9 | "reclamo Enel PEC" (rewrite ancora #8) | /luce-gas/fornitori-energia-elettrica/enel/pec/ | 0.70 | Sotto H3 "Reclami" (già presente, upgrade anchor text) |
| 10 | "Enel conviene nel mercato libero" | /luce-gas/fornitori-energia-elettrica/enel/conviene/ | 0.90 | Sotto H2 #3, par. finale (contesto mercato libero vs tutelato) |

### Cannibalization flags
Nessuna rilevata (la pagina è l'unica papernest.it targeting "numero verde Enel").

### Pass 2 (non eseguito — findings presenti)

---

## 5. CTA Consistency + Gulpease verdict

### Intent H1
H1: "Numero verde Enel da fisso e mobile per assistenza clienti, voltura e reclami"
Primary intent: **Informare** (intento informativo su contatti Enel, no transazione diretta)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno — Attiva gratis un'offerta in 5 minuti" | call box | top/mid | — (phone non verificato nel fetch) |
| 2 | "🔍 Simula la tua bolletta luce e gas" | form | mid | simulatore interno |
| 3 | "Vedi i risultati →" | btn | form end | — |
| 4 | Alert "Assistenza utenze luce e gas senza compromessi con Papernest — Lun-Ven 9:00-20:00, Sab 9:00-17:00" | banner info | bottom | orari dichiarati |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | Intent H1 = Informare (contatti Enel) ma CTA #1 spinge ad "Attiva gratis un'offerta". **Mismatch semantico**: chi cerca il numero verde Enel non vuole cambiare fornitore. | **Medio** | Soft-CTA: "Serve aiuto con Enel? Un consulente papernest può chiamarti". Mantieni comparator ma non come CTA primaria. |
| C2 | Orari alert "Lun-Ven 9:00-20:00, Sab 9:00-17:00" **non corrispondono** a papernest.it/contact/. Contact live: **consulenti** Lun-Ven 9:00-20:00, **Sab 9:00-17:30** (non 17:00). **Servizio clienti** Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30. | **Critico** (orario Sabato sbagliato, gap 30 min) | Correggere a 17:30 + chiarire se riferito a consulenti o servizio clienti. |
| C3 | Discrepanza interna orari 140: corpo pagina "7:00-22:00 festività escluse" vs FAQ "8:00-21:00, 7 giorni su 7". Contraddizione interna + FAQ sbagliata rispetto a fonte Enel. | **Critico** | Allineare FAQ al dato corpo (7:00-22:00, festività escluse) e rimuovere claim caldaia non verificato. |
| C4 | CTA #1 "Attiva gratis un'offerta in 5 minuti" — claim temporale senza condizioni/disclaimer; su pagina informativa non incentrata su conversion il claim suona marketing. | Medio | Sostituire con "Confronta offerte in pochi click" (meno assertivo sui tempi reali di attivazione). |
| C5 | Nessuna menzione del canale ufficiale papernest (email/tel) in contesto "se hai bisogno di aiuto". Solo CTA attivazione + simulatore. | Basso | Aggiungere mini-box contatto papernest a fine pagina per utenti che confondono Enel con papernest. |
| C6 | Density CTA: 3-4 CTA su pagina informativa = OK (non over-solicitation). | — | — |

### Gulpease cross-signal
Gulpease medio 55.75 — **borderline**. 2 campioni su 4 in fascia "hard" (46-50). Verdict sezione: accettabile ma migliorabile sulle sezioni "orari" e "truffe".

### Pass 2 (non eseguito — findings presenti)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** FAQ 4 (caldaia): riallineare orari a 7:00-22:00 festività escluse e rimuovere/riscrivere claim "manutenzione caldaia al 140" non verificato su enel.it. Contraddice corpo pagina.
2. **[Critico]** Alert papernest a fondo pagina: correggere "Sab 9:00-17:00" → "Sab 9:00-17:30" (allineato a contact live) e specificare target (consulenti vs servizio clienti).
3. **[Medio]** Verificare claim "piano MIMIT" per il 140: il piano "Risorse di numerazione" è di AGCOM, non MIMIT. Correggere.
4. **[Medio]** Rimuovere/aggiornare claim "mercato tutelato — Servizio di Maggior Tutela": dal 2024 per domestici non vulnerabili esiste il **Servizio a Tutele Graduali** (STG). Il 800.900.800 vale per vulnerabili; per STG il concessionario è diverso.
5. **[Medio]** CTA #1 "Attiva gratis un'offerta" → soft-CTA allineata a intent informativo. Portare internal-link count da 9 a ≥10 (Enel guasti, subentro, offerte come prime 3 priorità).

---

*Report generato da page-checker v2 — 2026-04-24*
