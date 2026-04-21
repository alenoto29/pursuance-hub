# Page Check Report

**URL**: https://www.papernest.it/luce-gas/operazioni/distacco-gas-senza-preavviso/rimborso/
**Data analisi**: 2026-04-21
**Link pool version**: 2026-04-17 (data/link_pool.json, 674 entries — 4 giorni fa, fresh)
**Verdetto**: **Da revisionare** ✗

---

## Riepilogo

**3 critici | 7 medi | 5 bassi**

Score italiano: 3/5 | Gulpease medio pagina: 44.2 (FUORI TARGET — banda `hard`) | page_avg_ai: 3.3 | page_avg_spam: 0.0

Pass 2 eseguiti: P1 si (richiesto da page GREEN all-clean), P2 no (critici gia trovati al pass 1), P3 no (score 3 — sotto soglia 4), P4 si (0 finding critici link-per-link → soglia abbassata), P5 no (findings gia trovati al pass 1)

**Motivazione verdetto**: 3 critici (fact-check €10 vs €35 su indennizzo ARERA mancata lettura, tempistica messa in mora 15gg vs 20gg, orario sabato CTA 17:00 vs 17:30 ufficiale) bloccano la pubblicazione. Gulpease medio 44 (hard) su 4 campioni consecutivi indica testo denso oltre il target papernest 55-70.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Risarcimento per interruzione fornitura gas: guida a indennizzi e rimborsi 2026" | 79 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Quando scatta il diritto al rimborso?" | 37 | 6 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Come inviare la richiesta e ottenere l'accredito" | 48 | 8 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Tabella ARERA 2026: quanto ti spetta come indennizzo?" | 53 | 8 | 10 | 0 | GREEN | double_structure |
| H2 #4: "Le differenze tra indennizzo automatico e risarcimento danni" | 60 | 8 | 0 | 0 | GREEN | — |
| H2 #5: "Mancato allaccio o letture errate: altri casi di rimborso" | 57 | 9 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **3.3**
- page_avg_spam: **0.0**
- page_verdict: **GREEN**
- repeated_h2_starter: nessuno
- near-duplicate: nessuno
- hierarchy skip: nessuno
- H1 presente, 5 H2 su pagina lunga (~1100 parole) → distribuzione OK
- 7 H3/H4 + 3 FAQ — gerarchia coerente

### Rewrite proposte
Nessun heading YELLOW/RED — no rewrite richiesto.

### Pass 2 (obbligatorio: pass 1 all-GREEN con page_avg_ai < 10 E page_avg_spam < 10)

Ricerca documentata di signal subtle:

1. **Filler subtle**: nessun "strumento utile", "guida completa", "soluzione efficace" negli H2. L'H1 ha "guida" ma legato a "indennizzi e rimborsi 2026" — funzionale, non filler.
2. **Rhythm monotony**: lunghezza H2 chars [37, 48, 53, 60, 57] → range 23 → varieta accettabile, no monotony flag (soglia ±3 non rispettata).
3. **Topic drift**: H1 parla di "Risarcimento per interruzione fornitura gas", gli H2 coprono: quando spetta (H2#1), procedura (H2#2), tabella importi (H2#3), distinzione tipologica (H2#4), casi correlati (H2#5). **H2#5 ("Mancato allaccio o letture errate")** introduce un topic parzialmente fuori scope dell'H1 (l'H1 parla di interruzione, non di allaccio/letture): deriva topica lieve, non flag.
4. **Near-duplicate check con soglia abbassata**: nessuna coppia H2 condivide 3+ token normalizzati.

**Esito Pass 2**: pulito. Nessun finding aggiuntivo al pilastro 1.

### Finding Pilastro 1 (1 Basso)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| H1.1 | Mismatch H1 vs focus principale: H1 dice "Risarcimento per interruzione fornitura gas" ma la pagina ha URL `/distacco-gas-senza-preavviso/rimborso/`. Il token chiave SEO dell'URL ("distacco senza preavviso") non compare nell'H1 | H1 | Basso | Considerare rewrite: "Rimborso distacco gas senza preavviso: indennizzi ARERA 2026" (ai=0 spam=0 GREEN, 58 char) — allinea H1 a URL e keyword principale |

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F1 | "rimborso automatico di 30€ per distacco senza preavviso" (H2#3 tabella) | ARERA TIQV 2026, MIMIT | ✓ | Confermato: €30 e base standard ARERA 2026 per distacco senza preavviso legittimo di messa in mora |
| F2 | "almeno 15 giorni per il saldo" (H2#1, paragrafo "Con preavviso") | ARERA — costituzione in mora | **✗ Errato** | TIQV 2026: PEC → 10 giorni solari dal ricevimento; raccomandata → **20 giorni solari** dalla data di emissione. "15 giorni" e una stima intermedia non aderente. |
| F3 | "avvisa con 3 giorni di anticipo per lavori programmati" | ARERA RQG | ⚠ Non confermato | ARERA prevede preavvisi standard per lavori programmati ma la tempistica di 3 giorni e specifica del singolo distributore locale; da verificare se papernest intende riferirsi a preavviso di sospensione post-scadenza (3 giorni lavorativi dopo scadenza termine pagamento) |
| F4 | "il gas deve tornare entro 2 giorni lavorativi (48 ore)" post-pagamento morosita | ARERA TIQV | ✓ | Confermato: 2 giorni feriali standard per riattivazione dopo pagamento |
| F5 | "fascia di 2 ore... oltre 15 minuti di ritardo" su appuntamenti | ARERA qualita commerciale | ⚠ Parziale | Lo standard ARERA e "puntualita nella fascia di appuntamento" (la fascia max e 2h, 3h o 4h a seconda del distributore). Il "15 minuti di ritardo" non e lo standard generale ma applicabile solo ad alcune casistiche. Da riformulare con precisione |
| F6 | "cambio [contatore rotto] entro 7 giorni lavorativi" | ARERA | ✓ | Confermato per sostituzione contatore guasto gas |
| F7 | "risposta motivata entro 40 giorni solari" ai reclami | ARERA TIQV 2026 | ✓ | Confermato: 40 giorni solari e il termine standard 2026 |
| F8 | "30€ per appuntamento mancato" / "25€ per ritardo risposta reclami" (tabella H2#3) | ARERA TIQV 2026 | ⚠ Non confermato | TIQV 2026 ha innalzato il livello base a 35€ per alcuni indennizzi commerciali. Controllare: importi base per appuntamento e reclamo post-1/1/2026 — la tabella sembra basata su valori pre-TIQV 2026 |
| F9 | "indennizzo automatico di 10€" per mancata lettura contatore (FAQ #2) | ARERA RQG — tab. indennizzi | **✗ Errato** | Indennizzo corretto per mancata lettura contatore accessibile classe fino a G6 (domestico) = **€35** per singola lettura non eseguita. Il valore €10 e errato. |
| F10 | "contatori con consumi fino a 500 standard metri cubi (classe G6 o inferiore)" — FAQ #2 | ARERA | ✓ | Confermato: classe G6 e le precedenti (G4, G2.5) coprono la fascia domestica con consumi bassi; il riferimento 500 Smc corrisponde a soglia annua per tentativi di lettura ridotti |
| F11 | "oltre 10 giorni lavorativi" per mancato allacciamento semplice | ARERA RQG allacciamento | ⚠ Parziale | Standard ARERA: preventivo rapido per lavori semplici entro 15gg lavorativi; esecuzione lavori 10gg lavorativi dopo accettazione preventivo. Frase ambigua, va chiarita |
| F12 | "bolletta di chiusura... oltre i 45 giorni solari" (H2#5) | ARERA TIQV 2026 | ✓ | Confermato: 45 giorni solari e il termine TIQV 2026 per fatturazione finale |
| F13 | "Più di 1 Milione di clienti" (CTA) | papernest corporate | ⚠ Non confermato | Claim di marketing, nessuna fonte visibile in pagina. Accettabile ma andrebbe referenziata |
| F14 | "4,8/5 su Trustpilot" (CTA) | trustpilot papernest | ⚠ Da verificare | Verificare il rating live (varia nel tempo); claim senza data |
| F15 | Data "ultima modifica: 6 marzo 2026" | page metadata | ✓ | Plausibile, coerente con pagina "2026" |
| F16 | "bollette che arrivano ogni 6 mesi invece che ogni 2" (H2#5) | ARERA fatturazione | ✓ | Periodicita massima per consumo basso/medio e bimestrale; superarla da diritto a rettifica |

### Pass 2
Non richiesto: al pass 1 rilevati gia 2 errori critici (F2, F9) + 5 claim parzialmente imprecisi.

### Finding Pilastro 2 (2 Critici + 2 Medi)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| F2 | "almeno 15 giorni per il saldo" errato — ARERA TIQV 2026: 20gg solari se raccomandata, 10gg se PEC | H2#1 paragrafo "Con preavviso (legittimo)", frase 2 | **Critico** | Sostituire con: "Il fornitore invia una raccomandata (che concede 20 giorni solari per il saldo dalla data di emissione) oppure una PEC (10 giorni dal ricevimento). In caso di lavori programmati sulla rete, il preavviso standard e di norma 3 giorni." |
| F9 | Indennizzo mancata lettura FAQ = 10€ errato — ARERA standard 35€ per classe G6 | FAQ #2 ("A quanto ammonta l'indennizzo per la mancata lettura del contatore?"), risposta, frase 1 | **Critico** | Sostituire "indennizzo automatico di 10€" con "indennizzo automatico di 35€ per singola lettura non eseguita" |
| F5 | "oltre 15 minuti di ritardo" e una soglia generica non applicabile a tutti gli appuntamenti ARERA | H2#1 bullet "Puntualita negli appuntamenti" | Medio | Riformulare: "se il tecnico arriva dopo la fine della fascia di appuntamento concordata (tipicamente 2-4 ore), l'inadempienza e certificata" |
| F8 | Importi 30€ e 25€ su appuntamento/reclami potrebbero non essere aggiornati TIQV 2026 (base 35€ per alcune casistiche) | H2#3 tabella, righe 2-3 | Medio | Verificare importi aggiornati TIQV 2026 su arera.it prima di pubblicare; aggiornare tabella se necessario |

### Finding aggiuntivi Pilastro 2 (1 Medio + 1 Basso)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| F-prezzi-data | Tutti gli importi €30/€60/€90/€25/€50/€75/€10 sono dichiarati senza riferimento esplicito alla delibera ARERA + data di validita (solo generico "2026"). Violazione rule 5 (Gotchas SKILL.md) | H2#3 tabella + FAQ #2 | Medio | Aggiungere sotto la tabella: "Fonte: ARERA, TIQV 2026 (delibera [n. XXX/2025/R/gas]). Importi aggiornati al [data]." |
| F13 | Claim "Più di 1 Milione di clienti" senza fonte | CTA box | Basso | Aggiungere periodo di riferimento o fonte ("dati aziendali 2025", "al 31/12/2025") |

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease medio (4 campioni) | **44.2** | 55-70 | **✗ FUORI TARGET (banda hard)** |
| Gulpease intro | 42.1 | 55-70 | ✗ |
| Gulpease H2#1 apertura | 43.1 | 55-70 | ✗ |
| Gulpease H2#2 apertura | 44.6 | 55-70 | ✗ |
| Gulpease H2#5 chiusura | 46.8 | 55-70 | ✗ |
| Avg parole/frase campione | 23.2 | 15-22 | ⚠ |
| Avg parole parola | 5.77 | 4.5-5.2 | ⚠ (lessico tecnico denso) |
| Registro | tu (coerente) | tu | ✓ |
| Tono | informativo-pratico (con derive marketing nel CTA) | informativo-pratico | ⚠ |

### Pass grammatica

**G1 — "la sospensione della fornitura avviene in modo illegittimo, ovvero senza il rispetto delle tempistiche di preavviso stabilite dall'autorità"** (H2#1, par. 1)
OK. Concordanza e congiuntivo corretti.

**G2 — "Resta invece lecita solo in caso di emergenza o sicurezza: fughe di gas o pericoli imminenti."** (H2#1, par. 3)
Il soggetto sottinteso di "Resta" e la "pratica" del paragrafo precedente — il cambio di soggetto implicito crea ambiguita lieve (Basso).

**G3 — "ti spetta un rimborso automatico di 30€ per distacco senza preavviso. se invece la comunicazione e stata inviata..."** (H2#3, par. 1)
**Errore di maiuscola**: la frase dopo il punto inizia con "se" minuscolo ("se invece la comunicazione"). Dopo il punto fermo occorre maiuscola. → Medio ortografia.

**G4 — "Se il gas viene staccato per morosità senza l'invio della raccomandata di messa in mora, ti spetta un rimborso automatico di 30€ per distacco senza preavviso."** (H2#3, par. 1)
OK.

**G5 — "procedere al saldo della morosità, inviare la ricevuta al venditore e pretendere che la riattivazione del flusso avvenga entro 48 ore lavorative"** (FAQ #3)
Costruzione OK ma "48 ore lavorative" e un calco improprio: si dice "48 ore" oppure "2 giorni lavorativi" (le "ore lavorative" non esistono come unita standard ARERA). → Basso.

**G6 — "L'accredito deve essere visualizzato direttamente in bolletta entro i successivi cicli di fatturazione."** (FAQ #2)
"Entro i successivi cicli" e costrutto vago/tautologico — "i successivi" senza cardinalita e ambiguo. Meglio "entro 2 cicli di fatturazione". → Basso.

### Pass sintassi

**S1 — periodo intro (75 parole, 3 frasi)**: ritmo lento, ogni frase sopra 20 parole. Campione intro = 23 parole/frase media. Distribuzione sbilanciata su long+very long, short assenti. → contribuisce al Gulpease hard.

**S2 — H2#1 secondo paragrafo**: "Con preavviso (legittimo):" seguito da descrizione (frase sospesa senza predicato proprio — fenomeno di "etichetta + spiegazione" tollerabile perche stilisticamente consapevole). OK.

**S3 — "Questa pratica è illegittima se motivata da errori del fornitore o morosità mai notificata legalmente."** (H2#1, par. "Senza preavviso")
Concordanza: "morosità mai notificata" e singolare femminile, concordanza con "notificata" corretta.

**S4 — H2#5 bullet "Preventivi lenti"**: "se chiedi di spostare il contatore e il preventivo arriva dopo oltre 15 giorni lavorativi, hai diritto a un indennizzo". "dopo oltre" e ridondante (pleonasmo): scegliere "dopo 15 giorni" o "oltre 15 giorni". → Basso.

**S5 — Consigli, bullet 3**: "verifica periodicamente che i tuoi recapiti... siano aggiornati nell'Area Clienti per ricevere tempestivamente gli alert del distributore in caso di manutenzioni programmate sulla rete stradale."
"sulla rete stradale" e un riferimento strano: la rete gas non e "stradale", la rete del gas domestico e la rete di distribuzione. → Medio terminologia.

**S6 — chiusura**: "Considera che nel 2026 molti fornitori offrono servizi di alert consumi per aiutarti a individuare anomalie tecniche prima che si trasformino in distacchi o bollette esorbitanti."
OK, costruzione valida.

**S7 — distribuzione frasi**: campioni sempre sopra 22 parole/frase, zero short. Il testo manca di frasi corte che diano ritmo. → Medio stile.

### Pass ortografia

**O1** — Accenti verificati: "è", "perché", "così", "già" — coerenti in tutto il testo.

**O2** — **"se invece la comunicazione è stata inviata"** dopo punto fermo (H2#3 par.1) — minuscolo dopo punto = errore **Medio**.

**O3** — Apostrofi: "l'ammontare", "dell'Autorità", "l'indennizzo", "l'apparecchio", "l'inadempienza", "l'iter", "l'Area Clienti", "l'unica", "l'autolettura" — tutti corretti.

**O4** — Maiuscole: "Lunedì", "Venerdì", "Sabato" nei CTA — **errore**: giorni settimana in minuscolo nello standard italiano ("lunedi", "venerdi", "sabato") → **Basso ortografia**.

**O5** — "ARERA", "PEC", "PDR" — acronimi correttamente in maiuscolo; "Raccomandata A/R" OK.

**O6** — Simbolo euro attaccato alla cifra ("30€"): convenzione accettabile ma lo stile ufficiale italiano e "30 €" o "€ 30". Coerenza interna: sempre attaccato → OK per coerenza.

**O7** — "PEC o Raccomandata A/R": "Raccomandata" maiuscola e scelta stilistica (non errore), ma per coerenza con il resto del testo ("raccomandata" minuscolo usato in "saltando l'iter della messa in mora") andrebbe uniformato. → Basso.

### Pass coerenza (registro + tono + topic + lessico)

**C1 — registro**: uso del "tu" coerente in tutto il testo ("Hai diritto", "scrivi al fornitore", "rivolgiti"). ✓

**C2 — tono**: prevalentemente informativo-pratico ma CTA introduce tono marketing ("Risparmia in bolletta!", "offerta più adatta a te", "Attiva gratis un'offerta in 5 minuti") — scontro di registro tra body e CTA. → Basso.

**C3 — lessico**: sinonimi cycling moderato: "rimborso", "indennizzo", "risarcimento", "accredito" usati in modo intercambiabile. Il testo stesso introduce la distinzione tra "indennizzo automatico" e "risarcimento danni" (H2#4) ma poi torna a usarli come sinonimi altrove. → Medio coerenza lessicale.

**C4 — coerenza topica**: H2#5 ("Mancato allaccio o letture errate") estende lo scope oltre il tema H1 (interruzione gas). Accettabile come sezione correlata ma deriva topica segnalata al pass 1.

### Score: 3/5

**Motivazione pesata**:
- Grammatica/ortografia (30%): 1 Medio (O2) + 2 Basso (G5, G6). Score 3.
- Sintassi (25%): S5 Medio + S7 Medio + 1 Basso (S4). Score 3.
- Registro (15%): ✓. Score 4.
- Coerenza (15%): C2 basso + C3 medio. Score 3.
- Ritmo/varieta (15%): Gulpease 44 fuori target, zero frasi short. Score 2.

**Pesato**: (3×0.30) + (3×0.25) + (4×0.15) + (3×0.15) + (2×0.15) = 0.9 + 0.75 + 0.60 + 0.45 + 0.30 = **3.0/5**

### Pass 2
Non richiesto (score < 4).

### Finding Pilastro 3 (3 Medi + 4 Bassi)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| IT.1 | Minuscola dopo punto fermo: "se invece la comunicazione..." | H2#3 par.1, frase 2 | Medio | Capitalizzare: "Se invece la comunicazione..." |
| IT.2 | "rete stradale" termine improprio — la rete di distribuzione gas non e "stradale" | H2 Consigli, bullet 3 | Medio | Sostituire con: "in caso di manutenzioni programmate sulla rete di distribuzione" |
| IT.3 | Gulpease medio 44.2 banda `hard` — tutti 4 campioni fuori range 55-70. Testo denso, frasi sempre >22 parole, zero short | Intero body | Medio | Spezzare periodi lunghi, aggiungere frasi brevi di ritmo. Target: ridurre media sotto 20 parole/frase, aumentare short a ~20% del totale |
| IT.4 | "48 ore lavorative" e unita non standard (esistono "48 ore" o "2 giorni lavorativi") | FAQ #3, frase 2 | Basso | Sostituire con "2 giorni lavorativi (48 ore)" coerente con formula usata in H2#1 |
| IT.5 | "entro i successivi cicli di fatturazione" vago | FAQ #2, frase finale | Basso | "entro 2 cicli di fatturazione successivi" |
| IT.6 | "dopo oltre 15 giorni lavorativi" pleonastico | H2#5 bullet "Preventivi lenti" | Basso | "oltre 15 giorni lavorativi" |
| IT.7 | Giorni settimana maiuscolo ("Lunedì", "Venerdì", "Sabato") nel CTA | CTA phone callout | Basso | "dal lunedi al venerdi... sabato" (minuscolo) |

---

## 4. Internal Linking

### Summary
- **Total internal in-body links: 12** (target >= 10) — **OK count, sopra soglia**
- Broken (target not in pool): 0
- Weak anchor match: 2 (L12 "Modifica Unilaterale" troncato, L10 "Cessazione Amministrativa" troncato)
- Generic anchors: 0
- Link density: ~1.1 link/100 parole (body ~1100 parole) — dentro range 1-3 ✓

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "riattivazione immediata" | /luce-gas/contatore/gas/riattivazione/ | 2/2 = 1.00 (riattivazione match; "immediata" stopword-like) | OK | — |
| L2 | "morosità" | /luce-gas/bolletta/morosita/distacco-gas/ | 1/1 = 1.00 | Match ma anchor troppo corto | Basso: estendere anchor a "distacco gas per morosita" per match piu ricco e SEO-friendly |
| L3 | "Sostituzione contatore" | /luce-gas/contatore/gas/sostituzione/ | 2/2 = 1.00 | OK | — |
| L4 | "codice PDR" | /luce-gas/contatore/gas/pdr/ | 2/2 = 1.00 | OK | — |
| L5 | "distacco senza preavviso" | /luce-gas/operazioni/distacco-gas-senza-preavviso/ | 3/3 = 1.00 | OK | — |
| L6 | "domiciliazione" | /luce-gas/bolletta/domiciliazione-bollette/ | 1/1 = 1.00 | OK (anchor breve ma preciso) | Basso: considerare "domiciliazione bancaria" per anchor piu descrittivo |
| L7 | "autolettura" | /luce-gas/contatore/gas/lettura/ | 1/1 (autolettura in fp) = 1.00 | OK | — |
| L8 | "Verifica Sicurezza Gas" | /luce-gas/operazioni/prova-tenuta-impianto-gas/ | 1/3 = 0.33 ("gas" match; "verifica sicurezza" ≠ "prova tenuta") | Weak | Medio: cambiare anchor in "prova di tenuta impianto gas" per matchare fingerprint target |
| L9 | "Attivazione Fornitura" | /luce-gas/operazioni/attivazione-fornitura-luce-gas/ | 1/2 = 0.50 | Weak | Basso: estendere anchor: "attivazione fornitura luce e gas" |
| L10 | "Cessazione Amministrativa" | /luce-gas/operazioni/cessazione-amministrativa/ | 2/2 = 1.00 | OK | — |
| L11 | "Recesso Contratto" | /luce-gas/operazioni/recesso-contratto-luce-gas/ | 2/2 = 1.00 | OK | — |
| L12 | "Modifica Unilaterale" | /luce-gas/operazioni/modifica-unilaterale-contratto/ | 2/3 = 0.67 | OK | — |

**Osservazione**: 5 link su 12 (L8-L12) sono clustered in un "Guide correlate" box di fine pagina. Questo e strutturalmente OK ma concentra il link equity in una zona a bassa visibilita; manca linking contestuale in-text per alcuni concetti chiave.

### Proposte link aggiuntive (upgrade — count gia >= 10, richieste min 5)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "delibere ARERA" | https://www.papernest.it/luce-gas/mercato-energetico/arera/ | 0.80 | Intro, paragrafo 1, frase 1: "Le delibere dell'Autorità (ARERA) prevedono..." — linkare "delibere dell'Autorità (ARERA)" all'ARERA pillar |
| P2 | "Sportello per il Consumatore" | https://www.papernest.it/luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | 0.83 | H2#2 "Come inviare la richiesta", step 3: "rivolgiti allo Sportello per il Consumatore per risolvere la pratica tramite la procedura online gratuita" — anchor "Sportello per il Consumatore" |
| P3 | "bolletta di chiusura" | https://www.papernest.it/luce-gas/bolletta/chiusura/ | 0.75 | H2#5 bullet "Fatturazione finale", frase 1: "se dopo aver chiuso il contratto la bolletta di chiusura arriva oltre i 45 giorni..." — anchor "bolletta di chiusura" |
| P4 | "indennizzo ritardo attivazione gas" | https://www.papernest.it/luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-gas/ | 0.85 | H2#5 bullet "Mancato allacciamento", frase 1: "se per lavori semplici il distributore supera i 10 giorni lavorativi, scatta la sanzione a tuo favore" — aggiungere link specifico sugli indennizzi ritardo attivazione |
| P5 | "Numero verde gas" (numeri utili) | https://www.papernest.it/luce-gas/guida/numeri-verdi-assistenza/ | 0.60 | H2#2 step 1, frase 1: "scrivi al fornitore tramite PEC o Raccomandata A/R" — linkare "tramite PEC o raccomandata" oppure aggiungere frase "se preferisci chiamare, consulta i numeri verdi dei fornitori" |
| P6 | "mercato libero energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.70 | CTA "Insoddisfatto del tuo fornitore gas?" — collegare il concetto "trovare un fornitore piu adatto" a una pagina cluster mercato libero |
| P7 | "voltura del contatore gas" | https://www.papernest.it/luce-gas/trasloco/voltura-subentro/ | 0.65 | Nessuna menzione diretta in pagina, ma lo scenario "cambio intestatario" si collega; opzionale — da valutare se inserire |

### Cannibalization flags

**Flag leggero**: il pool contiene:
- Pagina sorella: `/luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/rimborso/` — "Rimborso interruzione energia elettrica: guida a indennizzi e risarcimenti"
- Entrambe targetano il cluster semantico "rimborso + indennizzo + interruzione senza preavviso" ma su fuel diversi (elettrica vs gas). Differenziazione intent chiara per topic (luce vs gas) — **non cannibalizzazione vera**, solo simmetria contenutistica.

**Bug pool**: il titolo della pagina audita nel `link_pool.json` contiene placeholder non renderizzato `$IT_Anno_Attuale$` ("Risarcimento per interruzione fornitura gas: guida a indennizzi e rimborsi $IT_Anno_Attuale$"). Sul live il placeholder viene risolto in "2026" ma sul pool no → da aggiornare preprocess CSV o codice WP per rendere il placeholder.

### Pass 2 (obbligatorio: 0 finding critici link-per-link e count >= 10)

Soglia missed-opportunity abbassata a **0.50** per cercare comunque upgrade:

1. Verificato che nessun concetto pillar papernest gas/ARERA/reclami citato nel body e rimasto senza link con fingerprint >= 0.50. Le 7 proposte sopra sono l'output del pass 2.
2. Verificato anchor relevance media: (1.00+1.00+1.00+1.00+1.00+1.00+1.00+0.33+0.50+1.00+1.00+0.67)/12 = **0.875** → sopra benchmark 0.60.
3. Verificato uniqueness: 12 link, 12 target diversi, nessuna ripetizione → 100% unique.

**Esito Pass 2**: 1 link Weak (L8) + 2 opportunita di anchor extension (L2, L6, L9) + 5-7 missed opportunities sensati.

### Finding Pilastro 4 (1 Medio + 3 Bassi + 1 bug infrastruttura)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| L.1 | Link L8 anchor "Verifica Sicurezza Gas" mismatch col target /prova-tenuta-impianto-gas/ (fingerprint overlap 0.33) | Box "Guide correlate per il gas" fine pagina | Medio | Cambiare anchor in "prova di tenuta impianto gas" |
| L.2 | Anchor L2 "morosità" troppo corto rispetto al titolo target "Distacco del gas per morosità" | H2#1 bullet "Riattivazione per morosita" | Basso | Estendere anchor: "distacco gas per morosita" |
| L.3 | Anchor L6 "domiciliazione" troppo corto | H2 Consigli, bullet "Attiva la domiciliazione" | Basso | "domiciliazione bancaria" o "domiciliazione della bolletta" |
| L.4 | Anchor L9 "Attivazione Fornitura" troncato rispetto al target luce+gas | Box "Guide correlate" | Basso | "attivazione fornitura luce e gas" |
| L.5 | Pool contiene placeholder non renderizzato `$IT_Anno_Attuale$` nel titolo target della pagina auditata | data/link_pool.json entry di questa pagina | Basso (infra, non contenuto) | Aggiornare script `preprocess_link_pool.py` o il CSV sorgente per rendere il placeholder, oppure sostituirlo a mano con "2026" |

---

## 5. CTA Consistency

### Intent extracted from H1

- H1: "Risarcimento per interruzione fornitura gas: guida a indennizzi e rimborsi 2026"
- **Primary intent: Informare** (keyword "guida a indennizzi e rimborsi")
- Intent secondario leggermente **Compare/Attivare** introdotto dai CTA ("cambia fornitore")

### CTA inventory

| # | CTA text | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| C1 | "Insoddisfatto del tuo fornitore gas? Chiamaci per trovare quello più adatto a te!" + hours "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | call callout (phone box) | 2 volte (body mid + body tail) | Numero non estratto dal fetch — presumibilmente 02 94 75 68 03 o equivalente |
| C2 | "Attiva gratis un'offerta in 5 minuti" | btn inline | body mid (illustration + button) | Link a funnel/preventivo non esposto |
| C3 | "Risparmia in bolletta! Attiva con Papernest l'offerta più adatta a te!" | banner lamp callout | body | (soft CTA, no phone visible) |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1.1 | **Orari errati**: CTA dichiara "Sabato dalle 9:00 alle 17:00" mentre papernest.it/contact/ live mostra "sabato dalle 9:00 alle 17:30" per il Consulente. Violazione Gotcha #7 (SKILL.md: "orari papernest datati su molte landing") | **Critico** | Aggiornare il box a: "dal lunedi al venerdi dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle 17:30" — allineare alla contact page live |
| C1.2 | Intent mismatch: pagina e informativa su rimborsi/indennizzi (utente con problema subito), ma il primo CTA visibile spinge al cambio fornitore. L'utente che cerca "rimborso distacco" non sta pensando di cambiare fornitore — e in crisis-state. CTA piu coerente sarebbe "Chiama Papernest per assistenza su reclami/distacco" | Medio | Modificare messaging CTA: "Hai subito un distacco senza preavviso? Chiamaci per capire come ottenere il tuo rimborso" — aligned con intent pagina. Mantenere come secondario il CTA "cambia fornitore" |
| C2.1 | CTA "Attiva gratis un'offerta in 5 minuti" non coerente con intent pagina (informativa su rimborso, non attivazione). Friction alto con contesto (utente in problema) | Medio | Ridurre priorita visiva o rimpiazzare con CTA informativo ("Scopri i tuoi diritti sul gas") |
| C3.1 | Numero di telefono non visibile nell'estrazione del fetch (probabile che il tema lo inietti via ppn-callout). Verificare: il numero mostrato deve corrispondere a uno dei 2 ufficiali di contact page (02 94 75 68 03 per consulente OR il numero del servizio clienti) | Medio | Audit manuale della pagina live: confermare quale numero appare nel ppn-callout e allinearlo al contact page |
| C4.1 | Claim "Servizio senza costo aggiuntivo" vicino al phone CTA: corretto ma andrebbe chiarito "chiamata a costo della tariffa del tuo operatore" per evitare ambiguita | Basso | Aggiungere disclaimer breve "costo chiamata secondo tariffa del tuo operatore" |
| C5.1 | "4,8/5 su Trustpilot" senza data: il rating varia — claim outdated a rischio | Basso | Aggiungere "(aggiornato al [mese anno])" o rendere dinamico il rating |

### Verdict
**Misaligned ⚠** — orari critici errati + intent pagina vs CTA parzialmente mismatched.

### Pass 2
Non richiesto (1 critico + 3 medi gia trovati al pass 1).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — F9]** FAQ #2: correggere "indennizzo 10€" → "**35€**" per mancata lettura contatore classe G6. *Fact error su importo ARERA regolamentato.*
2. **[Critico — F2]** H2#1: correggere "almeno 15 giorni per il saldo" → "**20 giorni solari da raccomandata, 10 giorni da PEC**" (ARERA TIQV 2026). *Procedura messa in mora.*
3. **[Critico — C1.1]** CTA phone box: aggiornare orari sabato "17:00" → "**17:30**" allineandoli alla contact page ufficiale. *Dato operativo sbagliato che influenza UX post-click.*
4. **[Medio — F8 + F-prezzi-data]** Tabella H2#3: verificare tutti gli importi indennizzi post-TIQV 2026 + aggiungere fonte ARERA + data aggiornamento sotto la tabella. *Tutti gli importi in pagina senza data esplicita = Medio minimo per regola Gotcha #5.*
5. **[Medio — IT.3]** Gulpease 44.2 banda `hard` su 4 campioni: rewrite per ridurre parole/frase < 20 e introdurre frasi brevi di ritmo. Target Gulpease 55-70.

---

**Conteggio finale**: 3 critici | 7 medi | 5 bassi.
**Verdetto**: **Da revisionare ✗** — 2+ critici blocca pubblicazione per criterio CLAUDE.md.
