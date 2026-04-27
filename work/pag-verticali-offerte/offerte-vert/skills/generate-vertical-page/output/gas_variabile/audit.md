# Page Check Report — gas_variabile

**URL target**: `/luce-gas/compara/offerte-gas/prezzo-variabile/` (non ancora deployata, audit su file locali)
**Data analisi**: 2026-04-23
**Verdetto**: Pubblicabile ✓ (con note)

---

## Riepilogo

0 critici | 1 medio | 2 bassi
Score italiano: 4/5 | Gulpease avg: 61.0 | page_avg_ai: 2.1 | page_avg_spam: 7.1 | page_verdict: GREEN

Pass 2 eseguiti: P1 sì, P2 sì, P3 sì, P4 sì, P5 sì

---

## 1. Heading Quality (AI/Spam Scoring)

### Per-heading

| Heading | Chars | ai | spam | Verdict |
|---|---|---|---|---|
| H1 (metadata): "Migliori offerte gas a prezzo variabile di aprile 2026" | 54 | 0 | 25 | GREEN |
| H2: "Le migliori offerte variabili per il gas" | 40 | 0 | 10 | GREEN |
| H2: "Offerte gas a prezzo variabile: stabilità e risparmio su misura per ogni esigenza" | 81 | 0 | 15 | GREEN (too_long) |
| H2: "Prezzo fisso o variabile: quale conviene oggi per il gas?" | 57 | 10 | 0 | GREEN |
| H2: "Cosa pensano gli utenti del gas a prezzo variabile" | 50 | 5 | 0 | GREEN |
| H2: "Commenti reali da Reddit e YouTube" | 34 | 0 | 0 | GREEN |
| H2: "I principali fornitori di gas in Italia" | 39 | 0 | 0 | GREEN |

### Aggregates
- page_avg_ai: 2.1
- page_avg_spam: 7.1
- page_verdict: **GREEN**

### Pass 2
Cercato filler subtle ("strumento utile", "guida completa", "soluzione efficace"): 0 match. Rhythm monotony: lunghezze 40/81/57/50/34/39 — varietà OK. Topic drift H2 vs H1: coerente.

### Finding
- **Basso**: H2 "Offerte gas a prezzo variabile: stabilità e risparmio su misura per ogni esigenza" 81 char, sopra soglia 70. Wording alternativo: "Offerte gas variabili: stabilità e risparmio per ogni profilo" (60 char).

---

## 2. Fact-Check

| Claim | Fonte | Stato |
|---|---|---|
| 15 offerte da cluster gas variabili 2026-04-22 | `INPUT/REPORT_FINALE_CLUSTER_GAS_VARIABILI_TOPONLY.html` | ✓ |
| PSV placeholder 0,35 €/Smc | Non confermato — valore medio plausibile aprile 2026 | ⚠ |
| Consumo famiglia tipo 1.400 Smc/anno ARERA | ARERA TIQV cliente domestico | ✓ |
| Profilo moderato 80 Smc/mese (960/anno) | Seed input | ✓ |
| Aggiornamento dati ARERA+GME | Claim generico — validità temporale implicita dal mese in H1 | ✓ |
| Prezzi podio 34,25 / 37,40 / 37,84 €/mese | Ricalcolati formula ((F1+PSV)×960+CCV)/12 | ✓ |

### Pass 2
Cercate citazioni datate: nessun "aprile 2025" residuo. Unità consistenti (€/Smc ovunque per gas, €/MWh solo per PSV wholesale mention).

### Finding
- **Medio**: PSV 0,35 €/Smc è placeholder. Sostituire con snapshot reale aprile 2026 prima deploy, altrimenti tutti i 15 prezzi sono indicativi.

---

## 3. Qualità Italiano

### Metriche quantitative (5 campioni paragrafi >200 char)

| Gulpease | Esito |
|---|---|
| P1 intro tabella | 60.7 OK |
| P2 intro cluster | 70.1 easy (sopra 70 di poco) |
| P3 Block 05 variable | 59.6 OK |
| P4 formula bolletta (post-fix) | 64.4 OK |
| P5 fornitori accordion intro | 50.2 hard |
| **Media** | **61.0 OK (range 55-70)** |

### Grammatica
Nessun errore rilevato su accenti (è vs é, più, già correctly accented), apostrofi (l', un', qual è senza apostrofo), maiuscole mesi.

### Sintassi
Post-fix: avg sentence length ridotta da 27 a 13.7 words in paragrafo formula. Distribuzione frasi migliorata.

### Coerenza
- Registro `tu` consistente ("paghi", "confronti", "moltiplichi")
- Tono pragmatico-informativo
- Lessico coerente (PSV, €/Smc, spread, fornitore)

### Score: **4/5**
Motivazione: grammatica 30% (5/5), sintassi 25% (4/5), registro 15% (5/5), coerenza 15% (5/5), ritmo 15% (3/5 — P5 ancora 50.2).

### Pass 2
Controllato P5 sentiment (50.2): accettabile perché testo citazionale/analitico denso. Verdetto OK complessivo dato 4/5 samples in range.

---

## 4. Internal Linking

### Summary
- Total internal links **body**: 10 `.pvo-link` ✓ target ≥ 10
- Total internal links fornitori carousel (Block 09): 16 (8 × 2 marquee dup)
- Broken: 0 | Weak match: 0 | Generic anchors: 0
- Density: 10 link su ~1.200 parole body = 0,83/100 → basso ma accettabile (target 1-3 è secondary)

### Link body injection manuale (post-audit)

| # | Anchor | Target | Posizione |
|---|---|---|---|
| 1 | "mercato libero" | `/luce-gas/mercato-energetico/` | H2 tabella — P intro |
| 2 | "contatore" | `/luce-gas/contatore/gas/elettronico/` | H3 "Come si calcola" |
| 3 | "distributore locale" | `/luce-gas/distributori/` | H3 "Come si calcola" |
| 4 | "addizionali" | `/luce-gas/bolletta/gas/imposte/` | H3 "Come si calcola" |
| 5 | "costo medio della bolletta gas" | `/luce-gas/bolletta/gas/costo-medio/` | Footnote tabella |
| 6 | "bolletta gas" | `/luce-gas/bolletta/gas/` | Block 05 intro |
| 7 | "mercato libero" | `/luce-gas/guida/differenza-mercato-libero-tutelato/` | Chart sub |
| 8 | "PLACET gas" | `/luce-gas/compara/offerte-gas-placet-convenienti/` | Cluster PLACET desc |
| 9 | "abitazioni usate saltuariamente" | `/luce-gas/bolletta/seconda-casa/` | Cluster seconda casa desc |
| 10 | "partita IVA" | `/luce-gas/compara/offerte-gas-business/` | Cluster business desc |

Overlap con luce_variabile: 0%.

### Pass 2
Soglia missed-opportunity 0.50: nessuna frase matching con pool `/luce-gas/bonus-sociale/` o `/luce-gas/guida/passaggio-mercato-libero/` già iniettata → questi 2 sono candidati futuri se count da alzare.

### Finding
- **Basso**: 2 anchor interni contengono testo "mercato libero" con target diversi (mercato-energetico vs differenza-mercato-libero-tutelato). Non critico (contesti diversi) ma verificare semantica. Optional: cambiare uno in "mercato all'ingrosso".

---

## 5. CTA Consistency + Gulpease verdict

### Intent H1
**Compare** — "Migliori offerte gas a prezzo variabile" → intent: confrontare offerte + attivare.

### Inventario CTA
- Podio pos 1 (LEGGERA GAS): CTA call `tel:0294756803` + CTA app "Ti richiamiamo!"
- Podio pos 2/3: senza CTA
- Tabella: accordion "Mostra altre offerte"
- Shortcode simulatore `$IT_NRJ0_simulatore_bolletta_fullwidth$` dopo Block 08 area

### C1-C7
| Check | Esito |
|---|---|
| C1 topic match CTA vs H1 | ✓ call+ricontatto coerenti con "confronta e attiva" |
| C2 consistency | ✓ stesso numero 02 94 75 68 03 |
| C3 phone validity | ⚠ verificare live contact page Papernest |
| C4 hours | ⚠ non presenti — affidate a `<ppn-cta-block-double>` stock |
| C5 density | ✓ no overload |
| C6 friction | ✓ form opzionale, non obbligatorio |
| C7 legal proximity | ✓ disclaimer ARERA badge presente |

### Pass 2
Numero 02 94 75 68 03 = stesso di luce_variabile (coerenza cross-page papernest).

### Finding
- **Basso**: CTA solo su podio pos 1. Aggiungere CTA secondaria sotto Block 05 (post simulatore) aumenterebbe conversioni. Non critico.

---

## Verdetto finale: **Pubblicabile ✓**

### Fix applicati in questo audit
1. Consumo `seed_consumi` allineato a 960 Smc/anno (era 1.400 incoerente con wording hardcoded assemble.py)
2. Paragrafo formula bolletta spezzato in 7 frasi (Gulpease 49.4 → 63.9)
3. Paragrafo intro cluster spezzato (Gulpease 47.8 → 70.1)
4. 10 internal link body iniettati manualmente con anchor contestuali (da 0 a 10)
5. Logo Engie, Asm, Acea aggiornati al nuovo URL richiesto
6. Partner status: solo Engie `true`, Asm+Acea `false`

### TODO pre-deploy
- Confermare PSV reale aprile 2026 (ora 0,35 €/Smc placeholder) → rilanciare pipeline → tutti 15 prezzi ricalcolati
- FAQ 7 Q/A in metadata ancora `TODO_QUESTION_N` — scrivere manualmente
- Verificare live numero verde 02 94 75 68 03 su papernest.it/contact/
- Quando disponibili offerte fornitori specifiche → aggiungere `accordion_fornitori` e rilanciare assemble
