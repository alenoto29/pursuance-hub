# Page Check Report

**URL**: https://www.papernest.it/luce-gas/riscaldamento/gpl/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni, OK non stale)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 10 medi | 6 bassi**

Score italiano: 3/5  |  Gulpease media: 51.85 (hard, sotto range)  |  page_avg_ai: 0.0  |  page_avg_spam: 0.0

Pass 2 eseguiti: P1 si, P2 no (pass 2 pieno di finding al pass 1), P3 no (findings al pass 1), P4 no (count 4 << 10), P5 si

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "GPL per il riscaldamento della casa: costi e vantaggi" | 53 | 9 | 0 | 0 | GREEN | — |
| H2 #1: "Che cos'è il GPL?" | 17 | 5 | 0 | 0 | GREEN | — |
| H2 #2: "GPL: quanto costa?" | 18 | 3 | 0 | 0 | GREEN | — |
| H2 #3: "A cosa serve il GPL?" | 20 | 5 | 0 | 0 | GREEN | — |
| H2 #4: "Bombole vs Serbatoio GPL: un confronto" | 38 | 6 | 0 | 0 | GREEN | — |
| H2 #5: "GPL in Italia: Eni, Liquigas, Univergas e altri fornitori" | 57 | 9 | 0 | 0 | GREEN | — |
| H2 #6: "Serbatoio GPL: i costi di installazione" | 39 | 6 | 0 | 0 | GREEN | — |
| H2 #7: "GPL per il riscaldamento: i numeri in Italia" | 44 | 8 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 0.0
- page_avg_spam: 0.0
- page_verdict: GREEN
- repeated_h2_starter: `{word: "gpl", count: 3, total: 7}` — sotto soglia 40% (3/7 = 42.8%, al limite)

### Pass 2 — anti-complacency (pass 1 all-GREEN)

Controlli aggiuntivi su filler subtle, rhythm monotony, topic drift:

- **Filler subtle**: 0 occorrenze filler ("strumento utile", "guida completa", ecc.)
- **Rhythm**: lunghezze H2 = 17/18/20/38/39/44/57 caratteri → distribuzione varia, no monotony
- **Topic drift**: tutti gli H2 coerenti con H1 (GPL riscaldamento)
- **Repeated starter "GPL"**: 3/7 H2s iniziano con "GPL" (42.8%, soglia 40%). Tecnicamente flaggabile → **Finding Basso**
- **H3 interrogative clustering**: 4/4 H3 in formato domanda ("Qual è...", "Come...", "Esistono...", "Il GPL è..."). Pattern PAA-oriented OK per SEO ma monotono → **Finding Basso**

### Findings P1

| # | Problema | Posizione | Severità | Fix |
|---|---|---|---|---|
| 1.1 | 3/7 H2 iniziano con "GPL" (42.8%, limite tolleranza) | H2 #2, #5, #7 | Basso | Variare: "Prezzi GPL oggi", "Fornitori GPL in Italia", "GPL in Italia: dati e diffusione" |
| 1.2 | H3 tutti in forma di domanda — pattern AI/PAA ripetitivo | FAQ + H3 differenza | Basso | Alternare: 1-2 dichiarativi ("Differenza tra GPL e metano") + 2-3 interrogativi |
| 1.3 | H2 #5 troppo lungo (57 char, con elenco fornitori) | H2 #5 | Basso | "Fornitori di GPL in Italia: principali operatori" (47 char, più pulito) |

---

## 2. Fact-Check

| # | Claim | Fonte verifica | Stato | Note |
|---|---|---|---|---|
| 2.1 | "Prezzo GPL per riscaldamento oggi 0,55€-0,60€ al litro" | Alcagas 2026, Energia-Luce, Switcho (settore: 0,55-0,65 €/l serbatoio marzo 2026) | ✓ | In linea con range settoriale, nessuna data esplicita sulla pagina |
| 2.2 | "Costo di un litro di GPL è attualmente di 0,843 €/l" | MIMIT 2026 (GPL autotrazione ~0,69 €/l) — fonti settoriali serbatoio 0,55-0,65 €/l | ✗ | **CONTRADDIZIONE INTERNA**: pagina dice 0,55-0,60 nell'intro e 0,843 in "quanto costa". 0,843 non corrisponde a nessuna fonte 2026 (era prezzo 2022-2023). Valore obsoleto + incoerente con l'intro |
| 2.3 | "Rifornimento serbatoio 1000L: 550-600€ (con 20% spazio vuoto)" | Calcolo: 800L utili × 0,55-0,60 = 440-480€. Con 0,843 = 674€. Il range 550-600 non combacia con nessuno dei prezzi citati | ⚠ | Aritmetica interna non torna. 800L × 0,70 = 560€ (coerente solo con prezzo ~0,70 €/l, NON con 0,843 né 0,55-0,60) |
| 2.4 | "Costo installazione serbatoio ~700€" | Alcagas, Climamarket 2026: 500-1500€ con variazioni territoriali | ✓ | Plausibile, ma valore puntuale senza range è impreciso |
| 2.5 | "Acquisto serbatoio 1500-2000€" | Fonti settoriali 2026: 2000-3500€ per serbatoio interrato, 1500-2000€ aereo | ⚠ | Incompleto: non distingue aereo vs interrato |
| 2.6 | "Fabbisogno GPL combustione 2021: 1,7 milioni tonnellate — fonte Assogasliquidi" | Assogasliquidi (verifica online: ultimi report 2023-2024 disponibili) | ⏰ | Dato fermo al 2021, esistono dati più recenti. Pagina aprile 2026 con dati di 5 anni fa |
| 2.7 | "Circa 5% delle famiglie italiane usa GPL per riscaldamento" | Fonte non citata | ⚠ | Claim senza fonte. Da verificare (ISTAT/Assogasliquidi) o rimuovere |
| 2.8 | "80% collegato al metano" | Fonte non citata | ⚠ | Claim senza fonte, numero tondo sospetto |
| 2.9 | "Liquigas leader nazionale" | Conferma su liquigas.it e report settoriali | ✓ | OK |
| 2.10 | "ButanGas attiva dal 1948" | Conferma butangas.it | ✓ | OK |
| 2.11 | "Lampogas oltre 70 anni" | Conferma lampogas.it (fondata 1948-1950) | ✓ | OK |
| 2.12 | "Beyfin sesto operatore nazionale" | Verifica non immediata — classifica varia per fonte | ⚠ | Non confermato, fonte mancante |
| 2.13 | "Superbonus/Ecobonus per impianti GPL" | Normativa 2026: Ecobonus sì (65% caldaie condensazione), Superbonus 2026 fortemente ridotto/cessato per molti interventi | ⏰ | Riferimento generico a Superbonus problematico nel 2026 — la misura è in forte ridimensionamento. Da aggiornare o specificare condizioni 2026 |
| 2.14 | "Max 2 anni di vincolo per serbatoi in comodato" | Delibera ARERA / normativa settore GPL | ⚠ | Da verificare riferimento normativo esatto (spesso 4-5 anni nella pratica commerciale) |
| 2.15 | CPI = "Comitato Preposto all'Impianto" | CPI nel settore antincendio = "Certificato Prevenzione Incendi" (DPR 151/2011, VVF) | ✗ | **ERRORE TECNICO**: CPI sta per Certificato Prevenzione Incendi, NON "Comitato Preposto all'Impianto". Errore sostanziale in zona di compliance |

### Pass 2 — non necessario (findings numerosi al pass 1)

---

## 3. Qualità Italiano

### Metriche quantitative (Gulpease 4 campioni)

| Campione | Gulpease | Words | Sentences | Avg sent len | Banda |
|---|---|---|---|---|---|
| S1: "Che cos'è il GPL?" (intro H2) | 46.7 | 83 | 4 | 20.75 | hard |
| S2: "GPL: quanto costa?" | 61.8 | 87 | 5 | 17.4 | easy |
| S3: "Serbatoio: costi installazione" | 56.4 | 106 | 5 | 21.2 | hard |
| S4: FAQ "Come risparmiare" | 42.5 | 51 | 2 | 25.5 | hard |
| **Media pagina** | **51.85** | — | — | — | **hard** |

**Verdetto Gulpease: OUT OF TARGET** (target 55-70). Pagina complessivamente sotto soglia di leggibilità.

| Metrica sintattica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Avg parole/frase (media 4 campioni) | 21.2 | 21 | ✓ |
| Frasi lunghe/molto lunghe (21+ parole) | ~45% stimato | 44% | ✓ |
| Registro | "tu" + passive/impersonale misto | "tu" coerente | ⚠ |

### Grammatica

| # | Errore | Posizione | Severità | Correzione |
|---|---|---|---|---|
| G1 | "il Comitato Preposto all'Impianto (CPI)" — acronimo espanso in modo errato | H2 #5, punto 1 | Medio (tecnico) | CPI = Certificato Prevenzione Incendi |
| G2 | Concordanza "La scelta dipende dalle tue necessità" (FAQ) OK, nessun errore grammaticale ma registro sdoppiato vedi D1 | — | — | — |
| G3 | "un calore sicuro, pratico e rispettoso dell'ambiente" (H2 #1) — triade aggettivale vaga | intro Che cos'è | Basso | Riformulare con claim specifico o rimuovere |

### Sintassi

| # | Problema | Posizione | Severità | Fix |
|---|---|---|---|---|
| S1 | "Grazie alle sue caratteristiche, il GPL rappresenta una soluzione ottimale per soddisfare le esigenze energetiche delle zone non raggiunte dalla rete del metano" — 24 parole, nesting di locuzioni nominali ("per soddisfare le esigenze energetiche delle zone non raggiunte dalla rete") | H2 #1 | Basso | Spezzare: "Grazie alle sue caratteristiche, il GPL è una soluzione adatta alle zone non raggiunte dal metano" |
| S2 | "Liquigas, con il suo servizio di elevata qualità, offre la possibilità di portare un calore sicuro, pratico e rispettoso dell'ambiente alla tua azienda, casa o istituzione, indipendentemente dalla tua ubicazione" — 34 parole, tono promozionale fuori contesto informativo | H2 #1 chiusura | Medio | Rimuovere (promozione Liquigas incoerente con H2 descrittivo) o spostare a sezione fornitori |
| S3 | "Il GPL può essere gestito in due modalità principali, ognuna con vantaggi specifici a seconda delle esigenze e della situazione dell'utente. Di seguito vengono illustrate le due modalità di gestione" — doppione: annuncia "due modalità" due volte | H2 #3 intro | Medio | "Il GPL può essere gestito in due modalità, ognuna con vantaggi diversi:" (tagliare meta-annuncio) |
| S4 | "Questi valori sono indicativi e potrebbero variare. Per informazioni più precise, ti consigliamo di consultare i fornitori locali." — disclaimer vago invece di data validità | H2 #2 chiusura | Medio | Sostituire con data esplicita + fonte: "Prezzi aggiornati a [mese anno], fonte [fornitore/MIMIT]. Variano per zona e contratto." |

### Ortografia

| # | Problema | Posizione | Severità | Correzione |
|---|---|---|---|---|
| O1 | Mix stilistico: "0,843 €/l" e "0,55€ – 0,60€" nella stessa pagina — stile euro incoerente | H1 intro vs H2 #2 | Basso | Uniformare: sempre "€/l" oppure sempre "€ al litro" |
| O2 | "550 e 600€" (€ dopo, senza spazio) vs "0,55€ – 0,60€" (€ dopo, senza spazio) vs "1500€ e i 2000€" — inconsistenza tipografica | diversi H2 | Basso | Standardizzare: "550-600 €" o "€550-€600" (uno dei due, coerente) |
| O3 | "1.7 milioni di tonnellate" — decimale con punto (inglese) in testo italiano | H2 #7 | Basso | "1,7 milioni di tonnellate" (virgola, italiano) |

### Coerenza (registro + tono + topic + lessico)

| # | Problema | Posizione | Severità | Fix |
|---|---|---|---|---|
| D1 | Registro misto "tu" + impersonale: "Se stai considerando..." (tu), poi "L'utente si occupa...", "vengono illustrate", "Viene trasportato" (impersonale) | tutta la pagina | Medio | Uniformare a "tu" o scegliere registro impersonale consistente per tutta la pagina |
| D2 | CTA box incoerente con topic: "Chiama Papernest e attiva la migliore offerta **luce** del momento" — pagina è su GPL riscaldamento | CTA box (x2) | **Critico** | Riformulare CTA: "Chiama Papernest per le migliori offerte **gas**" (la pagina tratta GPL, NO luce) |
| D3 | Intro H1: "0,55€ – 0,60€ al litro". H2 "quanto costa": "0,843 €/l". Contraddizione prezzo nella stessa pagina | H1 intro vs H2 #2 | **Critico** | Scegliere una fonte + data + un range coerente. Es. "0,55-0,65 €/l (serbatoio, marzo 2026, fonte X)" |
| D4 | Ripetizione concettuale: "zone non raggiunte dal metano" detto in H2 #1, differenza GPL/metano, FAQ agevolazioni | 3 sezioni | Basso | Ridurre a 1-2 occorrenze con rimando |
| D5 | Sigla CPI non spiegata con corretto acronimo (vedi G1 grammatica/tecnico) | H2 #5 | Medio | Già segnalato |

### Score: **3/5**

**Motivazione (rubrica pesata)**:
- Grammatica/ortografia (30%): 3/5 — errori minori (€/€, punto decimale) + 1 errore tecnico (CPI) = -1 punto
- Sintassi (25%): 3/5 — frasi lunghe, doppioni annuncio (S3), promozione Liquigas incoerente
- Registro/tono (15%): 2/5 — mix tu/impersonale + CTA dice "luce" su pagina GPL (gravissimo)
- Coerenza topica (15%): 2/5 — prezzo contraddittorio, disclaimer senza data
- Ritmo/varietà (15%): 4/5 — distribuzione frasi in linea Paisa

Pesata: 0.30×3 + 0.25×3 + 0.15×2 + 0.15×2 + 0.15×4 = 0.9 + 0.75 + 0.30 + 0.30 + 0.60 = **2.85 ≈ 3/5**

### Pass 2 — non necessario (>5 finding al pass 1)

---

## 4. Internal Linking

### Summary
- **Total internal in-body links: 4** (target ≥ 10)
- **Count status: UNDER (4/10, servono 6+ proposte obbligatorie)** → **Finding Medio fisso**
- Broken: 0 | Weak match: 1 | Generic anchors: 0
- Link density: 4 / ~1200 parole ≈ 0.33/100 → sotto target 1-3/100

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "generalmente più economico" | `/luce-gas/riscaldamento/conviene-gpl-metano/` | 0.20 | **Mismatch Medio** — anchor generico, non descrive il target | Cambiare anchor in "conviene il GPL o il metano" o "differenza tra GPL e metano" |
| L2 | "costo del gas" | `/luce-gas/bolletta/guida-bolletta-luce/costo-medio/` | 0.30 | **Mismatch Medio** — target è "costo bolletta LUCE", anchor è "costo del gas" usato per parlare di GPL. Destinazione sbagliata | Sostituire target con `/luce-gas/bolletta/gas/costo-medio/` (costo medio bolletta gas) |
| L3 | "Caldaia a gas" (related topics — fuori body?) | `/luce-gas/riscaldamento/caldaia/` | 0.80 | OK (se in-body) | Se è in un widget "related" fuori body, non conta |
| L4 | "Caldaia elettrica" (related topics) | `/luce-gas/riscaldamento/caldaia-elettrica/` | 0.80 | OK (se in-body) | Idem |

Nota: Related Topics section è chrome, non editorial — dovrebbe essere esclusa dal count. Count effettivo in-body prose = **2 link** (L1, L2), entrambi con match problematico.

### Proposte link da aggiungere (obbligatorie, minimo 10 - 2 = 8 proposte)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 4.1 | differenza tra GPL e metano | https://www.papernest.it/luce-gas/riscaldamento/conviene-gpl-metano/ | 1.00 | H3 "Qual è la differenza tra GPL e Gas Metano?" — ultima frase ("Inoltre, il metano ha un potere calorifico inferiore...") |
| 4.2 | alternative per vivere in una casa senza gas | https://www.papernest.it/luce-gas/riscaldamento/casa-senza-gas/ | 0.85 | H2 #1 "Che cos'è il GPL?" — par. 1, frase "soluzione ottimale per soddisfare le esigenze energetiche delle zone non raggiunte dalla rete del metano" |
| 4.3 | caldaia a gas | https://www.papernest.it/luce-gas/riscaldamento/caldaia/ | 1.00 | FAQ "Come risparmiare..." — frase "Utilizzare il GPL con una caldaia ad alta efficienza" |
| 4.4 | ButanGas: servizio clienti, prezzi e servizi | https://www.papernest.it/luce-gas/distributori/butangas/ | 0.90 | H2 #5, tabella fornitori — voce "ButanGas" |
| 4.5 | costo medio della bolletta del gas | https://www.papernest.it/luce-gas/bolletta/gas/costo-medio/ | 1.00 | H2 #2 "GPL: quanto costa?" — par. 1, frase 1 (sostituisce L2 attuale) |
| 4.6 | offerte gas del mercato libero | https://www.papernest.it/luce-gas/compara/offerte-gas-mercato-libero-convenienti/ | 0.90 | CTA box "Scopri le offerte più convenienti gas del mercato libero" — rendere link invece di testo piatto |
| 4.7 | risparmio energetico in casa | https://www.papernest.it/luce-gas/guida/risparmiare-in-bolletta/ | 0.75 | FAQ "Come risparmiare" — frase "migliorare l'isolamento della casa" |
| 4.8 | tipologie di impianti di riscaldamento | https://www.papernest.it/luce-gas/riscaldamento/ | 0.85 | H2 #3 "A cosa serve il GPL?" — par. 1, riformulare con link di risalita al pillar riscaldamento |
| 4.9 | comparatore offerte luce e gas | https://www.papernest.it/luce-gas/calcolo-preventivo/ | 0.80 | Dopo H2 #2 "GPL: quanto costa?" — aggiungere frase "Per confrontare le offerte gas disponibili..." |
| 4.10 | Eni Plenitude e le sue offerte | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/ | 0.85 | H2 #5, voce tabella "Eni Gas GPL" — linkare per approfondire fornitore |

### Cannibalization flags
- Nessuna cannibalizzazione diretta rilevata: la pagina è unica per topic "GPL riscaldamento"
- Flag leggero: `conviene-gpl-metano` copre porzione simile del topic (GPL vs metano) — verificare che i due titoli puntino a intent differenziati

### Pass 2 — non necessario (count 4 << 10)

---

## 5. CTA Consistency

### Intent H1
H1: "GPL per il riscaldamento della casa: costi e vantaggi"
**Primary intent: Informare** (titolo informativo: "costi e vantaggi"). Intent secondario: Attivare (pagina di landing ha CTA attivazione).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL | Note |
|---|---|---|---|---|---|
| C1 | "Chiama senza impegno" / "Attiva gratis un'offerta in 5 minuti" | btn/call | top + mid | nessun numero visibile in testo | Box ripetuto 2x |
| C2 | "Chiama Papernest e attiva la migliore offerta **luce** del momento" | call claim | box call | — | Dice "luce" su pagina GPL |
| C3 | Servizio: "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | info | box | — | Hours |
| C4 | Social proof: "Più di 1 Milione di clienti" / "4,8/5 su Trustpilot" | claim | box | — | — |
| C5 | "Scopri le offerte più convenienti gas del mercato libero" | in-text | H2 #5 | non linkato | Soft CTA non attivata |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | **Topic mismatch CRITICO**: CTA dice "offerta **luce**" su pagina **GPL riscaldamento** (gas). Incoerenza semantica grave, confonde utente | **Critico** | Cambiare testo CTA in "Chiama Papernest per le migliori offerte **gas** del momento" |
| C2 | **Social proof "Trustpilot"**: feedback memoria — papernest non usa recensioni Trustpilot come social proof (vedi memoria `feedback_no_trustpilot_reviews`) | **Critico** | Rimuovere "4,8/5 su Trustpilot" o sostituire con fonte interna / Google Reviews |
| C3 | **Hours sbagliati vs live**: box dice "Lun-Ven 9:00-20:00, Sab 9:00-17:00". Live su /contact/ mostra "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (inquiries) oppure "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30" (clienti esistenti) | Medio | Aggiornare a orari ufficiali da /contact/: "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (17:30, non 17:00) |
| C4 | Phone number non visibile nel box CTA ma solo "Chiama" — utente non sa cosa chiamare | Basso | Mostrare numero ufficiale "02 94 75 68 03" (verificato su /contact/) vicino al bottone |
| C5 | Densità CTA: 2 box identici ripetuti = over-solicitation UX | Basso | Differenziare: top = call, mid-page = "richiedi callback" o "confronta offerte" |
| C6 | "Scopri le offerte più convenienti gas" (H2 #5) non è linkato a comparatore | Basso | Linkare a `/luce-gas/compara/offerte-gas-mercato-libero-convenienti/` |
| C7 | Friction: CTA dice "attiva in 5 minuti" ma la pagina parla di installazione serbatoio (700€, 2 anni vincolo comodato) — incoerenza aspettativa | Medio | Se pagina è su GPL fisico (impianti), la CTA di attivazione fornitura luce/gas è off-topic. Considerare CTA informativa ("Scopri le alternative al GPL") |
| C8 | Nessun riferimento opt-out / recesso vicino a CTA di attivazione | Basso | Aggiungere mention recesso / link a condizioni contrattuali |

### Pass 2 — verifica phone + hours contro live contact (già fatto inline)

- **Phone**: pagina non mostra numero, /contact/ mostra `02 94 75 68 03` → finding C4
- **Hours**: pagina dice Sab 9:00-17:00 → reale 17:30 (inquiries) → finding C3
- **Social proof Trustpilot**: violazione regola interna (vedi memoria) → finding C2

### Verdict: **Misaligned ✗** (3 finding Critici + 2 Medi + 3 Bassi)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico - CTA]** Cambiare testo CTA da "offerta luce" a "offerta gas" — pagina è su GPL, mismatch semantico grave (C1, D2)
2. **[Critico - Fact]** Risolvere contraddizione prezzo: intro dice 0,55-0,60 €/l, sezione costi dice 0,843 €/l. Scegliere un range coerente con fonte e data (es. "0,55-0,65 €/l serbatoio, marzo 2026, fonte Alcagas/MIMIT") (2.2, D3)
3. **[Critico - Fact]** Correggere CPI: "Certificato Prevenzione Incendi" (non "Comitato Preposto all'Impianto"). Errore tecnico in zona compliance (2.15, G1)
4. **[Medio - Linking]** Aggiungere almeno 6 link interni (dalle 10 proposte 4.1-4.10). Count attuale 2 in-body effettivi, target 10
5. **[Medio - Social Proof]** Rimuovere "4,8/5 su Trustpilot" dal box CTA — viola regola interna papernest su recensioni (C2)

---

## Top findings secondari

6. **[Medio]** Gulpease pagina 51.85 (target 55-70) — 2 campioni su 4 fuori range (intro H2 #1: 46.7; FAQ: 42.5). Alleggerire paragrafi introduttivi e FAQ
7. **[Medio]** Fix target link L2: `costo del gas` → deve puntare a `/bolletta/gas/costo-medio/`, NON a `/bolletta/guida-bolletta-luce/costo-medio/` (sta puntando a pagina LUCE)
8. **[Medio]** Dato Assogasliquidi 2021 obsoleto → aggiornare con dati 2023-2024 più recenti
9. **[Medio]** Disclaimer "valori indicativi, potrebbero variare" → sostituire con data validità esplicita + fonte
10. **[Medio]** Registro misto tu/impersonale → uniformare a "tu" coerente con standard papernest
11. **[Medio]** Rimuovere promozione Liquigas dall'H2 #1 (descrittivo) — spostare a sezione fornitori
12. **[Medio]** Superbonus nel 2026 è fortemente ridimensionato → specificare condizioni attuali o rimuovere riferimento
13. **[Basso]** Uniformare stile € (sempre "€/l" o sempre "€ al litro", non entrambi)
14. **[Basso]** "1.7 milioni" → "1,7 milioni" (decimale italiano)
15. **[Basso]** Variare primo token H2 (3/7 iniziano con "GPL")
16. **[Basso]** H3 tutti in forma di domanda — alternare dichiarativi
17. **[Basso]** Densità CTA: 2 box identici ridondanti — differenziare

---

*Report generato da page-checker v2.0 — 5 pilastri completati, pass 2 documentati dove applicabile.*
