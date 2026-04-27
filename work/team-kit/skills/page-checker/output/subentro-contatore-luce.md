# Page Check Report

**URL**: https://www.papernest.it/luce-gas/trasloco/subentro-contatore/luce/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (674 entries) — 7 giorni, OK
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 9 medi | 7 bassi**

Score italiano: 3.5/5  |  Gulpease media: 53.6  |  page_avg_ai: 1.9  |  page_avg_spam: 3.1

Pass 2 eseguiti: P1 sì | P2 sì (pass 1 trovato già 1 critico, ma pass 2 eseguito per rigore) | P3 sì | P4 sì (count >= 10) | P5 no (trovato finding critico al pass 1)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Subentro Luce: guida pratica per riattivare la fornitura" | 56 | 8 | 0 | 0 | GREEN | — |
| H2 #1: "Quanto costa riattivare la luce? Le spese fisse e variabili" | 59 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "In quanti giorni si accende la luce: le tempistiche di legge" | 60 | 11 | 0 | 0 | GREEN | — |
| H2 #3: "Documenti e dati: cosa tenere a portata di mano per la richiesta" | 64 | 12 | 0 | 0 | GREEN | — |
| H2 #4: "Come fare un subentro luce online" | 33 | 6 | 5 | 0 | GREEN | query_like_start |
| H2 #5: "Enel, Eni, Iren o altri: quale fornitore scegliere? (e attivare l'offerta migliore)" | 83 | 13 | 10 | 25 | GREEN (borderline) | double_structure, superlative:miglior, too_long:83ch |
| H2 #6: "Casi Particolari (Contatore moroso e allaccio rete)" | 51 | 7 | 0 | 0 | GREEN | — |
| H2 #7: "Articoli correlati" | 18 | 2 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **1.9**
- page_avg_spam: **3.1**
- page_verdict: **GREEN**
- repeated_h2_starter: null (starters variati: "Quanto", "In quanti", "Documenti", "Come", "Enel", "Casi", "Articoli")

### Findings strutturali

| # | Issue | Severità | Fix |
|---|---|---|---|
| H-1 | H2 #5 ha 83 char, doppia struttura (? + parentesi), superlativo "migliore". Borderline GREEN ma somma dei segnali dà score 25 spam | Basso | Vedi rewrite sotto |
| H-2 | H2 #6 usa "Casi Particolari" con Title Case (iniziali maiuscole non richieste in italiano) | Basso | Usare "Casi particolari (contatore moroso e allaccio rete)" |
| H-3 | H2 #7 "Articoli correlati" è molto corto (18 ch) e generico vs gli altri H2 descrittivi — ma è una convenzione accettabile per sezioni di chiusura | — | Accettato |

### Rewrite proposte

**Original H2 #5** (ai=10 spam=25 GREEN borderline):
"Enel, Eni, Iren o altri: quale fornitore scegliere? (e attivare l'offerta migliore)"
Reasons: double_structure, superlative:miglior, too_long:83ch

**Rewrite** (ai=0 spam=0 GREEN):
"Subentro con Enel, Eni, Iren o altro fornitore: come scegliere la tariffa giusta"
Changes: rimosso "migliore", accorciato a 79 ch, rimosso double structure con parentesi, keyword "subentro" ricomparsa.

### Pass 2 (filler subtle + monotony + topic drift)

- **Filler subtle**: ricerca di "strumento utile", "guida completa", "soluzione efficace" negli H2 → 0 match
- **Rhythm monotony**: lunghezze H2 in char: 59, 60, 64, 33, 83, 51, 18 → **varianza alta** (σ ≈ 22). Pass ✓
- **Topic drift H1 vs H2s**: H1 "Subentro luce" → tutti gli H2 trattano subentro luce (costi, tempi, documenti, online, fornitore, casi particolari, correlati). Topic coeso ✓
- **H3 strutturale**: H3 "L'elenco dei dati necessari Ecco cosa ti chiederà l'operatore per procedere con il subentro energia elettrica" — **13 parole con concatenazione di due frasi senza punteggiatura** (Medio, vedi Finding M-7 sotto)

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "Oneri amministrativi (ARERA) 25,51 € + IVA" | [ARERA Atlante per il consumatore + Delibera 630/2023/R/EEL](https://www.arera.it/atlante-per-il-consumatore/gas/il-contratto/voltura-e-subentro/quanto-costa-effettuare-una-voltura-o-un-subentro) | ⏰ **Obsoleto** | Dal 1 gennaio 2024 (Delibera 630/2023) gli oneri amministrativi verso il distributore per subentro/voltura/allaccio **sono stati azzerati**. Valore corretto: **0 € (no contributo)**. Il "costo gestione pratica" di ~23 € resta a discrezione del fornitore nel mercato libero |
| 2 | "Nel servizio di maggior tutela... il costo di gestione della pratica è imposto per legge a circa 23 € fissi" | ARERA + facile.it + luce-gas.it | ✓ Confermato | 23 € fissi confermati nel servizio tutelato (dove ancora applicabile, clienti vulnerabili) |
| 3 | "Imposta di bollo 16,00 €" | Agenzia delle Entrate (bollo contratto) | ✓ Confermato | Importo standard imposta di bollo per contratti |
| 4 | "Deposito cauzionale fino a un max di 90 €" | ARERA | ⚠ Non confermato specificamente | Il deposito cauzionale varia per fascia di potenza impegnata (tipicamente 11,50 €/kW). Su 3 kW = ~35 €, su 6 kW = ~69 €. "Max 90 €" è impreciso: su >7 kW può superare. Aggiungere contesto. |
| 5 | "Esborso totale si aggira tra i 60 € e i 120 €" | Derivazione dalle voci sopra | ⚠ Non confermato | La somma di imposta di bollo (16) + gestione fornitore (20-30) + deposito (0-90) = 36-136 €. Il range 60-120 è plausibile ma incoerente con l'eliminazione degli oneri ARERA (claim #1). Da rifare dopo correzione claim #1 |
| 6 | "Tempo massimo di 7 giorni lavorativi" | [ARERA Atlante per il consumatore](https://www.arera.it/atlante-per-il-consumatore/gas/il-contratto/voltura-e-subentro/come-si-richiede-il-subentro-e-quanto-tempo-occorre) | ✓ Confermato | 2 gg fornitore → distributore + 5 gg attivazione = 7 gg lavorativi |
| 7 | "Invio pratica max 2 giorni" | ARERA | ✓ Confermato | |
| 8 | "Attivazione tecnica max 5 giorni" | ARERA | ✓ Confermato | |
| 9 | "Codice POD: 14 caratteri, inizia con IT" | ARERA | ✓ Confermato | |
| 10 | "Servizio clienti: Lun-Ven 9:00-20:00, Sab 9:00-17:00" | [papernest.it/contact/](https://www.papernest.it/contact/) | ✗ **Errato** | Orari ufficiali consulenti Papernest: **Lun-Ven 9:00-20:00, Sab 9:00-17:30** (non 17:00). Discrepanza mezz'ora su sabato. |
| 11 | "Rating 4,8/5 su Trustpilot" | Trustpilot | ⚠ Non verificato in questa audit | Claim generico, da verificare live. Trustpilot è menzionato nel callout ma secondo `feedback_no_trustpilot_reviews.md` questo rating **non va inserito** come proof point (Papernest usa solo YouTube/Reddit/Facebook/X come social proof). |
| 12 | "Più di 1 Milione di clienti si rivolgono a noi" | Papernest corporate | ⚠ Non verificato | Claim aziendale riutilizzato, coerente con comunicazione papernest |
| 13 | "A differenza del gas, per l'energia elettrica non serve quasi mai la visita del tecnico" | ARERA + distributori | ✓ Confermato | Contatori 2G tele-letti permettono riattivazione remota |
| 14 | "Ultima modifica il 25 marzo 2026" | Metadata pagina | ✓ Confermato | Data presente, OK |
| 15 | Elenco fornitori menzionati (Enel, Eni, Iren, A2A, E.ON, Acea, Sorgenia, Poste, Edison, Bluenergy, Sinergy, Pulsee, NeN) | Siti ufficiali fornitori | ✓ Confermato | Tutti fornitori realmente attivi sul mercato IT |

### Pass 2 (nonostante già 1 critico trovato, pass 2 eseguito per rigore)

- **Citazioni datate**: "Dal 1 gennaio 2024" mai citato esplicitamente come taglio oneri → **Basso** (sarebbe utile aggiungerlo per contesto del lettore)
- **Unità di misura**: 60€, 120€, 25,51€ → **€ attaccato al numero senza spazio**. Convenzione tipografica italiana vuole spazio insecabile ("60 €"). **Basso**
- **Claim tautologici**: "la luce verrà accesa in un tempo massimo di 7 giorni lavorativi" → non tautologico, specifico
- **"Oltre 1 milione"**: numerus approssimato ma non datato (di quando è questo dato?) → **Basso**

---

## 3. Qualità Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Avg parole/frase (media 4 campioni) | 20.9 | 21 | ✓ |
| Avg word length | ~5.0 | 4.5-5.2 | ✓ |
| Gulpease campione 1 (intro H2.1) | 62.6 | 55-70 | ✓ |
| Gulpease campione 2 (H2.4 online) | 49.6 | 55-70 | ✗ hard |
| Gulpease campione 3 (H3 POD) | 50.3 | 55-70 | ✗ hard |
| Gulpease campione 4 (FAQ Q1) | 51.8 | 55-70 | ✗ hard |
| **Gulpease media pagina** | **53.6** | 55-70 | ⚠ appena sotto range |
| Registro | tu | tu | ✓ |

### Grammatica

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| G-1 | "È una stringa alfanumerica di 14 caratteri che inizia sempre con la sigla "IT"" — **corretto**, ma in tutto il body `POD` è trattato come sigla mentre "Point of Delivery" è scritto senza italico/corsivo | H3 POD | Basso | Mettere "Point of Delivery" in *corsivo* alla prima occorrenza |
| G-2 | "Evitando code agli sportelli e call center infiniti, puoi gestire la riattivazione..." — gerundio con valore strumentale OK, ma il soggetto implicito del gerundio è ambiguo (tu? la piattaforma?) | H2 #4 paragrafo 1 | Basso | Esplicitare: "Grazie alla procedura online puoi evitare le code e gestire..." |
| G-3 | "Essendo il contatore libero da vincoli, puoi scegliere..." — costrutto OK, ma formale | H2 #5 paragrafo 1 | — | Accettabile |
| G-4 | "potrai richiedere un nuovo subentro dimostrando di non avere legami di parentela con il moroso" — **fattualmente dubbio**: non è solo questione di parentela, è questione di titolo di possesso/contratto. Imprecisione fattuale più che grammaticale | H2 #6 moroso | Medio | Riformulare: "potrai richiedere un nuovo subentro a tuo nome, dimostrando di essere il nuovo intestatario della casa" |

### Sintassi

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| S-1 | "A differenza del gas, per l'energia elettrica non serve quasi mai la visita del tecnico a casa. Il contatore viene riattivato telematicamente da remoto: un bel vantaggio in termini di velocità!" — **punto esclamativo** in contesto informativo | H2 #2 chiusura | Basso | Sostituire "!" con "." — tono troppo entusiasta |
| S-2 | "Un processo paperless, sicuro e incredibilmente più veloce." — **frase nominale + "incredibilmente"** (vague intensifier AI-signal) | H2 #4 chiusura | Medio | Riformulare: "Un processo interamente digitale, sicuro e molto più veloce rispetto allo sportello." |
| S-3 | "un bel vantaggio in termini di velocità!" — **colloquiale** ("un bel"), fuori registro informativo | H2 #2 chiusura | Basso | "un vantaggio importante per la rapidità di riattivazione" |
| S-4 | H3 "L'elenco dei dati necessari Ecco cosa ti chiederà l'operatore per procedere con il subentro energia elettrica" — **concatenazione di due proposizioni senza punteggiatura** (parrebbe errore di inserimento WP, due H3 fusi) | H2 #3 sottosezione | Medio | Separare: H3 "L'elenco dei dati necessari", poi paragrafo "Ecco cosa ti chiederà l'operatore..." |
| S-5 | "Puoi trovare questo codice in due modi:" — corretto ma i due bullet sotto iniziano uno con gerundio ("Leggendo") e l'altro con gerundio ("Premendo"): coerenza OK | H3 POD | — | Accettabile |

### Ortografia

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| O-1 | "60€ e i 120€" — **no spazio tra numero e simbolo €** (convenzione tipografica italiana richiede spazio insecabile) | H2 #1 intro | Basso | "60 € e 120 €" |
| O-2 | "Lunedì", "Venerdì", "Sabato" — **giorni della settimana capitalizzati** nel callout ("dal Lunedì al Venerdì...il Sabato"). Convenzione italiana: minuscolo | Callout ripetuto | Medio | "dal lunedì al venerdì... il sabato" |
| O-3 | "Casi Particolari" nell'H2 #6 → **Title Case** non necessario | H2 #6 | Basso | "Casi particolari" |
| O-4 | "Assolutamente sì" — virgola mancante dopo "Assolutamente" (non obbligatoria, stilistica) | FAQ Q1 risposta | — | Accettabile |
| O-5 | "milioni di italiani" — "italiani" qui è sostantivo ("di italiani" = "di cittadini italiani"): secondo C3 patterns deve essere **Italiani maiuscolo**. Attualmente minuscolo | H2 #4 intro | Basso | "milioni di Italiani" (o riformulare: "milioni di persone in Italia") |

### Coerenza

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| C-1 | **Registro tu coerente** in tutto il body | — | ✓ | OK |
| C-2 | **Lessico oscillante**: "fornitore" (prevalente) / "compagnia energetica" / "venditore" / "operatore" (quest'ultimo per il call-center). Coerenza non male ma 3 sinonimi su concetto unico attivano AI-signal | Diverse sezioni | Basso | Scegliere "fornitore" come termine primario e usarlo coerentemente; riservare "operatore" solo al call-center |
| C-3 | **Logos fornitori** in H2 #5 mostrati: "A2A, E.ON, Iren" — ma **il testo cita "Enel, Eni, Iren"** nel titolo e "Eniplenitude Iren o A2A" nel corpo. Enel ed Eni sono nel titolo ma non nei logos? Incoerenza visiva-testuale | H2 #5 | Medio | Allineare logos a brand citati nel testo: aggiungere Enel+Eni o cambiare titolo |
| C-4 | **Tono**: "Fai il tuo subentro alla velocità della luce! ⚡️" — emoji + claim marketing aggressivo, fuori tono informativo-pratico papernest | Callout | Medio | Rivedere wording: "Attiva il tuo subentro luce in pochi minuti — ti aiutiamo noi" |
| C-5 | Coerenza topica H2 per H2: ogni H2 tratta il tema promesso | — | ✓ | OK |

### Benchmark Paisa (distribuzione frasi dai 4 campioni)

Campioni totali: 12 frasi. Distribuzione stimata:
- Short (5-12 parole): 2/12 = 17% (target 27%) ⚠ basso
- Medium (13-20 parole): 6/12 = 50% (target 28%) ⚠ alto
- Long (21-30 parole): 3/12 = 25% (target 25%) ✓
- Very long (31+): 1/12 = 8% (target 19%) ⚠ basso

Testo **sbilanciato verso medie** → poco ritmo. Benefici da introdurre 2-3 short punch sentence nell'intro di ogni H2.

### Score 3.5/5

**Motivazione pesata**:
- Grammatica/ortografia (30%): 3.5/5 — errori minori (spazio €, maiuscole giorni, "italiani" minuscolo) + 1 imprecisione fattuale (G-4 moroso)
- Sintassi/analisi periodo (25%): 3/5 — concatenazione H3 (S-4), frase nominale H2 #4, intensificatori vaghi ("incredibilmente", "un bel vantaggio")
- Registro/tono (15%): 3.5/5 — tu coerente, ma callout con emoji e "alla velocità della luce" fuori registro
- Coerenza topica/lessicale (15%): 4/5 — topic coeso, lessico con sinonimi cycling minore, incoerenza logos-testo
- Ritmo/varietà (15%): 3/5 — distribuzione frasi sbilanciata, poche short, poche very long

### Pass 2 (4° campione aggiunto + check tono dedicato)

- Campione 4 aggiunto (FAQ Q1): Gulpease 51.8 hard → conferma trend
- Pass dedicato punteggiatura: trovati O-1 (spazio €), S-1 (!), O-4 (virgola opzionale). Documentato.
- Pass dedicato tono: trovato C-4 (callout emoji + "velocità della luce"). Documentato.

---

## 4. Internal Linking

### Summary
- Total internal in-body links: **13** (target >= 10 ✓)
- Count status: **OK >= 10**
- Broken: 0 | Weak match: 1 | Generic anchors: 0 (nessun "clicca qui" o "scopri di più" letterale in body)
- Link density: ~1.8 link / 100 parole (target 1-3) ✓
- Unique targets: 13/13 (100%) ✓

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "subentro utenze" | /luce-gas/trasloco/subentro-contatore/ | 0.67 | OK | — |
| 2 | "codice POD" | /luce-gas/contatore/luce/pod/ | 0.80 | OK | — |
| 3 | "servizio di maggior tutela" | /luce-gas/mercato-energetico/mercato-tutelato/ | 0.67 | OK | — |
| 4 | "mercato libero" | /luce-gas/mercato-energetico/mercato-libero/ | 1.00 | OK | — |
| 5 | "confrontare le tariffe" | /luce-gas/compara/offerte-luce-piu-convenienti-mercato-libero/ | 0.33 | Weak | Anchor troppo generico rispetto al target molto specifico. Proposta: "confronta le offerte luce più convenienti del mercato libero" |
| 6 | "documenti per il trasloco" | /luce-gas/trasloco/requisiti-documentazione/ | 0.50 | OK | — |
| 7 | "subentro con Eniplenitude" | /luce-gas/fornitori-energia-elettrica/eni-plenitude/subentro/ | 0.75 | OK | — |
| 8 | "la corrente viene sospesa" | /luce-gas/bolletta/morosita/distacco-luce/ | 0.20 | Mismatch | Anchor narrativo non descrittivo. Proposta: "distacco della luce per morosità" |
| 9 | "non sei tenuto a saldare i debiti" | /luce-gas/trasloco/subentro-contatore/luce/come-riattivare-contatore-staccato/ | 0.00 | **Deceptive** (L2 < 0.10) | **Critico** — anchor parla di "debiti" ma URL parla di "riattivare contatore staccato". Proposta: "come riattivare un contatore staccato" |
| 10 | "allacciamento del contatore" | /luce-gas/trasloco/allacciamento-contatore/ | 1.00 | OK | — |
| 11 | "Cambio residenza" | /luce-gas/trasloco/cambio-residenza/ | 1.00 | OK | — |
| 12 | "Voltura Mortis Causa" | /luce-gas/trasloco/voltura-contatore/mortis-causa/ | 1.00 | OK | — |
| 13 | "Guida al trasloco" | /luce-gas/trasloco/ | 0.50 | OK | — |

### Proposte link da aggiungere (count >= 10, ma 5 upgrade richiesti per completezza)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| U-1 | "tariffe a prezzo fisso" | /luce-gas/compara/offerte-luce/prezzo-fisso/ | 0.85 | H2 #5 "Enel, Eni, Iren..." / paragrafo 1 / frase "Valuta bene se optare per un **prezzo fisso** o un prezzo indicizzato" |
| U-2 | "offerte a prezzo indicizzato" | /luce-gas/compara/offerte-luce/prezzo-variabile/ (verificare esistenza nel pool) | 0.70 | H2 #5 / paragrafo 1 / frase "...o un **prezzo indicizzato** (per sfruttare i cali del mercato all'ingrosso)" |
| U-3 | "voltura contatore" | /luce-gas/trasloco/voltura-subentro/ | 0.80 | H2 #6 / chiusura — aggiungere frase "Se invece il vecchio intestatario ha pagato regolarmente, puoi valutare una **voltura del contatore** al posto del subentro." |
| U-4 | "contatori elettronici" | /luce-gas/contatore/luce/ (verificare) | 0.60 | H2 #2 / paragrafo 2 / frase "il distributore... invia l'impulso a distanza al tuo **contatore elettronico**" |
| U-5 | "subentro con Enel" | /luce-gas/fornitori-energia-elettrica/enel/ (verificare nel pool) | 0.80 | H2 #5 / paragrafo 2 — menzione "Enel" in H2 senza link, mentre "Eniplenitude" è linkato |
| U-6 | "indennizzo automatico ritardo attivazione" | /luce-gas/trasloco/subentro-contatore/ritardo-attivazione-indennizzo-luce/ (match nel pool) | 0.75 | H2 #2 / chiusura — aggiungere frase su diritto di indennizzo (35€/70€/105€) per ritardo del distributore |

### Cannibalization flags

Potenziale sovrapposizione con pagina **/luce-gas/trasloco/subentro-contatore/** (pillar madre — 6+ token condivisi): "subentro contatore luce". Intento differenziato (pillar = luce+gas insieme; questa pagina = solo luce). Rischio moderato, monitorare posizionamento.

Anche **/luce-gas/trasloco/voltura-subentro/** condivide fingerprint (voltura + subentro). Queste 3 URL formano un cluster; garantire canonicalizzazione/intent differenziati.

### Pass 2 (soglia missed-opportunity abbassata a 0.50)

Soglia abbassata. Opportunità aggiuntive emerse:
- "carta d'identità" in H2 #4 → no pagina pool dedicata, skip
- "pagamento automatico tramite conto corrente" in H2 #3 → no pagina domiciliazione in pool, skip
- "deposito cauzionale" in H2 #1 → possibile target `/luce-gas/bolletta/deposito-cauzionale/` se esiste nel pool; da verificare

---

## 5. CTA Consistency

### Intent H1
Primary intent: **Trasloco / Attivare** (H1 "guida pratica per riattivare la fornitura" — intent dual: informativo + trigger attivazione)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | Link/Callout | Header (ripetuto 2x) | nessun numero esplicito |
| 2 | "Attiva gratis un'offerta in 5 minuti" | Callout | Sotto H1 | — |
| 3 | "Fai il tuo subentro alla velocità della luce! ⚡️ Chiama per risparmiare tempo e denaro" | Callout | Centro + fine (ripetuto) | Lun-Ven 9:00-20:00 / Sab 9:00-**17:00** |
| 4 | "Ti aiutiamo noi a trovare l'offerta giusta e a riattivare la luce!" | Link callout | Sotto H3 POD | — |
| 5 | "Leggi l'articolo" | Link | Sezione "Articoli correlati" (3x) | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| CT-1 | **Orari errati**: callout dice "Sab 9:00 alle 17:00" mentre pagina ufficiale `/contact/` dice "Sab 9:00 alle 17:30" (consulenti Papernest) | **Critico** | Aggiornare orari sabato a 17:30 su tutti i callout e footer riga pertinente |
| CT-2 | **Nessun numero di telefono esplicito** nei CTA "Chiama". Pagina ufficiale mostra **02 94 75 68 03** | Medio | Rendere visibile il numero nel callout principale (molti utenti non cliccano senza vedere il numero). Può essere integrato nel callout "Fai il tuo subentro alla velocità della luce" |
| CT-3 | **Tono callout fuori registro**: "alla velocità della luce! ⚡️" + emoji. Tono marketing, contrasta con registro informativo-pratico del body | Medio | Riformulare: "Attiva il subentro luce in pochi minuti: ti guidiamo noi, senza costi aggiuntivi" |
| CT-4 | **Inconsistenza CTA**: CTA #1 ("Chiama senza impegno") + CTA #2 ("Attiva gratis un'offerta in 5 minuti") + CTA #3 ("Fai il tuo subentro... Chiama") → 3 wording diversi per azioni simili. Manca un claim CTA coerente | Medio | Unificare: top "Parla con un consulente" / mid "Attiva il subentro in 5 minuti" / bottom "Chiama Papernest 02 94 75 68 03" |
| CT-5 | **Claim "gratis"** in CTA #2 e "senza costo aggiuntivo" in CTA #3: ok (servizio consulenza è gratis) ma posizionarlo vicino a una price mention (imposta bollo, gestione) può creare dissonanza | Basso | Chiarire: "Consulenza gratuita. Il subentro ha solo le imposte di legge e l'eventuale quota di gestione del fornitore scelto." |
| CT-6 | **"Leggi l'articolo"** ripetuto 3x in "Articoli correlati" → anchor generico (violazione anche L3 del pilastro 4) | Basso | Usare il titolo dell'articolo come anchor: "Cambio residenza: come sincronizzare", "Voltura Mortis Causa", "Guida al trasloco utenze" |
| CT-7 | **Mancanza di legal/compliance proximity** (C7): nei callout di attivazione, manca link/mention diritto di ripensamento e trasparenza costi. Aggiungere anche solo "Hai 14 giorni di ripensamento dopo l'attivazione" | Medio | Aggiungere micro-copy sotto callout "Attiva": "14 giorni di recesso garantiti" con link a /recesso-contratto-luce-gas/ |

### Verdict: **Misaligned ✗** (trovato 1 critico CT-1 + 4 medi CT-2/3/4/7)

### Pass 2 non richiesto (finding critico già trovato al pass 1), ma documentato a parte:

Re-check phone live: `02 94 75 68 03` su contact page → nella pagina non compare numero esplicito, solo testo "Chiama". Confermato finding CT-2.

Re-check orari: contact page Papernest distingue due servizi:
- **Consulenti** (quello che risponde ai lead di questa pagina): "Lun-Ven 9:00-20:00, Sab 9:00-17:30"
- **Clienti esistenti**: "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30"

La pagina mostra "Sab 9:00-17:00" → **errato di 30 min** sull'orario consulenti. Critico confermato.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Fact-check #1]** Rimuovere/aggiornare claim "Oneri amministrativi (ARERA) 25,51 € + IVA": dal 1 gennaio 2024 (Delibera ARERA 630/2023) questi oneri sono **azzerati** per subentro/voltura/allaccio. Rifare la tabella costi: rimuovere la riga ARERA 25,51 € o sostituirla con "Oneri amministrativi ARERA: 0 € (azzerati da gennaio 2024)". Ricalcolare il range "60-120 €" → corretto 36-136 € (bollo + gestione + deposito variabile).

2. **[Critico — CTA #1]** Correggere orari sabato nel callout: da "Sabato 9:00-17:00" a "**Sabato 9:00-17:30**" per allinearsi a papernest.it/contact/. Sostituzione di 30 minuti, ripetuta in 2+ callout sulla pagina.

3. **[Critico — Linking #9]** Sostituire anchor text "non sei tenuto a saldare i debiti" (match 0.00 con target) con "**come riattivare un contatore staccato**" — deceptive anchor corrente è un rischio E-E-A-T.

4. **[Medio — Sintassi S-4]** Correggere l'H3 concatenato "L'elenco dei dati necessari Ecco cosa ti chiederà l'operatore per procedere con il subentro energia elettrica": separare in H3 breve + paragrafo introduttivo. Errore evidente di pubblicazione WP.

5. **[Medio — Grammatica G-4 + Fact]** Riformulare paragrafo moroso H2 #6: da "potrai richiedere un nuovo subentro dimostrando di non avere legami di parentela con il moroso" a "potrai richiedere un nuovo subentro a tuo nome, presentando il titolo di possesso (contratto di affitto / atto di proprietà) che ti distingue dal precedente intestatario moroso". La questione non è parentale, è contrattuale.

### Azioni correttive secondarie (medi aggiuntivi, 3-7)

6. [Medio — Coerenza C-3] Allineare logos fornitori H2 #5 con nomi citati in H2 (Enel/Eni/Iren/A2A/EON) — attualmente incoerenti.
7. [Medio — Ortografia O-2] Minuscolare i giorni della settimana nel callout ("lunedì", "venerdì", "sabato").
8. [Medio — Sintassi S-2] Riformulare "Un processo paperless, sicuro e incredibilmente più veloce" rimuovendo intensificatore vago.
9. [Medio — Linking #5 e #8] Migliorare anchor text di 2 link weak/mismatch.
10. [Medio — CTA C-7] Aggiungere mention recesso 14 giorni vicino ai callout attivazione.
11. [Medio — Linking U-6] Aggiungere link a pagina indennizzo automatico ritardo (opportunità di copertura tema mancante).

### Bassi (cosmetici)

Spazi €, "italiani" → "Italiani", Title Case H2 #6, sinonimi cycling fornitore/operatore, "un bel vantaggio" colloquiale, punto esclamativo H2 #2, aggiungere data "dal 1 gennaio 2024" contesto azzeramento oneri.

---

*Report generato con page-checker v2.0 — 2026-04-24. 5 pilastri + pass 2 documentati. Link pool 2026-04-17 (7gg, OK).*
