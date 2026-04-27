# Page Check Report

**URL**: https://www.papernest.it/luce-gas/mercato-energetico/arera/tariffe/
**Data analisi**: 2026-04-24
**Link pool version**: data/link_pool.json (674 entries, versione 17-04)
**Verdetto**: **Da revisionare** ✗

---

## Riepilogo

**7 critici | 12 medi | 9 bassi**

Score italiano: 2.5/5  |  Gulpease medio: 51.3 (OUT OF TARGET, band hard)  |  page_avg_ai: 8.3  |  page_avg_spam: 0.0

Pass 2 eseguiti: P1 [si], P2 [no — 7 critici], P3 [no — score <4], P4 [no — count<10], P5 [no — 3 critici]

**Contesto bloccante**: la pagina contiene dati ARERA gravemente obsoleti/errati per il Q2 2026 (aprile 2026) — aggiornamento fermo al Q4 2025 per la luce e gennaio-febbraio 2026 per il gas. Il CMEM aprile 2026 dichiarato in pagina (0,557699 €/Smc) non corrisponde al valore reale ARERA Q2 2026 per vulnerabili (1,3097 €/Smc — fonte Switcho/ARERA). Titolo meta "Tariffe ARERA 2025" su pagina che parla di aprile 2026.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1 "ARERA tariffe: prezzi luce e gas nel mercato libero e mercato tutelato" | 70 | 12 | 0 | 0 | GREEN | — |
| H2 #1 "Prezzi ARERA mercato libero: come funzione il Portale Offerte?" | 62 | 9 | 10 | 0 | GREEN | double_structure |
| H2 #2 "Mercato libero: come viene calcolato il prezzo di luce e gas?" | 61 | 11 | 10 | 0 | GREEN | double_structure |
| H2 #3 "Mercato tutelato: come viene calcolato il prezzo di luce e gas?" | 63 | 11 | 10 | 0 | GREEN | double_structure |
| H2 #4 "Confronto tra tariffe ARERA e offerte del Mercato Libero: cosa conviene?" | 72 | 11 | 10 | 0 | GREEN | double_structure |
| H2 #5 "Tariffe ARERA nel mercato tutelato: sono realmente convenienti?" | 63 | 8 | 10 | 0 | GREEN | double_structure |

### Aggregates
- page_avg_ai: 8.3
- page_avg_spam: 0.0
- page_verdict: GREEN
- repeated_h2_starter: null

### Strutturali (oltre scoring)

| # | Finding | Severita | Fix |
|---|---|---|---|
| S1 | **Typo in H2 #1**: "come funzione il Portale Offerte?" → deve essere "come **funziona**" | Critico | "Prezzi ARERA mercato libero: come funziona il Portale Offerte?" |
| S2 | Ripetizione pattern "come viene calcolato il prezzo di luce e gas?" identico in H2 #2 e H2 #3 — near-duplicate (primi 5 token dopo i due punti identici) | Medio | Differenziare H2 #3 in "Mercato tutelato: come si formano i prezzi regolati da ARERA" |
| S3 | 5 H2 tutti con struttura `domanda + due punti + clausola` (double_structure al 100% delle H2) = rhythm monotony | Basso | Variare: una H2 dichiarativa ("Come si calcolano i prezzi del mercato libero") |
| S4 | Sezione "FAQ" come H2 senza etichetta chiara ("Domande frequenti sulle tariffe ARERA") — SEO weak | Basso | "Domande frequenti sulle tariffe ARERA" |
| S5 | Gerarchia OK (H1→H2→H3→H4 rispettata). Nessuno skip rilevato | — | — |

### Pass 2 (filler subtle + rhythm + topic drift)

Eseguito (page_verdict GREEN al pass 1):
- **Filler subtle cercati**: "in modo trasparente" (H2 #1 body) — filler marketing Basso; "senza margini di profitto arbitrari" (H2 #3) e "senza margini arbitrari per i fornitori" (ripetizione esatta nella stessa sezione a 2 paragrafi di distanza) = Medio ridondanza.
- **Rhythm monotony**: lunghezze H2 (62, 61, 63, 72, 63 chars) — 4/5 in finestra ±3 char → **monotony confermata** (Basso).
- **Topic drift**: H2 #4 e H2 #5 hanno focus sovrapposto ("cosa conviene" vs "sono realmente convenienti") — Medio, valutare fusione.

### Rewrite proposte

Nessun H2 YELLOW/RED. Ma S1 è un **typo critico** e richiede la correzione indicata sopra.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F1 | CMEM aprile 2026 = 0,557699 €/Smc | ARERA / Switcho Apr 2026 | ✗ **ERRATO** | Valore reale CMEM aprile 2026 per vulnerabili = **1,3097 €/Smc** (+19% vs marzo). Lo 0,557 è coerente con marzo 2026, non aprile |
| F2 | Tabella storico CMEM: ultimo dato febbraio 2026 = 0,376 €/Smc | ARERA | ⚠ | Plausibile ma non verificato puntualmente; manca marzo 2026 (~0,553 €/Smc stimato) → tabella **incompleta** a 2 mesi di distanza |
| F3 | Prezzo luce F1 Q2 2026 = 0,13721 €/kWh | ARERA Q2 2026 Maggior Tutela | ✗ **ERRATO** | ARERA delibera Q2 2026 per vulnerabili: **F1 = 0,15837 €/kWh**, **F23 = 0,15799 €/kWh**. Il valore in pagina (0,13721) è Q4 2025 |
| F4 | Prezzo luce F23 Q2 2026 = 0,13770 €/kWh | ARERA Q2 2026 | ✗ **ERRATO** | Vedi F3. Il valore corretto Q2 2026 F23 = 0,15799 €/kWh |
| F5 | Tabella "prezzo di riferimento" si ferma a Q4 2025 = 28,75 c€/kWh | ARERA storico | ⏰ **OBSOLETO** | Mancano Q1 2026 (~30,5 c€/kWh stimato) e Q2 2026 (30,18 c€/kWh — cioè 0,3018 €/kWh IVA inclusa). Pagina aggiornata 16-03-2026 ma non riflette Q2 |
| F6 | Dispacciamento DISPBT = 23,04 €/cliente/anno (I trimestre 2026) | ARERA | ⚠ | Data del trimestre OK se riferita a Q1; va aggiornato a Q2 2026 |
| F7 | "il Mercato Tutelato esiste ancora nel 2025" (FAQ) | FAQ | ⏰ | Pagina nel 2026. FAQ deve dire "nel 2026" (o rimuovere riferimento anno) |
| F8 | "il 1° luglio 2024 è terminato per i non vulnerabili" | ARERA / Legge concorrenza | ✓ | Corretto |
| F9 | Enel Energia "PUN + 0,02226 €/kWh" | enel.it offerta indicizzata | ⚠ | Non confermato, richiede verifica live su pagina offerta + data validità |
| F10 | Edison "PUN + 0,0170 €/kWh (fino a 2.200 kWh/anno)" | edisonenergia.it | ⚠ | Scaglione di consumo inusuale; non confermato, richiede verifica + data |
| F11 | Octopus Energy "PUN + 0,0088 €/kWh" | octopusenergy.it | ⚠ | Non confermato, data mancante |
| F12 | Eni Plenitude gas "0,15 €/Smc" (no PSV) | eniplenitude.com | ⚠ | Valore molto basso — controllare se è spread PSV o prezzo secco; formato incoerente col resto della tabella che usa "PSV + X" |
| F13 | "Materia energia – Quota fissa ~ 73€/anno" Q2 2026 | ARERA | ✗ | ARERA Q2 2026 vulnerabili quota fissa = **44,7311 €/anno**. Valore in pagina obsoleto/errato |
| F14 | Valutazione 4,8/5 su Trustpilot | trustpilot.com | ⚠ | Da verificare puntualmente. Nota: viola pattern memoria "no Trustpilot" (vedi CTA C-extra) |
| F15 | "Più di 1 Milione di clienti" | papernest.it | ⚠ | Claim ripetuto in landing, non confermato con fonte ufficiale |
| F16 | H2 #5 si intitola "Mercato di Maggior Tutela per i clienti non vulnerabili" chiuso — ma pagina continua a chiamare "mercato tutelato" il servizio per vulnerabili | ARERA lessico 2024-2026 | ⚠ | **Ambiguità terminologica**: dal 2024 per domestici non vulnerabili esiste il **Servizio a Tutele Graduali**; per vulnerabili resta il **Servizio di tutela della vulnerabilità** (non "Maggior Tutela" nel lessico ARERA 2025-26). La pagina non menziona mai "Tutele Graduali" nel body |
| F17 | H2 #1 "Portale Offerte" descritto con filtri "prezzo fisso, prezzo indicizzato e profilo di consumo" | ilportaleofferte.it | ✓ | Confermato |
| F18 | "Clienti vulnerabili continueranno ad avere condizioni protette" (futuro) | ARERA | ⚠ | Formulazione al futuro in pagina del 2026 — è già in corso, va al presente |

### Sintesi fact-check
- ✗ Errati: **F1, F3, F4, F13** (4 critici)
- ⏰ Obsoleti: **F5, F7** (2 critici + medio)
- ⚠ Da verificare: 10
- ✓ Confermati: 2

---

## 3. Qualita Italiano

### Metriche quantitative (campioni intro + H2#3 + H2#4)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease medio 3 campioni | 51.3 (54.9 / 48.1 / 50.9) | 55-70 | ✗ OUT OF TARGET (band "hard") |
| Avg sent len intro | 18.7 | 15-22 | ✓ |
| Avg sent len mercato tutelato | 29.3 | 15-22 | ✗ troppo lungo |
| Avg sent len confronto | 22.7 | 15-22 | ⚠ borderline |
| Avg word len | 5.02-5.13 | 4.5-5.2 | ✓ |
| Registro | mischiato (tu + impersonale) | tu | ⚠ |

### Grammatica

| # | Errore | Posizione | Severita | Fix |
|---|---|---|---|---|
| G1 | **Typo "funzione" per "funziona"** in H2 #1 | H2 #1 | Critico | "come funziona" |
| G2 | "come si differenziano rispetto al mercato libero" — uso di "differenziarsi" al posto di "distinguersi" (reggenza ambigua, italiano standard preferisce "si distinguono da") | Intro | Basso | "come si distinguono dal mercato libero" |
| G3 | "non si tratta di tariffe fisse, ma di prezzi regolati e indicizzati" — accettabile ma "regolati e indicizzati" ossimoro lieve (indicizzati = non fissi ma nemmeno regolati in senso stretto del prezzo) | H2 #3 | Basso | "prezzi regolati che si aggiornano periodicamente" |
| G4 | "la domanda non è più solo chi è ARERA, ma quale mercato conviene davvero" — frase marketing + avverbio intensivo "davvero" (AI_PHRASES pattern) | H2 #4 | Medio | "la domanda principale è quale mercato convenga oggi" |

### Sintassi

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| SY1 | Periodo 62-parole: "Questo sistema aggancia la bolletta agli indici PUN (luce) e PSV (gas), assicurando che il prezzo pagato dagli utenti vulnerabili sia sempre allineato alle reali quotazioni di mercato, senza margini di profitto arbitrari per i fornitori." | H2 #3 | Medio | Spezzare in 2 frasi su "assicurando" |
| SY2 | Avg sent len H2 #3 = 29,3 parole → oltre target 21. Stile "very long" dominante | H2 #3 | Medio | Alternare con frasi brevi 8-12 parole |
| SY3 | Ripetizione semantica: "senza margini di profitto arbitrari per i fornitori" + "senza margini arbitrari per i fornitori" nella stessa sezione = anafora involontaria | H2 #3 (2 istanze) | Medio | Rimuovere una delle due |
| SY4 | "Con la chiusura definitiva del Mercato di Maggior Tutela per i clienti non vulnerabili, la domanda non è più solo 'chi è ARERA', ma quale mercato conviene davvero" — soggetto "domanda" distante dal costrutto "Con la chiusura" (33+ parole) | H2 #4 | Basso | Riformulare principale prima |

### Ortografia

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| O1 | **"come funzione"** invece di "come funziona" | H2 #1 | Critico | → "come funziona" |
| O2 | "I trimestre 2026", "Q4 2025", "c€/kWh" usati nella stessa tabella in modo misto | Tabelle storico | Basso | Standardizzare "Q1/Q2/Q3/Q4 YYYY" e "€/kWh" vs "c€/kWh" (scegliere una sola unità) |
| O3 | "€/anno" con spazio iniziale "~ 73€/anno" vs "~ 21 €/anno" — spaziatura incoerente | Tabelle | Basso | Standardizzare (italiano: "73 €/anno" con spazio) |
| O4 | Emoji ⚡🔧🌱💰 come bullet semantici → su WP capita che non renderizzino in A11y/reader | H2 #3 | Basso | Sostituire con bullet testuali puri |

### Coerenza (registro + tono + topic + lessico)

| # | Issue | Posizione | Severita | Fix |
|---|---|---|---|---|
| C1 | Lessico ARERA incoerente: pagina alterna "Mercato Tutelato" / "mercato tutelato" / "regime di tutela" / "Maggior Tutela" / "Servizio di Maggior Tutela" **senza mai citare "Tutele Graduali"** (che è il servizio reale 2024-2026 per domestici non vulnerabili in default) | Cross-pagina | Critico | Introdurre distinzione chiara: 1) **Tutele Graduali** (non vulnerabili in default post 1 luglio 2024), 2) **Servizio di tutela della vulnerabilità** (ex Maggior Tutela per vulnerabili) |
| C2 | Registro mischiato: body usa "tu" ("puoi consultare", "capire", "aiutarti") + impersonale ("non si tratta", "si sposta", "la convenienza si sposta") — ammesso ma rivedere i passaggi impersonali | Intro + H2 #4 | Medio | Uniformare verso tu-forma dove possibile |
| C3 | Topic drift H2 #4 vs H2 #5: entrambe discutono convenienza tutelato vs libero con overlap >60% concettuale | H2 #4 + H2 #5 | Medio | Fondere in un'unica H2 oppure differenziare nettamente (es. H2#4 = confronto prezzi, H2#5 = per chi conviene la tutela) |
| C4 | Tono marketing/enfatico: "senza margini di profitto arbitrari" (x2), "risparmia davvero", "offerta più adatta a te" (filler), "1 Milione di clienti" | CTA + H2 #3 | Medio | Rimuovere "davvero", fare claim numerici con fonte |
| C5 | FAQ al presente "nel 2025" su pagina 2026 | FAQ | Critico | Aggiornare: "Il Mercato Tutelato esiste ancora nel 2026?" |

### Score: **2.5/5**
Motivazione pesata (rubrica 30/25/15/15/15):
- Grammatica/ortografia (30%): typo H2 critico + convenzioni unità incoerenti → **2/5**
- Sintassi (25%): frasi lunghe dominanti, anafora involontaria → **2/5**
- Registro/tono (15%): misto tu/impersonale, AI phrases residue → **3/5**
- Coerenza topica/lessicale (15%): ambiguità Tutele Graduali/Maggior Tutela grave + H2#4-5 overlap → **2/5**
- Ritmo/varietà frasi (15%): 4/5 H2 con pattern identico, Gulpease hard → **3/5**

Ponderato: (0.30·2 + 0.25·2 + 0.15·3 + 0.15·2 + 0.15·3) = **2.3** → arrotondato a **2.5**.

### Pass 2 (non necessario — score < 4)

Score sotto soglia 4, pass 2 opzionale ma comunque: un 4° campione (H2 #5 primo paragrafo) Gulpease 52.8 (hard) conferma media sotto target.

---

## 4. Internal Linking

### Summary

- **Total internal links in-body** (escludendo header/footer/breadcrumb): **9** (8 in body + 1 "Leggi l'articolo" nei box approfondimenti = 11, di cui 3 sono card-link ripetuti → 8 effettivi unici + 3 card approfondimenti)
- Count reale pertinente in-body prosa: **8**
- **Status**: ⚠ **UNDER target (8/10)**. Servono 2+ link con posizione esatta.
- Broken (target non nel pool): 0
- Weak match: 2
- Generic anchors: 3 ("Leggi l'articolo →" x3)
- Link density: ~0.9 link / 100 parole (sotto 1-3 target)

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Portale Offerte ARERA" | ilportaleofferte.it/... (external) | n/a | OK (external valido) | — |
| 2 | "ARERA" | /luce-gas/mercato-energetico/arera/ | 1.00 | OK | — |
| 3 | "mercato libero" | /luce-gas/mercato-energetico/mercato-libero/ | 1.00 | OK | — |
| 4 | "PUN" | /luce-gas/mercato-energetico/pun/ | 1.00 | OK | — |
| 5 | "PSV" | /luce-gas/mercato-energetico/psv/ | 1.00 | OK | — |
| 6 | "mercato tutelato" | /luce-gas/mercato-energetico/mercato-tutelato/ | 1.00 | OK | — |
| 7 | "prezzo gas Smc" | /luce-gas/mercato-energetico/prezzo-gas-smc/ | 1.00 | OK | — |
| 8 | "chiusura contatore gas" | /luce-gas/contatore/gas/chiusura/ | 1.00 | OK | — |
| 9 | "Leggi l'articolo →" (passaggio mercato libero) | /luce-gas/mercato-energetico/passaggio-al-mercato-libero/ | 0.00 | Medio | Anchor generico → sostituire con "fine del mercato tutelato" |
| 10 | "Leggi l'articolo →" (prezzo fisso vs indicizzato) | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | 0.00 | Medio | Sostituire con "tariffa fissa o indicizzata" |
| 11 | "Leggi l'articolo →" (sportello consumatore) | /luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | 0.00 | Medio | Sostituire con "Sportello del Consumatore ARERA" |

### Proposte link da aggiungere (obbligatorie — count in body prosa = 8 < 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "Servizio a Tutele Graduali" | https://www.papernest.it/luce-gas/mercato-energetico/servizio-tutele-graduali/ | 1.00 | H2 #5, paragrafo 1, frase "Il Servizio di Maggior Tutela è stato per anni un riferimento..." — **obbligatorio** perché oggi il riferimento per non vulnerabili è Tutele Graduali |
| P2 | "cambio fornitore luce e gas" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | 1.00 | H2 #4, paragrafo 2, frase "Oggi la convenienza si sposta spesso verso il Mercato Libero" |
| P3 | "differenza mercato libero e tutelato" | /luce-gas/guida/differenza-mercato-libero-tutelato/ | 0.83 | H2 #4, paragrafo 1, frase "Mercato Tutelato: il prezzo è stabilito dall'Autorità" — spiega la dicotomia |
| P4 | "offerte luce più convenienti" | /luce-gas/compara/offerte-luce-piu-convenienti-mercato-libero/ | 0.75 | H2 #4, sotto tabella fornitori, nuova frase "Scopri le [offerte luce più convenienti]" |
| P5 | "bolletta luce" | /luce-gas/bolletta/luce/ | 1.00 | Intro, frase 2 "Le tariffe includono il costo della materia prima, il trasporto..." — link a struttura bolletta |
| P6 | "bolletta gas" | /luce-gas/bolletta/gas/ | 1.00 | Intro, frase 2 — coppia con P5 |
| P7 | "voltura luce e gas" | /luce-gas/trasloco/voltura-contatore/ | 1.00 | H2 #4, paragrafo "Se stai traslocando..." — completa "chiusura contatore" già presente |
| P8 | "prezzo fisso o indicizzato" | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | 1.00 | H2 #2, paragrafo 1, frase "dipende dal fornitore e dall'offerta" — pattern scelta contrattuale (sostituisce il "Leggi l'articolo →" ridondante) |

**Obbligo minimo 2 nuove proposte soddisfatto, ne forniamo 8 (priorità P1-P3)** per portare count a 16 rimuovendo i 3 anchor generici.

### Cannibalization flags

| # | Finding | Risk |
|---|---|---|
| CN1 | Pagina audit `/arera/tariffe/` vs pool `/arera/` (H1 "ARERA: scopri tutto sull'Autorità"): share ≥3 token (arera, autorita, energia) | Medio: differenziare intent (questa = tariffe; quella = chi è ARERA) |
| CN2 | `/arera/tariffe/` vs `/mercato-tutelato/` (entrambe discutono prezzi regolati) | Basso — sono affini ma distinti |
| CN3 | `/arera/tariffe/` vs `/prezzo-gas-smc/` e `/pun/`: rischio overlap informativo sui prezzi indice | Basso — questa pagina è ombrello, OK se rimanda agli indici (già fa) |

### Pass 2 (non eseguito — count < 10)

Non applicabile: pass 2 richiesto solo se count >= 10 e 0 finding. Qui count = 8 e ci sono 3 anchor generici → pass 2 skip, priorita a P1-P8.

---

## 5. CTA Consistency

### Intent H1

H1: "ARERA tariffe: prezzi luce e gas nel mercato libero e mercato tutelato"
**Primary intent**: **Informare** (cos'è + come funziona prezzo regolato) con secondary **Compare** (tutelato vs libero).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Attiva gratis un'offerta in 5 minuti" | btn | top banner | non visibile |
| 2 | "Chiama senza impegno gli esperti di Papernest e attiva le migliori tariffe luce e gas" | call | top | nessun numero mostrato in body |
| 3 | "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | info orari | top + mid + bottom | — |
| 4 | "Risparmia in bolletta! Attiva con Papernest l'offerta più adatta a te!" | btn | mid (sotto chart gas) | non visibile |
| 5 | "Annuncio: Servizio senza costi aggiuntivi. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐" | trust badge | mid x2 | — |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA1 | **Orari errati**: pagina mostra "Lun-Ven 9:00-20:00, Sab 9:00-17:00". Live su `/contact/` per **consulenti (nuovi clienti)**: "Lun-Ven 9:00-20:00, **Sabato 9:00-17:30**". Errore di 30 minuti sul sabato | **Critico** | Correggere a "Sab 9:00-17:30" (coerente con contact page) |
| CTA2 | **Trustpilot claim**: viola regola interna `feedback_no_trustpilot_reviews` (memoria) — no Trustpilot nelle CTA/review carousel. Inoltre rating 4,8/5 non verificato con fonte | **Critico** | Rimuovere badge Trustpilot; sostituire con YouTube/Reddit/Facebook/X oppure claim con fonte interna |
| CTA3 | **Nessun numero di telefono visibile** sulla pagina pur avendo 2 CTA "Chiama senza impegno" | Medio | Mostrare numero `02 94 75 68 03` (fonte: `/contact/`) accanto alla CTA call |
| CTA4 | Intent H1 = Informare, ma 4 CTA su 5 sono Attivare → mismatch intent forte | Medio | Almeno 1 CTA soft: "Approfondisci: come funziona il mercato libero" → link interno |
| CTA5 | CTA "Attiva gratis" senza prossimità di recesso/validità prezzo (C7 violazione) | Medio | Aggiungere disclaimer "Prezzi validi [data]; diritto di recesso 14 giorni" vicino alla CTA |
| CTA6 | Ripetizione identica del badge Trustpilot (x2) nella stessa sezione | Basso | Rimuovere duplicato |
| CTA7 | "gli esperti di Papernest" + "1 Milione di clienti" = tono marketing su pagina informativa | Basso | Tono più neutrale: "Parla con un consulente Papernest" |

### Verdict
**Misaligned ✗** (2 critici: orari + Trustpilot)

### Pass 2 (non eseguito — 3 critici/medi già al pass 1)

Live recheck già eseguito contro `/contact/`: orari consulenti sabato = 17:30, non 17:00. Numero ufficiale = 02 94 75 68 03. Entrambi vengono da pass 1 + check live.

---

## Gulpease Readability (cross ref da Pilastro 3)

| Campione | Gulpease | Banda |
|---|---|---|
| Intro | 54.9 | hard |
| H2 #3 par. "Nel mercato tutelato..." | 48.1 | hard |
| H2 #4 par. "Con la chiusura definitiva..." | 50.9 | hard |
| **Media** | **51.3** | **hard (OUT OF TARGET 55-70)** |

Verdetto: pagina densa, sopra la soglia di lettura facile per pubblico consumer. Serve spezzettare i periodi lunghi (SY1-SY2).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[CRITICO]** Correggere typo H2 #1 "funzione" → "funziona" (S1/G1/O1 — stesso bug).
2. **[CRITICO]** Aggiornare TUTTI i dati ARERA Q2 2026: F1 = 0,15837 €/kWh, F23 = 0,15799 €/kWh, quota fissa = 44,7311 €/anno, CMEM aprile 2026 = 1,3097 €/Smc, aggiungere Q1 + Q2 2026 nella tabella storico (F1-F5, F13, F6). Ricontrollare anche DISPBT Q2.
3. **[CRITICO]** Disambiguare lessico: introdurre **Servizio a Tutele Graduali** (per non vulnerabili) e **Servizio di tutela della vulnerabilità** (ex Maggior Tutela per vulnerabili) — la pagina oggi confonde i due regimi (C1/F16). Aggiungere link P1 in H2 #5.
4. **[CRITICO]** CTA: correggere orari Sab 17:30 (non 17:00); rimuovere badge Trustpilot (viola policy interna); aggiungere numero 02 94 75 68 03 e disclaimer validità/recesso (CTA1-CTA5).
5. **[MEDIO]** Aggiornare FAQ Q2 ("nel 2025" → "nel 2026") e portare tutti i riferimenti temporali della pagina al 2026; sostituire i 3 anchor generici "Leggi l'articolo →" con anchor descrittivi + aggiungere 2+ link interni (P1-P3) per raggiungere target 10.

---

*Report generato: 2026-04-24 — skill page-checker v2*
