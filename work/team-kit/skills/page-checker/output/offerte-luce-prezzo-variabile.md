# Page Check Report

**URL**: https://www.papernest.it/luce-gas/compara/offerte-luce/prezzo-variabile/
**Data analisi**: 2026-04-23
**Link pool version**: 2026-04-17 13:21 (6 giorni, FRESH)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 7 medi | 6 bassi**

Score italiano: 3.5/5  |  Gulpease: 56.6 (avg 3 campioni: 50.8 / 55.5 / 63.6)  |  page_avg_ai: 1.5  |  page_avg_spam: 10.0

Pass 2 eseguiti: P1 sì, P2 sì, P3 sì, P4 sì, P5 sì

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Migliori offerte luce a prezzo variabile di aprile 2026" | 55 | 9 | 0 | 25 | GREEN | superlative:migliori, kw_heavy:0.44 |
| H2 #1: "Migliori offerte luce a prezzo variabile di aprile 2026" | 55 | 9 | 0 | 25 | GREEN | superlative+kw_heavy |
| H2 #2: "Tutte le offerte luce a prezzo variabile di aprile 2026" | 55 | 10 | 0 | 15 | GREEN | kw_heavy:0.40 |
| H2 #3: "Offerte luce a prezzo variabile: stabilità e risparmio su misura per ogni esigenza" | 82 | 13 | 0 | 15 | GREEN | too_long:82ch |
| H2 #4: "Le principali offerte dei fornitori a prezzo variabile" | 54 | 8 | 0 | 15 | GREEN | kw_heavy:0.38 |
| H2 #5: "Conviene di più un prezzo fisso o variabile?" | 44 | 8 | 0 | 0 | GREEN | clean |
| H2 #6: "Come si calcola il prezzo variabile in bolletta" | 47 | 8 | 5 | 0 | GREEN | query_like_start |
| H2 #7: "Cosa pensano davvero gli utenti del prezzo variabile" | 52 | 8 | 13 | 0 | GREEN | query_like_start, vague_intensifier:davvero |
| H2 #8: "Commenti reali da Reddit e YouTube" | 34 | 6 | 0 | 0 | GREEN | clean |
| H2 #9: "Offerte luce variabile: monoraria, bioraria, multioraria" | 56 | 6 | 0 | 15 | GREEN | kw_heavy:0.50 |
| H2 #10: "I principali fornitori di energia in Italia" | 43 | 7 | 0 | 0 | GREEN | clean |
| H2 #11: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: **1.5**
- page_avg_spam: **10.0**
- page_verdict: **GREEN**
- repeated_h2_starter: **null** (no repetition — buono)

### Finding strutturale — H1 = H2 #1 duplicato

**[Medio]** H1 "Migliori offerte luce a prezzo variabile di aprile 2026" e H2 #1 sono la **stessa identica stringa**. Violazione struttura semantica (un H1 segnala il tema pagina, l'H2 introduce la prima sezione — duplicare implica ridondanza SEO e rumore screen-reader).
- **Posizione**: top pagina (H1 + primo H2)
- **Fix**: cambiare H2 #1 in label della sezione ranking, es. *"Classifica 3 migliori offerte variabili — aprile 2026"* (ai=0, spam=10).

### Pass 2 (tutti GREEN al pass 1)

Ricerca filler subtle, monotony, topic drift abbassando soglie:

1. **[Basso] filler subtle in H2 #7** — *"davvero"* gia flaggato. Intensificatore vago tipico AI-writing. **Fix**: "Cosa pensano gli utenti del prezzo variabile" (ai=5, -8pt).
2. **[Basso] kw_heavy cluster** — 5 H2 su 11 contengono "prezzo variabile" + 4 contengono "offerte luce". Density lessicale elevata → rischio percepito stuffing. Non critico (mirror di search intent) ma eventuale rewrite H2 #9 in "Tariffe monoraria, bioraria e multioraria" (rimuove ridondanza).
3. **[Basso] H2 #3 monotony rhythm** — 82 char vs media 48 char. Outlier che rompe scanning. **Fix rewrite**: *"Profili offerta variabile: alto consumo, green, PLACET, seconda casa"* (58 char, ai=0 spam=10).
4. **[Basso] topic drift H2 #8 "Commenti reali da Reddit e YouTube"** — coerente con H2 #7 ma la sequenza #6 "Come si calcola" → #7 "Cosa pensano" → #8 "Commenti" → #9 "monoraria/bioraria" introduce uno stacco tematico (utenti → ritariffazione). **Fix**: spostare #9 prima di #7, o rinominare #9 con taglio piu' pratico tipo *"Scegliere tra monoraria, bioraria, multioraria"*.

### Rewrite proposte

Solo strutturali (nessun YELLOW/RED). Raccomandate:

**H1 = H2 #1 duplicato**
Original (H2 #1): "Migliori offerte luce a prezzo variabile di aprile 2026" (ai=0 spam=25 GREEN)
Rewrite: "Classifica 3 migliori offerte variabili — aprile 2026" (ai=0 spam=10 GREEN)

---

## 2. Fact-Check

### Tabella claim

| # | Claim | Fonte cercata | Stato | Note |
|---|---|---|---|---|
| 1 | "SEV Tutela Libera Luce — 57,56 €/mese" (Rank 1) | Portale Offerte ARERA | ⚠ Non confermato | Portale Offerte 404 via fetch. Verificare manualmente su ilportaleofferte.it/portaleOfferte/it |
| 2 | "Leggera Luce — 58,00 €/mese" | idem | ⚠ Non confermato | idem |
| 3 | "Illumia Luce Flex — 58,75 €/mese" | idem | ⚠ Non confermato | idem |
| 4 | "Eni Plenitude Trend Casa: PUN + 0,022 €/kWh, 12 €/mese quota fissa" | eniplenitude.com | ⚠ Non confermato | Sito provider bloccato al fetch — verificare manualmente |
| 5 | "Sorgenia Next Energy Sunlight: PUN + 0,007 €/kWh, quota 0" | sorgenia.it | ⚠ Non confermato | idem |
| 6 | "Octopus Flex Mono: PUN + 0,009 €/kWh, quota 72 €/anno" | octopusenergy.it | ⚠ Non confermato | idem |
| 7 | "Enel Flex Luce: PUN + 0,022 €/kWh, 144 €/anno" | enel.it | ⚠ Non confermato | idem |
| 8 | "A2A Smart Casa: PUN + 0,025 €/kWh, quota 0" | a2aenergia.eu | ⚠ Non confermato | idem |
| 9 | "Range PUN aprile 2026: 0,09–0,12 €/kWh" | mercatoelettrico.org (GME) | ⚠ Non confermato | Dato volatile mensile — obbligatoria fonte |
| 10 | "PUN ha superato 0,50 €/kWh (2021-2022)" | GME / stampa energia | ✓ Confermato | Claim storico largamente documentato (picco ott 2022 ~0,54 €/kWh PUN mensile) |
| 11 | Numero verde "02 94 75 68 03" | papernest.it/contact/ | ✓ Confermato | Match con contact page live |
| 12 | Orari "Lunedì-Venerdì 9:00-20:00 / Sabato 9:00-17:00" | papernest.it/contact/ | ✗ **Errato** | Contact page live recita Sabato **9:00-17:30** (non 17:00) |
| 13 | "Più di 1 Milione di clienti" (papernest global) | papernest.com claim | ⚠ Non confermato | Claim corporate — no fonte pubblica citata in pagina |
| 14 | "4,8/5 su Trustpilot" | trustpilot.com/review/papernest.it | ⚠ Non confermato | Rating Trustpilot fluttua — verificare live |
| 15 | "270 kWh" (consumo mensile riferimento) | ARERA consumo medio | ✓ Confermato | 270 kWh/mese ≈ 3.240 kWh/anno coerente con cliente tipo ARERA |
| 16 | "Range prezzo fisso 2026: 0,12–0,14 €/kWh" | Portale Offerte ARERA | ⚠ Non confermato | Dato senza fonte esplicita in pagina — obbligatorio citare |
| 17 | "0,12 €/kWh Fixed price offers starting point" | — | ⚠ Non confermato | Stessa carenza |
| 18 | Claim ARERA "recesso gratuito senza preavviso" | arera.it | ✓ Confermato | Coerente con delibera ARERA 292/2024/R/com (cliente domestico mercato libero) |
| 19 | "144 €/anno = 12 €/mese" Eni Plenitude quota fissa | Conversione aritmetica | ✓ Confermato | 12 × 12 = 144 |
| 20 | "80 € in meno all'anno (spread 0,007 vs 0,025 su 2.700 kWh)" | Calcolo aritmetico | ✓ Confermato | (0,025 − 0,007) × 2700 = 48,6 €/anno → claim **errato matematicamente** |

### Finding fact-check

- **[Critico #1] Orari sabato sbagliati** — pagina recita *"Sabato dalle 9:00 alle 17:00"* (2 istanze), contact page live dice **17:30**. Posizione: call box sotto ranking top 3 + call box finale. **Fix**: update a "Sabato 9:00-17:30".
- **[Critico #2] Calcolo spread errato** — pagina dice *"un'offerta con spread 0,007 €/kWh costa circa 80 € in meno all'anno rispetto a una con spread 0,025 €/kWh, su un consumo tipo di 2.700 kWh"*. Matematica: (0,025 − 0,007) × 2.700 = **48,60 € all'anno**, non 80. Posizione: paragrafo spiegazione spread. **Fix**: sostituire "circa 80 €" con "circa 49 €" oppure alzare il consumo di riferimento a 4.400 kWh per giustificare 80 € (ma discrepa con 270 kWh/mese = 3.240 kWh/anno usati altrove).
- **[Medio] Prezzi offerte senza data esplicita mensile** — le quote €/mese (57,56 / 58,00 / 58,75 ecc.) appaiono con "aprile 2026" solo nel titolo pagina. Ogni prezzo senza tag data inline = finding Medio (Gotcha 5). **Fix**: aggiungere tooltip o note "dato al 23/4/26, fonte Portale Offerte ARERA" sulla tabella.
- **[Medio] Range prezzo fisso/variabile senza fonte** — *"Tra 0,12 e 0,14 €/kWh"* (fisso) e *"PUN intorno a 0,23 €/kWh"* non hanno fonte citata inline. **Fix**: link a ilportaleofferte.it oppure pun papernest interno.
- **[Medio] Claim "1 Milione di clienti" senza supporto** — usato nel CTA copy. **Fix**: aggiungere "(dato papernest aggregato FR+IT+ES)" o rimuovere.

### Pass 2

0 finding al pass 1 non applicabile (pass 1 ha gia prodotto 5 finding). Pass 2 eseguito su date obsolete: ok nessun "marzo 2026" hardcoded fuori contesto. Check citazione link `rincari del PUN` → `/report/guerra-bollette-aumento-prezzi-luce-gas-marzo-2026/` → **marzo** 2026 in URL + contenuto report 54.8% fisso, coerente. Accettabile.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Avg parole/frase par.1 | 32.3 | 21 | ⚠ (troppo lungo) |
| Avg parole/frase par.2 spread | 18.2 | 21 | ✓ |
| Avg parole/frase par.3 PUN | 15.2 | 21 | ✓ |
| Gulpease par.1 | 50.8 | 55-70 | ⚠ HARD |
| Gulpease par.2 | 55.5 | 55-70 | ✓ |
| Gulpease par.3 | 63.6 | 55-70 | ✓ (easy) |
| Gulpease media | 56.6 | 55-70 | ✓ |
| Registro | tu | tu | ✓ coerente |
| Tono | informativo-pratico | target | ✓ |

### Grammatica (pass dedicato)

**[Basso] Eufonica mancante**: *"Abbiamo confrontato le tariffe attive **a aprile 2026**"* → davanti a vocale si usa **"ad aprile"**. Posizione: primo paragrafo dopo H1. **Fix**: "ad aprile 2026".

**[Medio] Maiuscole giorni della settimana**: *"dal **Lunedì** al **Venerdì** ... il **Sabato**"* — in italiano i giorni vanno minuscoli. Posizione: call box (2 istanze). **Fix**: "dal lunedì al venerdì ... il sabato".

**[Basso] Maiuscola impropria**: *"Più di 1 **Milione** di clienti"* — "milione" va minuscolo (non e' nome proprio). Posizione: call box. **Fix**: "più di 1 milione di clienti".

### Sintassi (pass dedicato)

**[Medio] Periodo troppo lungo par.1**: la seconda frase del paragrafo intro ha 47 parole con doppio connettore ("Abbiamo confrontato... incrociando... con... qui trovi... e un confronto reale..."). Gulpease 50.8 (hard). **Fix**: spezzare in due: *"Abbiamo confrontato le tariffe attive ad aprile 2026, incrociando i dati ARERA con i listini di oltre 20 fornitori. Qui trovi le 3 migliori offerte variabili del momento, la tabella completa con stima mensile su 270 kWh e un confronto tra fisso e variabile."*

**[Basso] Ambiguita soggetto**: *"Viene espresso in €/kWh e resta invariato per tutta la durata del contratto."* — soggetto implicito "lo spread" separato da 2 frasi indietro. **Fix**: "Lo spread viene espresso in €/kWh...".

### Ortografia (pass dedicato)

**[Basso] Trattino em** — uso inconsistente di "–" (en dash) e "-" (hyphen) nelle soglie prezzo ("0,12–0,14 €/kWh" vs "Mon-Fri"). Papernest convention: usare en dash per range numerici. Ok.

**[Basso] Accenti** — testo pulito. Nessun "se" + condizionale irregolare trovato. *"si compone"*, *"si ricalcola"* corretti. OK.

### Coerenza (pass dedicato)

**[Basso] Registro oscillante** — prevale "tu" (corretto per target), ma call box introduce tono esortativo-commerciale (*"Affidati al nostro servizio semplice, veloce e senza compromessi!"*) che stacca dal tono informativo del corpo. **Fix**: attenuare marketing in *"Scopri il servizio papernest: semplice e veloce"*.

**[Basso] Lessico doppione**: body usa *"prezzo variabile"* e *"tariffe indicizzate"* come sinonimi senza chiarire. **Fix**: prima occorrenza *"offerte a prezzo variabile (o indicizzato)"* poi usare uno dei due.

### Pass 2 (score 3.5/5 → pass 2 opzionale, eseguito per rigore)

- **Campione 4** (call box marketing): "Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" — 15 parole, Gulpease stimato 60 OK, ma uso di *"migliore"* superlativo + iperbole *"risparmiare"* senza quantificazione (generic claim).
- **Punteggiatura dedicata**: 2 trattini em corretti nella tabella fisso/variabile. Due punti usati bene. Nessun virgoletta tipografica mancante. OK.
- **Tono dedicato**: corpo tecnico-informativo consistente, call box piu' commerciale (notato sopra). Split tono atteso su pagina transactional, accettabile.

### Score complessivo italiano: **3.5/5**

- Grammatica (30%): 3.5/5 — errori maiuscole giorni + "a aprile"
- Sintassi (25%): 3/5 — periodo lungo par.1 rompe Gulpease target
- Registro (15%): 4/5 — tu coerente, marketing oscilla
- Coerenza (15%): 4/5 — lessico variabile/indicizzato da allineare
- Ritmo (15%): 3.5/5 — par.1 hard, resto OK

---

## 4. Internal Linking

### Summary

- Total internal links **in-body** (escluso nav/footer/breadcrumb): **18** (12 in accordion fornitori + 6 in prose guide + 1 breadcrumb content + 1 provider-list) → **OK, >= 10**
- Total internal links **page complessivi** (inclusi footer nav): 90+
- Broken: **2** | Weak match: 0 | Generic anchors: **4**
- Link density in-body: ~1,2 per 100 parole body (target 1-3) → OK

### Findings per-link

| # | Anchor | Target | Status | Severita | Action |
|---|---|---|---|---|---|
| 1 | "Scopri di piu sull'offerta" (Octopus) | /fornitori-energia-elettrica/octopus-energy/flex/ | **404** | Critico | Fix URL o rimuovere card Octopus |
| 2 | "Vedi tutte le offerte Octopus" | /fornitori-energia-elettrica/octopus-energy/offerte/ | **404** | Critico | Fix URL o rimuovere card |
| 3 | "Scopri di piu sull'offerta" (Eni) | /eni-plenitude/offerte/trend-casa/ | OK pool | Basso | Anchor generica — rewrite es. "Dettagli Plenitude Trend Casa" |
| 4 | "Scopri di piu sull'offerta" (Sorgenia) | /sorgenia/offerte/next-energy-sunlight/ | OK live (non in pool ma 200) | Basso | Pool da aggiornare + anchor generica |
| 5 | "Scopri di piu sull'offerta" (Enel) | /enel/offerte/flex-luce/ | OK pool | Basso | Anchor generica |
| 6 | "Scopri di piu sull'offerta" (A2A) | /a2a/offerte/smart-casa/ | OK pool | Basso | Anchor generica |
| 7 | "Scopri di piu sull'offerta" (Edison) | /edison/offerte/dynamic-luce-gas/ | OK pool | Basso | Anchor generica |
| 8 | "guida" | /luce-gas/guida/differenza-mercato-libero-tutelato/ | OK pool | Medio | Anchor mono-token generico → "guida mercato libero vs tutelato" |
| 9 | "ARERA" | /luce-gas/mercato-energetico/arera/ | OK pool | OK | Match 1.0 fingerprint |
| 10 | "bolletta" | /luce-gas/bolletta/ | OK pool | OK | — |
| 11 | "PUN" | /luce-gas/mercato-energetico/pun/ | OK pool | OK | — |
| 12 | "rincari del PUN" | /report/guerra-bollette-aumento-prezzi-luce-gas-marzo-2026/ | OK live | OK | — |

### Finding anchor aggregati

- **[Critico #3]** Link 1 → `/octopus-energy/flex/` ritorna 404 (verificato live). Posizione: accordion "I principali fornitori → Octopus Energy".
- **[Critico #4]** Link 2 → `/octopus-energy/offerte/` ritorna 404. Stessa posizione.
- **[Medio] 5 anchor "Scopri di piu sull'offerta" identici** → zero differenziazione SEO/UX. Fix: specificare il nome offerta (*"Dettagli Plenitude Trend Casa"*, *"Dettagli Sorgenia Next Energy"*, ecc.).
- **[Medio] Anchor "guida" mono-token** → rewrite *"guida al mercato libero e tutelato"* (match fingerprint 1.0 pool).

### Proposte link da aggiungere (count >= 10, min 5 upgrade)

Content ha 18 link in-body → soglia ok. Propongo **7 upgrade** (match pool 1.0 su keyword body non linkate):

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "prezzo fisso o indicizzato" | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | 0.75 | H2 "Conviene di piu un prezzo fisso o variabile?" — primo paragrafo intro al confronto |
| 2 | "simulatore bolletta luce e gas" | /luce-gas/compara/simulatore-bolletta-luce-gas/ | 1.00 | H3 "Simula la tua bolletta luce e gas" — anchor pulsante/CTA |
| 3 | "offerte luce PLACET" | /luce-gas/compara/offerte-luce-placet-economiche/ | 1.00 | H2 "Offerte luce a prezzo variabile: stabilita..." — H3 "Offerte PLACET" paragrafo intro |
| 4 | "offerte luce green" | /luce-gas/compara/offerte-green/ | 1.00 | H2 profili — H3 "Offerte green" paragrafo |
| 5 | "offerte seconda casa" | /luce-gas/compara/offerte-luce-gas/seconda-casa/ | 1.00 | H2 profili — H3 "Offerte seconda casa" |
| 6 | "GME Gestore dei Mercati Energetici" | https://www.mercatoelettrico.org (external) | ext | FAQ Q6 "Dove trovo il valore del PUN" — ancora l'external ufficiale |
| 7 | "recesso gratuito senza penali" | /luce-gas/operazioni/recesso-contratto-luce-gas/ | 1.00 | Tabella fisso/variabile — riga "Cambio fornitore" |
| 8 | "offerte luce bioraria" | /luce-gas/compara/offerte-luce/biorarie/ | fingerprint OK | H2 "Offerte luce variabile: monoraria, bioraria, multioraria" — H3 "Tariffa bioraria" |
| 9 | "offerte luce monoraria" | /luce-gas/compara/offerte-luce/monorarie/ | fingerprint OK | idem H3 "Tariffa monoraria" |
| 10 | "consumo medio luce" | /luce-gas/guida/consumo-medio-luce/ | 0.67 | Paragrafo dove si cita 270 kWh riferimento |

### Cannibalization flags

- **[Medio] Sovrapposizione con `/offerte-luce/`** (URL genitore) — pagina hub luce citata in breadcrumb. Verificare che internal anchor non porti a "Migliori offerte luce aprile 2026" diluendo target keyword "prezzo variabile". Suggerimento: mantenere differenziazione keyword fra hub e variante variabile.
- **[Basso] Sovrapposizione con hub PLACET** (`/offerte-luce-placet-economiche/`) — Block profili cita PLACET che ha pagina dedicata. Nessun conflitto se link proposto #3 viene aggiunto (upgrade linking → chiarisce intent).

### Pass 2

Soglia abbassata a 0.50: identificate 3 ulteriori opportunita (sopra gia proposte come borderline — inclusioni #10 e #11). Documentato.

---

## 5. CTA Consistency

### Intent H1

Primary intent: **Compare** (ranking di offerte luce variabili → utente compara prezzi/spread)
Secondary intent: **Attivare** (CTA telefono porta a consulenza attivazione)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn header | top nav | call Papernest |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | sotto titolo | call Papernest |
| 3 | "Chiama Papernest e attiva la migliore offerta luce..." | call box | dopo ranking top 3 | 02 94 75 68 03 |
| 4 | "Chiama Papernest..." (replica) | call box | fondo pagina | 02 94 75 68 03 |
| 5 | "Simula la tua bolletta luce e gas" | quiz form | H3 dedicata | internal form |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| 1 | Orari sabato "9-17:00" vs contact page live "9-17:30" (gia flaggato in P2) | **Critico** | Update a 17:30 sui 2 call box |
| 2 | CTA "Attiva gratis un'offerta in 5 minuti" — claim "5 minuti" non verificato contro process reale | Basso | Verificare o attenuare ("in pochi minuti") |
| 3 | CTA #3 e #4 sono identici stringa-per-stringa in 2 posizioni | Basso | Se scelta intenzionale ok, altrimenti variare CTA #4 in *"Parla con un consulente papernest — 02 94 75 68 03"* per non ripetere |
| 4 | "La migliore offerta luce del momento" su pagina variabile — claim vago (migliore secondo cosa?) + dissonanza semantica (pagina variabile ma CTA dice "luce" generica) | Medio | *"Parla con un consulente papernest e attiva un'offerta luce variabile"* — allinea CTA al focus pagina |
| 5 | Friction: CTA principale forza chiamata telefonica senza opzione form/chat visibile da body | Basso | Considerare seconda CTA *"Scrivici"* in call box |
| 6 | Density CTA: 4 CTA di chiamata + 1 quiz → friction/aggressivita media. Coerente con pattern hub papernest. OK |

### Pass 2

Re-check phone + hours contro contact page:
- Phone 02 94 75 68 03: **confermato**.
- Hours weekday: **confermato** (9-20).
- Hours weekend: **errato** (pagina dice 17:00, live 17:30).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** Correggere orari sabato "9-17:00" → **"9-17:30"** in entrambi i call box (verifica contact page live). `P2 #1, P5 #1`
2. **[Critico]** Aritmetica spread errata: *"circa 80 €"* → **"circa 49 €"** (oppure alzare esplicitamente il consumo di riferimento). `P2 #2`
3. **[Critico]** 2 link Octopus Energy 404 (`/octopus-energy/flex/` + `/octopus-energy/offerte/`) → trovare URL valido o rimuovere card Octopus dall'accordion. `P4 #1+#2`
4. **[Medio]** H1 = H2 #1 duplicato → rinominare H2 #1 in *"Classifica 3 migliori offerte variabili — aprile 2026"*. `P1 strutturale`
5. **[Medio]** Aggiungere 5+ link interni upgrade: simulatore bolletta, PLACET, green, seconda casa, prezzo fisso vs indicizzato, recesso, bioraria/monoraria — gia specificati con posizione esatta. `P4 proposte`

### Fix Medi aggiuntivi (secondo ordine)

6. **[Medio]** Maiuscole giorni settimana + "Milione" → minuscoli nei 2 call box.
7. **[Medio]** Prezzi tabella senza data esplicita inline → aggiungere "dato al 23/4/26, Portale Offerte ARERA".
8. **[Medio]** 5 anchor "Scopri di piu sull'offerta" identici → differenziare con nome offerta.
9. **[Medio]** Range prezzi fisso/variabile senza fonte citata → link a PUN papernest o ilportaleofferte.
10. **[Medio]** Spezzare periodo lungo paragrafo 1 (47 parole, Gulpease 50.8 HARD).

### Fix Bassi

11. *"a aprile"* → *"ad aprile"* (eufonica).
12. Claim "1 milione clienti" senza fonte — aggiungere contesto o rimuovere.
13. Soften *"la migliore offerta luce del momento"* nei call box.
14. Allineare lessico "prezzo variabile" / "indicizzato".
15. H2 #7 rimuovere *"davvero"* filler.
16. Attenuare *"servizio senza compromessi"* call box.

---

## Verdetto finale

**Fix necessari ⚠** — 2 critici risolvibili (orari + matematica spread), 2 critici extra (link Octopus 404), 7 medi, 6 bassi. Score IT 3.5/5, Gulpease 56.6 in range, heading GREEN. Pubblicabile dopo fix top 5.
