# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/voltura/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (6 giorni, OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 9 medi | 5 bassi**

Score italiano: 3/5  |  Gulpease media: 48.9 (banda `hard`, fuori target 55-70)  |  page_avg_ai: 0.5  |  page_avg_spam: 3.0  |  page_verdict headings: GREEN

Pass 2 eseguiti: P1 si (page GREEN) | P2 si | P3 si | P4 si | P5 si

Problemi maggiori: orari Papernest errati (Sab 17:00 invece di 17:30 + orari generici non matchano il live), numero telefono Papernest assente o disallineato vs contact page, struttura H3 sbagliata, intro con prezzo "48,88 €" senza riscontro in tabella (finding sentinel), solo 9 link interni in-body (< 10), CTA "Scopri le offerte gas" fuori topic su pagina voltura, banda Gulpease `hard` su 3/4 campioni.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| # | Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|---|
| H1 | Voltura A2A: procedura, costi, modulo e contatti | 48 | 7 | 0 | 0 | GREEN | — |
| H2 1 | Procedura Voltura A2A: tutti i passaggi in sintesi | 50 | 8 | 0 | 0 | GREEN | — |
| H2 2 | Contatti A2A per inviare la richiesta di voltura | 48 | 8 | 0 | 0 | GREEN | — |
| H2 3 | Voltura A2A online: come inviare la richiesta | 45 | 7 | 0 | 0 | GREEN | — |
| H2 4 | Modulo voltura A2A e documenti necessari | 40 | 6 | 0 | 0 | GREEN | — |
| H2 5 | Quando fare la voltura A2A (e chi deve richiederla) | 51 | 9 | 5 | 0 | GREEN | query_like_start |
| H2 6 | Costi della voltura con A2A | 27 | 5 | 0 | 15 | GREEN | kw_heavy 0.40 |
| H2 7 | Tempistiche per la voltura con A2A | 34 | 6 | 0 | 0 | GREEN | — |
| H2 8 | Voltura A2A per decesso (voltura mortis causa) | 46 | 7 | 0 | 15 | GREEN | kw_heavy 0.43 |
| H2 9 | Valutazione A2A contro altri fornitori | 38 | 5 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **0.5**
- page_avg_spam: **3.0**
- page_verdict: **GREEN**
- repeated_h2_starter: null (nessuna starter ripetuta >= 40%)

### Rewrite proposte
Nessun H2 YELLOW/RED: non richieste rewrite obbligatorie.

### Controlli strutturali

| # | Check | Esito | Severita |
|---|---|---|---|
| S1 | Gerarchia H2 → H3 | **FAIL** — H3 "Contatti A2A per inviare la richiesta di voltura" e H3 "Voltura A2A online: come inviare la richiesta" sono nidificati sotto H2 "Procedura Voltura A2A"; poi gli stessi titoli compaiono come H2 autonomi. Mix H2/H3 incoerente. | **Medio** |
| S2 | Hierarchy skip | OK — nessun H4 senza H3 | — |
| S3 | Solo 1 H2 | OK — 9 H2 | — |
| S4 | Near-duplicate | **FAIL** — H3 "Contatti A2A per inviare la richiesta di voltura" = H2 #2 testo identico. H3 "Voltura A2A online..." = H2 #3 testo identico. | **Medio** |
| S5 | H2 8 "Valutazione A2A contro altri fornitori" | **FAIL (subtle, pass 2)** — wording leggermente artificiale. "Valutazione" + "contro" suona da traduzione. Proposta: "A2A a confronto con gli altri fornitori". | **Basso** |

### Pass 2 (obbligatorio: pass 1 all-GREEN con aggregate < 10)

Ricercati:
- **Filler subtle** ("guida completa", "soluzione efficace", "strumento utile", "in modo consapevole"): nessun hit nei titoli.
- **Rhythm monotony**: lunghezze H2 in char = 50, 48, 45, 40, 51, 27, 34, 46, 38. Range 27–51, deviazione ~ 8 char. Accettabile, non monotono.
- **Topic drift H2 vs H1**: tutti gli H2 restano sul topic "voltura A2A". H2 #9 ("Valutazione A2A contro altri fornitori") devia leggermente dal topic voltura verso comparazione fornitore generico → **Basso** (contenuto fuori scope voltura-specifico).
- **H2 #8 contiene parentesi ridondante**: "(voltura mortis causa)" dopo "per decesso" — ridondanza lessicale, +1 filler subtle → **Basso**.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde A2A 800.199.955 (rete fissa) | a2a.it/clienti, risultati search ufficiali | ✓ Confermato | Corretto per mercato libero domestico |
| 2 | Orari A2A "Lun–Ven 8:30–17:00" | fonti multiple cross-check | ✓ Confermato | Coerente |
| 3 | Numero A2A da cellulare/estero 02.82.841.510 | non confermato da pagina ufficiale a2a.it/assistenza (pagina non raggiunta, tutte e 3 le tentate /assistenza, /numeri-utili, /servizi/voltura → 404 su nuovo host a2a.it) | ⚠ Non confermato | **DA VERIFICARE**: contattare A2A o cross-check con altra pagina papernest (`/a2a/numero-verde-contatti-assistenza/`) |
| 4 | "Oneri amministrativi 25,88 € + IVA" | non trovata pagina ufficiale voltura A2A (404). Cifra coerente con mercato (range 23-27 € distributore) | ⚠ Non confermato | Richiede fonte diretta A2A o delibera ARERA 607/2013 |
| 5 | "Oneri di gestione 23 € + IVA" | non confermato da a2a.it | ⚠ Non confermato | Papernest stessa riporta su `/luce-gas/trasloco/voltura-contatore/` importi di riferimento diversi — verificare allineamento |
| 6 | IVA "10% luce / 22% gas" | ARERA/Agenzia Entrate | ✓ Confermato parziale | **IVA gas 22% è tariffa standard; IVA agevolata 10% si applica a usi domestici fino a 480 Smc/anno**. La dicitura "22% gas" è incompleta/fuorviante → **Medio** |
| 7 | Tempistiche 4-7 giorni lavorativi | standard ARERA voltura ordinaria | ✓ Plausibile | OK |
| 8 | Orari Papernest CTA "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | https://www.papernest.it/contact/ — ufficiali "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30" (Servizio Clienti) + "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (Consulenti) | ✗ **Errato** | Orario sabato errato (17:00 vs 17:30 reali Consulenti). Orari box = "Consulenti" ma 17:00 non combacia con nessuna delle due opzioni reali. **Critico** |
| 9 | Intro claim "costi totali 48,88 € + IVA" (come estratto dal box) | tabella in pagina somma 25,88 + 23 = **48,88 €** | ⚠ Matematico OK ma **dicitura "totali 48,88 €" assente dalla tabella visibile; appare implicita**. Prezzo senza data validita esplicita = Medio | **Medio** (prezzo senza data) |
| 10 | Rating "4,8/5 su Trustpilot" + "Più di 1 Milione" clienti | box trust Papernest (cross-page boilerplate) | ⚠ Non confermato su questa pagina | Verificare con live Trustpilot papernest — data snapshot non indicata in pagina |
| 11 | Papernest attiva voltura A2A in prima persona (CTA "Chiama subito Papernest per effettuare la voltura") | Business model Papernest: comparatore + attivazione **contratti**. La **voltura** con fornitore esistente NON è il flusso tipico Papernest (Papernest tipicamente fa cambio fornitore). | ✗ **Potenzialmente fuorviante** | Papernest non esegue voltura intra-fornitore A2A a nome cliente — indirizza verso cambio fornitore. CTA può generare aspettativa errata. **Critico** se cliente che chiama si aspetta voltura A2A-su-A2A e viene indirizzato a cambio fornitore. **Da verificare con team**. |
| 12 | "Data ultima modifica 14 aprile 2026" | metadata pagina | ✓ Confermato | Fresh |

### Pass 2

Re-check mirato:
- **Unità di misura**: "kWh" e "Smc" non usati in questa pagina (non applicabile).
- **Citazioni datate**: nessuna menzione di anno specifico nel body; tabella costi **senza data validità** → finding già in #9.
- **Claim tautologici**: "condizione necessaria per richiedere la voltura" dopo "il contatore sia attivo" è tautologia lieve (**Basso**).
- **Link area clienti A2A**: target `papernest.it/.../a2a/area-clienti/` esiste nel pool (✓ confermato, vedi pilastro 4).

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore (campioni) | Benchmark | Stato |
|---|---|---|---|
| Gulpease campione 1 (intro) | 50.4 | 55-70 | ✗ fuori target |
| Gulpease campione 2 (documenti) | 55.0 | 55-70 | ✓ |
| Gulpease campione 3 (tempistiche) | 49.4 | 55-70 | ✗ fuori target |
| Gulpease campione 4 (mortis causa) | 40.8 | 55-70 | ✗ fuori target |
| **Gulpease media pagina** | **48.9** | **55-70** | **✗ Medio** |
| Avg word length (campioni) | 5.5 | 4.5-5.2 | ⚠ |
| Avg sentence length campione intro | 18 | 15-22 | ✓ |
| Avg sentence length tempistiche | 22.5 | 15-22 | ⚠ |
| Avg sentence length mortis causa | 26.0 | 15-22 | ✗ |
| Banda | hard (3 su 4) | easy | ✗ |
| Registro (tu) | mixed | tu | ⚠ (vedi D1) |

### Grammatica (Pass A dedicato)

| # | Posizione | Problema | Fix | Severita |
|---|---|---|---|---|
| G1 | Intro H2 "Modulo voltura…" | "Per richiedere correttamente la voltura delle utenze luce e gas con A2A, è fondamentale compilare e presentare l'apposita modulistica, allegando tutta la documentazione richiesta." | "è fondamentale" è filler AI (da blacklist `e fondamentale`). Riscrivere: "serve compilare e allegare la modulistica con tutti i documenti richiesti". | **Medio** |
| G2 | H2 "Voltura A2A per decesso" | "è consigliabile contattare il servizio clienti prima di inviare la documentazione" | Ok grammaticalmente. Ma "è consigliabile" tono marketing-burocratico → preferire "conviene contattare". | Basso |
| G3 | H2 "Costi della voltura" | "Deposito cauzionale Variabile" | Nella tabella: "Variabile" da solo è ambiguo. Specificare "da X a Y €" o "calcolato sui consumi". | Medio |
| G4 | Box trust | "Più di 1 Milione" | Maiuscola "Milione" errata (sostantivo comune). Correggere: "più di 1 milione". | Basso |

### Sintassi (Pass B dedicato)

| # | Posizione | Problema | Severita |
|---|---|---|---|
| S1 | H2 "Voltura A2A per decesso" — frase 1 | "In caso di decesso dell'intestatario, è possibile richiedere la voltura per successione (o voltura mortis causa) per subentrare nel contratto mantenendo attiva la fornitura." — 26 parole, nesting inciso+gerundio, gerundio `mantenendo` ambiguo (soggetto: chi mantiene? l'intestatario, la voltura, il richiedente?). | **Medio** |
| S2 | H2 "Tempistiche" | frase 22.5 parole media, "così da garantire una corretta ripartizione" è anacoluto lieve + costrutto finale sospeso. | Basso |
| S3 | H2 "Modulo" | lista di 7 bullet ridondanti. "Dati anagrafici completi del nuovo e del precedente intestatario" = "Documento d'identità valido del nuovo intestatario" si sovrappongono parzialmente (nome/cognome/cf implicati dal documento). | Basso |
| S4 | Distribuzione frasi nei campioni | 3 campioni su 4 hanno sentence length media >= 18; nessuna frase short (<12). Rhythm piatto-lungo. | Medio |

### Ortografia (Pass C dedicato)

| # | Posizione | Problema | Severita |
|---|---|---|---|
| O1 | Più frasi | "è fondamentale", "è possibile", "è consigliabile" — accenti corretti (e grave). ✓ | — |
| O2 | "48,88 €" / "25,88 €" / "23 €" | virgola decimale corretta (italiano). ✓ | — |
| O3 | "Codice POD" "Codice PDR" | Maiuscole su "Codice" — accettabile in tabella, in prosa preferire minuscolo ("codice POD"). Corpo testo usa sia "codice POD" sia "Codice POD": **incoerenza**. | Basso |
| O4 | Punteggiatura | "☎️ Numero verde (rete fissa): 800.199.955" usa emoji telefono — inconsistente con resto pagina. Rimuovere emoji in copy editoriale. | Basso |
| O5 | "Lun–Ven" | usa en-dash — OK. Ma "Lun-Ven" (hyphen) nella CTA Papernest: **incoerenza tipografica** nella stessa pagina. | Basso |

### Coerenza (D)

| # | Area | Problema | Severita |
|---|---|---|---|
| D1 | Registro | Maggioranza uso impersonale ("è possibile", "è fondamentale", "è consigliabile"). Il "tu" compare solo nei bullet ("ti suggeriamo", "puoi farlo", "potrai completare", "riceverai"). Mix `tu` + impersonale = **Medio** per linee guida papernest.it. | **Medio** |
| D2 | Tono | "senza complicazioni e senza interruzioni del servizio" (closing H2 procedura) = tono marketing-rassicurativo. Rimuovere. | Basso |
| D3 | Coerenza topica | H2 #9 "Valutazione A2A contro altri fornitori" **non è topic voltura** — è comparazione fornitore. Fuori scope pagina "Voltura A2A". | **Medio** |
| D4 | Coerenza lessicale | "intestatario" / "titolare" / "nominativo" usati intercambiabilmente (sinonimi cycling = AI signal). Fissare "intestatario" come standard. | Medio |
| D5 | CTA mid-page | "Scopri le offerte più convenienti gas del mercato libero per te" dentro sezione voltura = topic drift (utente cerca voltura, non offerte gas). | **Medio** (vedi pilastro 5) |

### Score: 3/5

Rubrica pesata:
- Grammatica+ortografia (30%): 3.5 (pochi errori, ma filler "è fondamentale" + "Milione" + incoerenza "Codice POD")
- Sintassi (25%): 3 (gerundio ambiguo in mortis causa, frasi lunghe, rhythm piatto)
- Registro+tono (15%): 2.5 (mix tu/impersonale, tono marketing "senza complicazioni")
- Coerenza topica+lessicale (15%): 2.5 (H2 #9 fuori topic + sinonimi intestatario/titolare/nominativo)
- Ritmo+varieta frasi (15%): 3 (Gulpease `hard` su 3 campioni, sentence length sbilanciata su long)

**Punteggio pesato**: 3.5*0.3 + 3*0.25 + 2.5*0.15 + 2.5*0.15 + 3*0.15 = 1.05 + 0.75 + 0.375 + 0.375 + 0.45 = **3.0/5**.

### Pass 2 (score >= 4? No → 3/5, ma pass 2 comunque eseguito per rigor)

- Quarto campione (mortis causa) analizzato → conferma Gulpease `hard` e frase 26 parole di media.
- Pass dedicato punteggiatura: trovata incoerenza en-dash/hyphen (O5) e emoji in box contatti (O4).
- Pass dedicato tono: trovata chiusura "senza complicazioni" (D2) e "è consigliabile" (G2).

---

## 4. Internal Linking

### Summary
- **Total internal in-body links: 9** (target >= 10)
- **Count status: UNDER (9/10, serve 1 proposta minima + 5 upgrade per sezioni sotto-linkate)**
- Broken: 0
- Weak anchor match: 1 (link #5 "A2A vs Hera →" usa "→" come rumore, ma anchor OK)
- Generic anchors: 0
- Link density: 9 / ~780 parole body = ~1.15 link/100 parole (target 1-3) ✓

### Findings per-link

| # | Anchor | Target | Match fingerprint | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "guida completa sulla voltura del contatore" | /luce-gas/trasloco/voltura-contatore/ | 0.80 (voltura+contatore match) | OK | — |
| 2 | "Area Clienti A2A" | /luce-gas/fornitori-energia-elettrica/a2a/area-clienti/ | 1.00 | OK | — |
| 3 | "intestatario delle bollette" | /luce-gas/bolletta/intestatario-contratto-affitto/ | 0.40 (intestatario match, "bollette" vs "contratto-affitto" debole) | Basso (weak) | Anchor più preciso: "intestatario del contratto d'affitto" oppure ripuntare a /bolletta/ |
| 4 | "guida alla voltura mortis causa" | /luce-gas/trasloco/voltura-contatore/mortis-causa/ | 0.85 | OK | — |
| 5 | "A2A vs Hera →" | /luce-gas/compara/a2a-o-hera/ | 0.67 | OK | Rimuovere "→" dall'anchor text (rumore visivo, non SEO-friendly) |
| 6 | "Enel vs A2A →" | /luce-gas/compara/enel-o-a2a/ | 0.67 | OK | Idem rimuovere "→" |
| 7 | "Eni Plenitude vs A2A →" | /luce-gas/compara/eni-o-a2a/ | 0.60 | OK | Idem rimuovere "→" |
| 8 | "Iren vs A2A →" | /luce-gas/compara/iren-o-a2a/ | 0.67 | OK | Idem rimuovere "→" |
| 9 | "A2A vs Edison →" | /luce-gas/compara/a2a-o-edison/ | **NON TROVATO nel pool** | **Critico** | `/luce-gas/compara/a2a-o-edison/` non compare in link_pool.json (verificati tutti i compara/*/*a2a*). Probabile link rotto o pagina non pubblicata. **Da verificare manualmente** |

### Proposte link da aggiungere (target 10 minimo → serve almeno 1 nuovo + 5 upgrade suggeriti per rafforzare la pagina)

| # | Anchor suggerito | Target URL | Match fingerprint | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "contatti A2A" (numero verde + servizio clienti) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/numero-verde-contatti-assistenza/ | 0.90 | H2 "Contatti A2A per inviare la richiesta di voltura", paragrafo 1, dopo "consulta anche la guida aggiornata ai contatti A2A" — la anchor attuale è testo crudo, trasformarla in link |
| P2 | "codice POD" | https://www.papernest.it/luce-gas/contatore/luce/pod/ | 0.85 | H2 "Procedura Voltura A2A", paragrafo 1, step 2 ("Codice POD") + H2 "Modulo voltura A2A" bullet 4 |
| P3 | "codice PDR" | https://www.papernest.it/luce-gas/contatore/gas/pdr/ | 0.85 | H2 "Procedura Voltura A2A", step 2 + H2 "Modulo voltura A2A" bullet 4 (stessa posizione di P2) |
| P4 | "subentro A2A" (vs voltura) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/subentro/ | 0.95 | H2 "Quando fare la voltura A2A", paragrafo 1, frase 2 ("È necessaria quando cambia l'intestatario **ma il contatore resta attivo**") — distinguere voltura/subentro |
| P5 | "offerte A2A" o "A2A Click" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/ | 0.95 | Sostituire CTA inline fuori topic "Scopri le offerte più convenienti gas del mercato libero" con link interno a offerte A2A (coerente col topic pagina) |
| P6 | "allaccio A2A" (caso contatore non attivo) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/allaccio/ | 0.95 | H2 "Procedura Voltura A2A", step 1 ("Assicurati che il contatore sia attivo") — frase successiva: "se il contatore non è attivo, serve allaccio A2A" |
| P7 | "disdetta luce e gas" (se immobile vuoto) | https://www.papernest.it/luce-gas/operazioni/disdetta-luce-gas/ | 0.80 | H2 "Quando fare la voltura A2A", ultimo bullet ("può convenire valutare disdetta/chiusura utenze") — "disdetta/chiusura utenze" come anchor |
| P8 | "bolletta A2A" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/bolletta/ | 0.95 | H2 "Tempistiche", paragrafo 2, ultima frase ("riceverai la prima bolletta intestata al nuovo nominativo") — "prima bolletta" → link |
| P9 | "fasce orarie A2A" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/ | 0.85 | H2 "Modulo voltura A2A", nella sezione sostitutiva del CTA fuori topic — o come link correlato finale |
| P10 | "mercato libero energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.70 | Box hero/intro, menzione del contesto contrattuale voltura |

**Priorità**: P1, P2, P3, P4 sono upgrade/aggiunte critiche per UX (l'utente in pagina voltura ha bisogno di trovare subito POD/PDR e distinguere voltura/subentro/allaccio).

### Cannibalization flags

Cross-check con pool: esiste `/luce-gas/trasloco/voltura-contatore/` (voltura generica) + `/fornitori-energia-elettrica/a2a/voltura/` (questa) + `/fornitori-energia-elettrica/iren/voltura/` + `/fornitori-energia-elettrica/engie/voltura/` + `/fornitori-energia-elettrica/hera/voltura/`. Struttura fornitore-specifica corretta, no cannibalizzazione attiva (differenziazione per brand). ✓

### Pass 2

Pass 1 ha prodotto 2 finding (1 critico #9 + 1 basso #3). Non 0 → pass 2 non strettamente obbligatorio. Eseguito comunque con soglia missed-opportunity abbassata a 0.50:
- **Nuovo hit pass 2**: "modulistica A2A" → potenziale link a `/a2a/bolletta/rateizzazione/` (stessa famiglia modulistica) — match 0.55 → proposta P11 opzionale.
- **Hit pass 2**: "certificato di morte" / "autocertificazione" → nessun target papernest specifico nel pool (pagine legali non presenti). No proposta.
- **Hit pass 2**: "sportello fisico" → nessun target dedicato.

---

## 5. CTA Consistency + Gulpease verdict

### Intent H1
- H1: "Voltura A2A: procedura, costi, modulo e contatti"
- **Primary intent: Trasloco/Voltura** (process-specific: aiuto per fare voltura)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call | Hero pre-H1 | (presunto Papernest, numero non estratto dal WebFetch — **da verificare**) |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | Sotto hero post-H1 | form/simulatore |
| 3 | "Chiama subito Papernest per effettuare la voltura!" | call | Mid dopo H2 Contatti A2A | Phone Papernest (non mostrato numero esplicito nel fetch) |
| 4 | "Scopri le offerte più convenienti gas del mercato libero per te" | btn inline | H2 Modulo voltura A2A | form/offerte |
| 5 | "Chiama Papernest per attivare le offerte luce e gas!" | call | Bottom dopo H2 mortis causa | Phone Papernest |

### Findings

| # | Check | Issue | Severita | Fix |
|---|---|---|---|---|
| C1 | Topic match | CTA #2 "Attiva gratis **un'offerta**" e CTA #5 "Papernest per attivare le **offerte luce e gas**" — pagina è VOLTURA, non attivazione contratto. Mismatch intent. | **Medio** | Riscrivere: "Chiama Papernest per aiuto sulla voltura A2A" (allineato intent) |
| C2 | Topic match | CTA #4 "Scopri le offerte più convenienti **gas** del mercato libero" — fuori topic (pagina voltura A2A che include luce+gas, non offerte gas). | **Medio** | Rimuovere o sostituire con link interno a offerte A2A (vedi P5 pilastro 4) |
| C3 | Consistency wording | 3 CTA "call" con wording differente: "Chiama senza impegno" / "Chiama subito Papernest per effettuare la voltura" / "Chiama Papernest per attivare le offerte luce e gas". Wording mid-page (#3) = voltura ✓, bottom (#5) = attivazione offerte ✗. Incoerenza. | **Medio** | Allineare tutti i CTA "call" al topic voltura |
| C4 | Phone validity | Numero Papernest CTA **non estratto** dal fetch (WebFetch l'ha inferito come 800.199.955 implicito, ma è il numero A2A). **Da verificare in pagina live**: se il numero CTA Papernest è realmente esposto e quale. Contact page ufficiale = **02 94 75 68 03**. | **Critico** | Verifica in HTML live che CTA Papernest esponga 02 94 75 68 03 (Consulenti) e non altro numero |
| C5 | Hours consistency | CTA #3 e #5 dichiarano "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle **17:00**". Live contact page Consulenti = "Lun-Ven 9:00-20:00, Sab 9:00-**17:30**". Sabato off by 30 minuti. | **Critico** | Aggiornare a "Sab 9:00-17:30" |
| C6 | Density | 5 CTA su pagina di ~780 parole body = 1 CTA ogni 156 parole. Density alta ma accettabile (top/mid/bottom + 2 inline). Borderline. | Basso | Valutare rimozione CTA #4 (già Medio in C2) per ridurre density |
| C7 | Friction | CTA #2 "Attiva gratis un'**offerta in 5 minuti**" contraddice testo tempistiche: "4-7 giorni lavorativi". Mixed message se l'utente interpreta "attivazione = voltura". | **Medio** | CTA #2 riservare solo al flusso "cambio fornitore"; non farlo comparire sopra H1 voltura |
| C8 | Legal proximity | Tabella costi "25,88 € + IVA" + "23 € + IVA" **senza data di validità** e senza link a delibera ARERA di riferimento. Vicino a CTA di attivazione. | Medio | Aggiungere footnote "Valori indicativi aggiornati a [data], soggetti a revisione ARERA" |

### Gulpease verdict (cross-segnale da pilastro 3)

- Media pagina: **48.9** (banda `hard`, fuori target 55-70)
- 3 campioni su 4 fuori target
- Verdetto: **Medio** — testo troppo denso per landing consumer. Azioni: spezzare frasi sopra 22 parole (H2 tempistiche, H2 mortis causa), sostituire "è fondamentale/possibile/consigliabile" con verbo attivo al "tu".

### Pass 2

Pass 1 ha prodotto 8 finding CTA. Non 0 → pass 2 non strettamente richiesto. Eseguito re-check mirato:
- **Phone recheck**: non essendo riuscito ad estrarre il numero reale del CTA Papernest dal fetch, il finding C4 resta aperto con stato **DA VERIFICARE**.
- **Hours recheck**: contact page live conferma "Sab 9:00-17:30" (Consulenti) / "Sab 9:30-17:30" (Servizio Clienti). Nessuna variante supporta "17:00". Finding C5 confermato **Critico**.
- **H1-intent recheck**: "Voltura" = Trasloco. Nessun CTA della pagina dice "aiuto per la voltura" in modo generico; tutte le call sono invito ad attivare/chiamare. Intent mismatch confermato.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico] Orari CTA sbagliati (C5)**: "Sab 9:00-17:00" → aggiornare a "Sab 9:00-17:30" (Consulenti) su entrambi i box CTA mid e bottom. Cross-check live contact page.
2. **[Critico] Link A2A vs Edison (pilastro 4 #9)**: `/luce-gas/compara/a2a-o-edison/` non presente nel link_pool.json → probabile URL rotto/non pubblicato. Verificare in WP: se pagina non esiste, rimuovere link o crearla prima di pubblicare.
3. **[Critico] Numero telefono Papernest nel CTA (C4)**: verificare in HTML live che il numero mostrato sia **02 94 75 68 03** (Consulenti da contact page). Se diverso, correggere.
4. **[Medio] CTA fuori topic (C1+C2)**: CTA #2 "attiva offerta in 5 minuti", CTA #4 "offerte gas mercato libero", CTA #5 "attivare offerte luce e gas" — sostituire con wording voltura-centrico su pagina voltura. Chi arriva qui cerca voltura, non attivazione.
5. **[Medio] Link interni sotto target (pilastro 4)**: solo 9 link in-body (< 10). Implementare minimo P1–P4 (contatti A2A, codice POD, codice PDR, subentro A2A) per raggiungere 13 link contestuali e migliorare UX + topical authority.

**Note per revisione editoriale**:
- Gulpease 48.9 → spezzare le 3 frasi sopra 22 parole (H2 tempistiche, mortis causa, documenti).
- Registro: standardizzare "tu" (rimuovere "è fondamentale/possibile/consigliabile").
- H2 #9 "Valutazione A2A contro altri fornitori" fuori topic voltura → considerare spostamento in sidebar "Vedi anche" o rename "Dopo la voltura: confronta A2A con altri fornitori".
- Rimuovere "→" dagli anchor compara (non SEO-friendly).
- Lessico: fissare "intestatario" come standard (non alternare con "titolare" / "nominativo").

---

*Report generato da page-checker v2.0 — analisi 2026-04-24, link_pool 2026-04-17 (6 giorni).*
