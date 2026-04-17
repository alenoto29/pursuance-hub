# Page Check Report

**URL**: https://www.papernest.it/luce-gas/operazioni/disdetta-luce-gas/gas/
**Data analisi**: 2026-04-17
**Link pool version**: 2026-04-17 (674 pagine, CSV `nrj0_17_04_export (1).csv`)
**Ultima modifica pagina dichiarata**: 16 aprile 2026 14:05
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**0 critici | 9 medi | 5 bassi**

| Metrica | Valore | Stato |
|---|---|---|
| Score italiano | 3/5 | ⚠ |
| Gulpease (media 4 campioni) | 47.8 | ✗ (target 55-70) |
| page_avg_ai | 1.2 | ✓ |
| page_avg_spam | 1.2 | ✓ |
| page_verdict heading | GREEN | ✓ |
| Internal link count | 11/10 | ✓ count, ⚠ 3 anchor generici |

Pass 2 eseguiti: **P1 si** (tutti GREEN), **P2 si** (0 finding pass 1), **P3 no** (finding al P1), **P4 no** (anchor issue al P1), **P5 no** (hours mismatch al P1)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Disdetta gas: come chiudere il contratto, quanto costa e in quanto tempo" | 72 | 12 | 0 | 0 | GREEN | — |
| H2 #1: "Come fare la disdetta del gas" | 29 | 6 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Quali dati servono" | 18 | 3 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Quanto costa la disdetta del gas?" | 33 | 6 | 0 | 0 | GREEN | — |
| H2 #4: "Tempi di cessazione e arrivo della bolletta di chiusura" | 55 | 9 | 0 | 0 | GREEN | — |
| H2 #5: "Moduli e contatti dei principali fornitori" | 42 | 6 | 0 | 0 | GREEN | — |
| H2 #6: "Articoli correlati che potrebbero interessarti" | 46 | 5 | 0 | 0 | GREEN | — |
| H2 #7: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: 1.2
- page_avg_spam: 1.2
- page_verdict: GREEN
- repeated_h2_starter: null

### Pass 2 (pass 1 tutto GREEN)
- **Filler subtle**: zero phrase AI hardcoded. Nessun "guida completa", "strumento utile", "soluzione efficace" negli H2.
- **Rhythm monotony**: lunghezze H2 in char = [29, 18, 33, 55, 42, 46, 3]. Std dev alta → ritmo vario OK.
- **Topic drift**: tutti H2 coerenti con H1 "disdetta gas" tranne H2 #6 (correlati) e #7 (FAQ), che sono nav sections legittime.

### Finding Pilastro 1

| # | Severita | Issue | Fix |
|---|---|---|---|
| H-1 | Basso | H2 #7 "FAQ" troppo corto (3 char, spam_score 10). Perde opportunita keyword | Rewrite: "Domande frequenti sulla disdetta del gas" |
| H-2 | Basso | H2 #6 "Articoli correlati che potrebbero interessarti" — filler soft "che potrebbero interessarti" | Rewrite: "Guide correlate: chiusura contatore, voltura, subentro" |

### Rewrite proposte

**H2 #7 "FAQ"**:
```
Original (ai=0 spam=10 GREEN — basso keyword value):
  "FAQ"

Rewrite:
  "Domande frequenti sulla disdetta del gas"
  ai=0 spam=0 verdict=GREEN (keyword "disdetta gas" aggiunta, rimossa abbreviazione)
```

**H2 #6 "Articoli correlati che potrebbero interessarti"**:
```
Original (GREEN ma filler subtle):
  "Articoli correlati che potrebbero interessarti"

Rewrite:
  "Guide correlate: chiusura, voltura e subentro contatore"
  ai=0 spam=0 verdict=GREEN (concreto, elenca argomenti, rimosso condizionale vago)
```

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F1 | "disattivare il contatore in circa 7-9 giorni lavorativi" (intro) | ARERA TIVG art. 15 | ⚠ | **Inconsistenza interna**: intro dice "7-9 giorni", H2 Tempi dice "circa 7 giorni complessivi" (2+5). Lo standard ARERA e 7gg max (2 venditore + 5 distributore). "7-9" non ha base normativa |
| F2 | "Contributo tecnico distributore: 30 euro (+ IVA)" | Delibera ARERA RTDG | ⚠ | Valore approssimato. Tariffa ARERA disattivazione PDR G4-G6 e variabile per delibera annuale. Senza data validita esplicita |
| F3 | "Oneri gestione venditore: tra 23 e 30 euro (+ IVA)" | Condizioni contrattuali fornitori | ⚠ | Forbice verosimile ma nessuna fonte citata ne data |
| F4 | "venditore inoltra la richiesta al distributore entro 2 giorni lavorativi" | ARERA TIVG | ✓ | Standard confermato |
| F5 | "distributore completa la disattivazione entro 5 giorni lavorativi" | ARERA TIVG | ✓ | Standard confermato |
| F6 | "bolletta di chiusura entro un massimo di 6 settimane dalla data di cessazione" | ARERA TIF (Testo Integrato Fatturazione) | ✓ | Confermato |
| F7 | "Per contatori fino alla classe G6 spetta un indennizzo automatico di 35 euro" | ARERA — indennizzo ritardo **attivazione** | ✗ | **Topic drift**: indennizzo 35 euro e previsto per RITARDO ATTIVAZIONE (TIQV), NON per disdetta. Citarlo in pagina disdetta e fuori contesto. Il link in-body "Indennizzo per il ritardo dell'attivazione del gas" conferma il topic drift |
| F8 | Orari CTA: "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | https://www.papernest.it/contact/ | ✗ | **Sabato sbagliato**: contact ufficiale dice consulenti "sab 9:00-17:30". Pagina dice 17:00 (30 min in meno). Presente in CTA box + intro body |
| F9 | "Ultima modifica il 16 aprile 2026 alle ore 14:05" | Timestamp WP | ✓ | Fresca (1 giorno fa) |

### Pass 2 (non eseguito — pass 1 produce finding)

### Finding Pilastro 2

| # | Severita | Issue | Fix |
|---|---|---|---|
| F-1 | Medio | Inconsistenza interna tempi: intro "7-9 giorni" vs corpo "circa 7 giorni" | Allineare a "massimo 7 giorni lavorativi" (standard ARERA) sia in intro che in corpo |
| F-2 | Medio | Prezzi senza data validita esplicita (contributo 30€, oneri 23-30€) | Aggiungere "aggiornato ad aprile 2026 — valori soggetti a revisione ARERA annuale" accanto ai prezzi |
| F-3 | Medio | Indennizzo 35€ citato in pagina disdetta ma e per ritardo attivazione | Rimuovere la menzione o spostarla in callout dedicato che chiarisca "applicabile alla nuova attivazione, non alla disdetta" |
| F-4 | Medio | Orari Sabato CTA sbagliati: 17:00 vs ufficiale 17:30 | Correggere a "Sabato 9:00-17:30" in tutti i CTA + intro body |

---

## 3. Qualita Italiano

### Metriche quantitative (4 campioni)

| Campione | Gulpease | Banda | Avg parole/frase |
|---|---|---|---|
| Intro (H1) | 50.1 | hard | 27.5 |
| Tempi (ARERA) | 38.6 | very hard | 27.0 |
| Quanto costa | 56.7 | hard | 15.0 |
| Come fare (procedura) | 45.9 | hard | 32.0 |
| **Media pagina** | **47.8** | **hard** | **25.4** |

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease media | 47.8 | 55-70 | ✗ |
| Avg parole/frase | 25.4 | 15-22 | ✗ |
| Distribuzione frasi | L/VL dominanti | 27/28/25/19 | ✗ |
| Registro | tu misto impersonale | tu consistente | ⚠ |

### Grammatica (pass dedicato)

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| G-1 | "ed il Sabato dalle 9:00 alle 17:00" — `ed` solo davanti a vocale identica | CTA box + intro body | Basso | "e il sabato dalle 9:00 alle 17:30" |

### Sintassi (pass dedicato)

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| S-1 | Intro frase 2 lunga 33 parole con 2 gerundi + subordinata: "Per inviare la richiesta ti bastano il codice PDR e l'ultima autolettura, tenendo conto di un costo variabile tra 30 e 60 euro piu IVA che troverai addebitato direttamente nella tua bolletta di chiusura" | Intro H1 | Medio | Spezzare in 2 frasi. Es.: "Per inviare la richiesta ti bastano il codice PDR e l'ultima autolettura. Il costo varia tra 30 e 60 euro piu IVA, addebitato nella bolletta di chiusura" |
| S-2 | Sample H2 "Tempi" 27 parole in frase unica con doppia subordinata ARERA | Primo paragrafo H2 #4 | Medio | Spezzare: "In base all'ARERA il venditore inoltra la richiesta al distributore entro 2 giorni lavorativi. Il distributore completa la disattivazione entro altri 5 giorni lavorativi" |
| S-3 | Paragrafo introduttivo H2 #1 ("Di seguito trovi...") e una sola frase di 32 parole | Primo paragrafo H2 #1 | Basso | Spezzare in 2 frasi o ridurre |

### Ortografia (pass dedicato)

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| O-1 | "dal Lunedi al Venerdi" — giorni settimana maiuscoli | CTA box + intro | Basso | "dal lunedi al venerdi" (minuscolo) |
| O-2 | "il Sabato" — giorno maiuscolo | CTA box + intro | Basso | "il sabato" |

### Coerenza

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| C-1 | Registro: intro usa "tu" ("ti permette", "ti bastano", "troverai"), ma H2 #5 usa impersonale/burocratico ("e fondamentale utilizzare la modulistica ufficiale", "inoltrare la documentazione tramite i canali di comunicazione previsti") | H2 #5 | Medio | Riscrivere in "tu": "Per chiudere la pratica correttamente usa la modulistica ufficiale del tuo fornitore e invia i documenti tramite i canali indicati" |
| C-2 | Tono marketing nei CTA ("Attiva la migliore offerta") vs tono informativo del corpo — mismatch di registro tra body e CTA | CTA box multipli | Basso | Sostituire "migliore offerta" con "offerta adatta a te" (gia usato in uno dei CTA mid) |

### Score: 3/5

Motivazione (rubrica pesata):
- Grammatica 30% → 4/5 (solo `ed il`)
- Sintassi 25% → 2/5 (frasi troppo lunghe, 25 parole/media)
- Registro 15% → 3/5 (tu misto impersonale in H2 #5)
- Coerenza topica 15% → 4/5 (indennizzo 35€ fuori tema)
- Ritmo 15% → 2/5 (distribuzione frasi sbilanciata verso L/VL, Gulpease 47.8)

Totale pesato: (4×0.30) + (2×0.25) + (3×0.15) + (4×0.15) + (2×0.15) = 1.20 + 0.50 + 0.45 + 0.60 + 0.30 = **3.05/5 → 3/5**

### Pass 2 (non eseguito — score < 4, finding gia al pass 1)

---

## 4. Internal Linking

### Summary
- **Total internal links in-body**: 11 (target >= 10) → ✓ count
- **Count status**: OK (11/10)
- Broken: 0
- Weak match / generic anchor: **3** (Medio)
- Link density: 11/2100 = 0.52 link / 100 parole (sotto target 1-3 → under-linking su pagina lunga)
- Unique targets: 11/11 = 100% ✓

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "codice PDR" | /luce-gas/contatore/gas/pdr/ | 1.00 | OK | — |
| L2 | "autolettura finale" | /luce-gas/contatore/gas/lettura/ | 0.67 | OK | — |
| L3 | "sigillo" | /luce-gas/contatore/gas/sigilli/ | 0.80 | OK | — |
| L4 | "Enel Energia" | /luce-gas/fornitori-energia-elettrica/enel/ | 1.00 | OK | — |
| L5 | "disdetta di Enel" | /luce-gas/fornitori-energia-elettrica/enel/disdetta/ | 1.00 | OK | — |
| L6 | "Edison Energia" | /luce-gas/fornitori-energia-elettrica/edison/ | 1.00 | OK | — |
| L7 | "disdetta di Edison" | /luce-gas/fornitori-energia-elettrica/edison/disdetta/ | 1.00 | OK | — |
| L8 | **"Leggi la nostra guida"** | /luce-gas/contatore/gas/chiusura/ | 0.00 | Medio | Anchor generico. Replace: "chiusura del contatore gas" |
| L9 | **"Scopri come procedere"** | /luce-gas/trasloco/subentro-contatore/ | 0.00 | Medio | Anchor generico. Replace: "subentro del contatore gas" |
| L10 | **"Leggi i dettagli"** | /luce-gas/trasloco/voltura-contatore/ | 0.00 | Medio | Anchor generico. Replace: "voltura del contatore gas" |
| L11 | "Indennizzo per il ritardo dell'attivazione del gas" | /luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-gas/ | 0.85 | ⚠ Topic | Anchor OK ma **link fuori topic** (attivazione in pagina disdetta). Vedi F-3 |

### Proposte link da aggiungere (5 upgrade richiesti data count >= 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "disdetta luce e gas" | /luce-gas/operazioni/disdetta-luce-gas/ | 1.00 | **Intro H1, frase 1**: dopo "la disdetta del gas ti permette di disattivare il contatore". Linkare "disdetta" alla pagina parent per pillar structure |
| P2 | "bolletta di chiusura" | /luce-gas/bolletta/chiusura/ | 1.00 | **H2 #4 "Tempi di cessazione", primo paragrafo, ultima frase**. Pagina dedicata alla bolletta di chiusura esiste nel pool ma non e linkata, anche se H2 parla esattamente di quel topic |
| P3 | "disdetta Iren" | /luce-gas/fornitori-energia-elettrica/iren/disdetta-contratto/ | 1.00 | **H2 #5 "Moduli e contatti", paragrafo fornitori**, dopo Edison. Pagina cita "principali fornitori" ma linka solo Enel + Edison: aggiungere Iren come 3 ° fornitore top |
| P4 | "disdetta Engie" | /luce-gas/fornitori-energia-elettrica/engie/disdetta-contratto/ | 1.00 | **H2 #5 "Moduli e contatti", paragrafo fornitori**, dopo Iren. 4 ° fornitore top |
| P5 | "cessazione amministrativa" | /luce-gas/operazioni/cessazione-amministrativa/ | 0.80 | **H2 #4 "Tempi di cessazione", primo paragrafo**. Disambiguare cessazione volontaria vs amministrativa con link contestuale |
| P6 (upgrade) | "chiusura del contatore gas" | /luce-gas/contatore/gas/chiusura/ | 1.00 | **H2 #6 "Articoli correlati"** — sostituire anchor L8 |
| P7 (upgrade) | "subentro del contatore gas" | /luce-gas/trasloco/subentro-contatore/ | 1.00 | **H2 #6 "Articoli correlati"** — sostituire anchor L9 |
| P8 (upgrade) | "voltura del contatore gas" | /luce-gas/trasloco/voltura-contatore/ | 1.00 | **H2 #6 "Articoli correlati"** — sostituire anchor L10 |
| P9 | "recesso del contratto luce e gas" | /luce-gas/operazioni/recesso-contratto-luce-gas/ | 1.00 | **H2 #1 "Come fare la disdetta", nel paragrafo normativo**: disambiguare disdetta (fine fornitura) vs recesso (cambio fornitore) |
| P10 | "bolletta gas" | /luce-gas/bolletta/gas/ | 1.00 | **H2 #3 "Quanto costa", primo paragrafo**, dove si cita la bolletta |

### Cannibalization flags

**Parent page overlap**: `/luce-gas/operazioni/disdetta-luce-gas/` (Disdetta luce e gas) vs `/luce-gas/operazioni/disdetta-luce-gas/gas/` (pagina auditata). Fingerprint overlap alto. Consigliato: pagina GAS si differenzi chiaramente per intent ("disdetta solo gas") e linki la parent via breadcrumb + in-body (vedi P1).

### Pass 2 (non eseguito — anchor issue al pass 1)

---

## 5. CTA Consistency

### Intent extracted from H1
- H1: "Disdetta gas: come chiudere il contratto, quanto costa e in quanto tempo"
- Primary intent: **Informare** (come chiudere) + secondario **Trasloco/operazioni**
- **Misalignment con CTA**: tutti i CTA spingono "Attiva offerta gas" → intent CTA = **Attivare**. Utente che cerca disdetta non vuole attivare.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA1 | "Chiama senza impegno" | call | top (header) | Numero non mostrato in estratto |
| CTA2 | "Attiva gratis un'offerta in 5 minuti" | btn | top (sotto hero) | — |
| CTA3 | "Chiama Papernest e attiva la migliore offerta gas per te per risparmiare in bolletta!" | call | mid | No phone visibile. Orari "Lun-Ven 9:00-20:00, Sab 9:00-17:00" |
| CTA4 | "Risparmia in bolletta! Attiva con Papernest l'offerta piu adatta a te!" | btn | mid | — |
| CTA5 | "Chiama Papernest e attiva la migliore offerta gas per te per risparmiare in bolletta!" | call | bottom | No phone visibile. Orari come CTA3 |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA-1 | **Intent mismatch H1 vs CTA**: pagina su disdetta, tutti i CTA spingono attivazione offerta. Utente in fase "chiudere" non e in fase "attivare" | **Medio** | Rimpiazzare almeno 1 CTA con action-match disdetta: "Hai bisogno di aiuto con la disdetta? Chiama Papernest" oppure "Ti serve una nuova offerta dopo la disdetta? Confrontale qui" (transition logic esplicita) |
| CTA-2 | **Orari Sabato sbagliati**: CTA box dice "Sabato 9:00-17:00", ufficiale https://www.papernest.it/contact/ dice consulenti "sabato 9:00-17:30" | **Medio** | Correggere a "Sab 9:00-17:30" in CTA3, CTA5, intro body |
| CTA-3 | **Phone mancante visibile**: CTA3 + CTA5 dichiarano "Chiama Papernest" ma estratto non mostra il numero nel box (o e dietro un click-to-call senza numero visibile) | Basso | Verificare che il numero sia stampato nel box CTA (best practice papernest) |
| CTA-4 | Consistenza wording: 2 CTA diversi usano "migliore offerta" (CTA3/CTA5) e "offerta piu adatta a te" (CTA4). Mix registro marketing vs consulenziale | Basso | Uniformare su "offerta piu adatta a te" (meno superlativo) |
| CTA-5 | Density: 5 CTA su pagina ~2100 parole → 1 CTA ogni 420 parole. OK, ma 3 su 5 hanno testo "attivazione offerta": ripetizione | Basso | Diversificare: 1 CTA disdetta-help, 2 attivazione offerta, 1 calcolo risparmio |
| CTA-6 | C7 Legal proximity: CTA "Attiva in 5 minuti" senza nota su tempi reali attivazione (7-10gg). Friction mismatch | Basso | Aggiungere micro-copy: "Attivazione conferma in 5 min, fornitura effettiva entro 7-10gg" |

### Pass 2 (non eseguito — finding al pass 1)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Medio] CTA intent mismatch** — pagina disdetta con tutti CTA "attivazione". Sostituire almeno 1 CTA con "aiuto disdetta" per matching intent H1. Vedi CTA-1.
2. **[Medio] Orari Sabato sbagliati** (17:00 vs 17:30 ufficiale) presenti in 3 punti (CTA3, CTA5, intro body). Vedi F-8 / CTA-2. Fonte: https://www.papernest.it/contact/.
3. **[Medio] Link pillar mancante `/luce-gas/bolletta/chiusura/`** — H2 "Tempi" parla esattamente di bolletta di chiusura ma non la linka. Aggiungere. Vedi P2.
4. **[Medio] Indennizzo 35€ topic drift** — valore applicabile a ritardo attivazione, non a disdetta. Rimuovere o riformulare con callout esplicito. Vedi F-3.
5. **[Medio] Inconsistenza tempi** "7-9 giorni" intro vs "7 giorni" corpo. Allineare su "massimo 7 giorni lavorativi" (standard ARERA 2+5). Vedi F-1.

### Riassunto finding

- **Critici**: 0
- **Medi**: 9 (F-1 tempi, F-2 prezzi senza data, F-3 indennizzo fuori tema, F-4 orari sabato, S-1 intro periodo lungo, S-2 ARERA periodo lungo, C-1 registro impersonale H2#5, CTA-1 intent mismatch, CTA-2 orari — L8/L9/L10 aggregati in P6/P7/P8)
- **Bassi**: 5 (H-1 FAQ corto, H-2 articoli correlati filler, G-1 `ed il`, O-1/O-2 maiuscole giorni, C-2 tono, CTA-3/CTA-4/CTA-5/CTA-6 misc)
- **Upgrade anchor**: 3 anchor generici da sostituire (L8, L9, L10)
- **Link da aggiungere**: 5+ proposte prioritarie (P1-P5) + 2 extra (P9, P10)

**Verdetto motivato**: 0 critici + 9 medi > 2 → **Fix necessari ⚠**. Non "Pubblicabile" perche score italiano 3/5 < 4 e Gulpease 47.8 fuori range 55-70. Dopo fix prioritari + sintassi periodo → target pubblicabile.

---

*Report generato con page-checker v2 — 2026-04-17. 5 pilastri analizzati. Pass 2 P1 eseguito (pass 1 tutto GREEN). Pass 2 P2-P5 non eseguiti perche pass 1 ha prodotto finding.*
