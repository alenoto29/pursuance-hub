# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/sinergas/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (data/link_pool.json, 674 entries, 7 giorni — OK)
**Verdetto**: **Fix necessari** ⚠

---

## Riepilogo

**2 critici | 9 medi | 5 bassi**

Score italiano: 3/5  |  Gulpease: 45.0 (media 4 campioni, banda hard)  |  page_avg_ai: 0.0  |  page_avg_spam: 12.5 (H1+H2 #1 YELLOW per kw density)

Pass 2 eseguiti: P1 no (1 YELLOW gia presenti), P2 no (1 Critico + 1 Medio gia presenti), P3 no (finding gia presenti), P4 no (finding gia presenti), P5 no (finding gia presenti)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Sinergas Numero Verde: Contatti, Assistenza e Autolettura" | 57 | 7 | 0 | 30 | YELLOW | kw_heavy density=0.43, title_case_excess |
| H2 #1: "Contattare Sinergas: Il Numero Verde" | 36 | 5 | 0 | 45 | YELLOW | kw_stuffing density=0.60, title_case_excess |
| H2 #2: "Contatti e orari del servizio clienti Sinergas" | 46 | 7 | 0 | 0 | GREEN | — |
| H2 #3: "Guida all'Invio dell'Autolettura con Sinergas" | 45 | 7 | 0 | 0 | GREEN | — (title_case) |
| H2 #4: "Sinergas Italia: Indirizzo, orari e recapiti ufficiali (Carpi e Mirandola)" | 74 | 10 | 0 | 0 | GREEN | — |
| H2 #5: "Le Recensioni degli Utenti su Sinergas: Opinioni sul Servizio Clienti" | 69 | 10 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 0.0
- page_avg_spam: 12.5
- page_verdict: GREEN (nonostante 2 heading YELLOW, la media aggregata resta bassa)
- repeated_h2_starter: null (2 H2 iniziano con "Sinergas" — 2/5 = 40%: soglia count >=3 NON raggiunta, quindi no flag automatico, ma monotony subliminale da segnalare)

### Rewrite proposte (per YELLOW)

**H1 Original** (ai=0 spam=30 YELLOW):
"Sinergas Numero Verde: Contatti, Assistenza e Autolettura"
Reasons: kw_heavy, title_case_excess

**H1 Rewrite** (ai=0 spam=10 GREEN):
"Sinergas: numero verde, contatti e come inviare l'autolettura"
Changes: rimosso title case, densita primary kw 0.25 (2/8), aggiunta funzione informativa ("come inviare"), length 62ch.

**H2 #1 Original** (ai=0 spam=45 YELLOW):
"Contattare Sinergas: Il Numero Verde"
Reasons: kw_stuffing density=0.60, title_case_excess

**H2 #1 Rewrite** (ai=0 spam=5 GREEN):
"Qual e il numero verde di Sinergas e quando chiamare"
Changes: rimosso title case, kw density 0.30, aggiunto user-intent ("quando chiamare").

### Altri finding strutturali

- [Basso] H3 "Sinergas Carpi" e "Sinergas Mirandola" — near-duplicate prefix. Suggerito: "Sportello Carpi" + "Sportello Mirandola".
- [Basso] Title Case nei H2 #3 ("Guida all'Invio dell'Autolettura con Sinergas") — stile italiano vuole minuscola su "Invio" / "Autolettura". Rewrite: "Guida all'invio dell'autolettura con Sinergas".

### Pass 2
Non eseguito: 2 H2 YELLOW al pass 1 + finding strutturali bassi presenti. Anti-complacency soddisfatta.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde **800 038 083** | sinergas.it/contatti | ✓ | Confermato ufficialmente, gratuito fisso+mobile |
| 2 | Orari numero verde **lun-ven 8-20, sab 8-13** | sinergas.it/contatti | ✓ | Confermato ("weekdays 8-20, saturdays 8-13") |
| 3 | Numero **autolettura 800 854 026** | sinergas.it/contatti | ✓ | Confermato |
| 4 | SMS autolettura **339 9950097** | sinergas.it (non trovato nel contatti) | ⚠ | Non confermato da fonte ufficiale recuperata — DA VERIFICARE su area clienti o bolletta Sinergas |
| 5 | Indirizzo **Carpi: Via Alghisi 19, 41012 (MO)** | sinergas.it | ✓ | Headquarters confermato |
| 6 | Indirizzo **Mirandola: Via Maestri del Lavoro 38, 41037 (MO)** | sinergas.it | ✓ | Sede operativa confermata |
| 7 | **Numero sportello Carpi: 053528111** | sinergas.it | ⚠ | Non trovato sul sito ufficiale — DA VERIFICARE |
| 8 | **Numero sportello Mirandola: 0535 123456 (se disponibile)** | sinergas.it | ✗ | Nella pagina compare letteralmente "(se disponibile)" = contenuto placeholder non rifinito, il numero sembra fittizio (pattern "123456"). **Critico** |
| 9 | Sinergas fa parte del **Gruppo AIMAG** | aimag.it | ✓ | Confermato |
| 10 | Orari sportello Carpi: lun/mar/gio/ven 08:00-12:45 + 14:00-16:00, mer 08:00-14:00, sab 08:15-12:00 | sinergas.it | ⚠ | Formato orari non verificato sulla fonte recuperata — DA VERIFICARE |
| 11 | Orari sportello Mirandola: lun-ven 08:00-13:00 | sinergas.it | ⚠ | Non confermato — DA VERIFICARE |
| 12 | Claim **"Papernest: oltre 1 milione di clienti"** + **4,8/5 su Trustpilot** | papernest.it / Trustpilot | ⚠ | Claim marketing, va affiancato da link/data — senza data di validita e finding minimo |
| 13 | Box Papernest orari **"Lun-Ven 9:00-20:00, Sab 9:00-17:00"** | papernest.it/contact | ⏰ | ERRATO: il sito ufficiale indica **Sab 9:00-17:30** per consulenti / lun-gio 8:30-21:00 ven 8:30-19:00 sab 9:30-17:30 per servizio clienti. **Critico** |
| 14 | Recensione "ufficio Sinergas di Este" | — | ⚠ | Este (PD) non compare tra le sedi ufficiali di Sinergas (Carpi + Mirandola). La recensione e attribuita a un ufficio non elencato — inconsistenza topica |
| 15 | Recensione "sportello di Ellera di Corciano" | — | ⚠ | Anche Ellera di Corciano (PG) non compare tra le sedi ufficiali in pagina — stesso issue: crea dissonanza con il blocco "Sinergas Italia: indirizzo ufficiali (Carpi e Mirandola)" |

### Pass 2
Non eseguito: 1 Critico (#8), 1 Critico (#13), 5 Medi (#4,#7,#10,#11,#14/#15), 1 Basso (#12) gia al pass 1.

---

## 3. Qualita Italiano

### Metriche quantitative (4 campioni)

| Sample | Words | Sent | Gulpease | Verdict |
|---|---|---|---|---|
| 1 — intro H1 | 77 | 2 | 44.1 | OUT OF TARGET (hard) |
| 2 — primo paragrafo H2 #1 | 74 | 4 | 48.6 | OUT OF TARGET (hard) |
| 3 — paragrafo SMS autolettura (H2 #3) | 74 | 3 | 48.5 | OUT OF TARGET (hard) |
| 4 — chiusura H2 #2 "questioni amministrative" | 36 | 2 | 38.7 | OUT OF TARGET (very hard) |

**Media Gulpease: 45.0 — banda hard — fuori target 55-70.**

| Metrica | Valore osservato | Benchmark | Stato |
|---|---|---|---|
| Avg parole/frase (media 4 campioni) | ~25 | 15-22 | ⚠ Sopra |
| Gulpease medio | 45.0 | 55-70 | ✗ Sotto |
| Registro | tu (in CTA) + impersonale (in corpo "e possibile") | tu | ⚠ Misto |
| Subordinate >2 livelli | 2 occorrenze (intro + SMS) | 0 | ⚠ |

### Grammatica [Pass dedicato]

- [Medio] "**disdetta contrattuale** contrattuale" — duplicazione aggettivo (H2 #2, paragrafo 2, bullet 2). Fix: "disdetta contrattuale".
- [Basso] "**Numero sportello 0535 123456 (se disponibile)**" — H2 #4, Mirandola: l'inciso "(se disponibile)" tradisce un contenuto non rifinito (oltre al Critico fattuale gia in fact-check #8).
- [Medio] "**orari e recapiti ufficiali (Carpi e Mirandola)**" vs contenuto recensioni che menziona Este + Ellera di Corciano — incoerenza topica tra H2 #4 e H2 #5 (vedi coerenza).

### Sintassi [Pass dedicato]

- [Medio] Intro H1: una sola frase di 58 parole ("Se stai cercando informazioni... dedicato al Servizio Clienti") — nesting > 2 livelli (condizionale + completive + relativa). Frattura in 2 frasi consigliata.
- [Basso] H2 #1 paragrafo "Lo stesso approccio commerciale e adottato da altri fornitori di energia elettrica e gas" — frase generica a chiusura, bassa densita informativa, potrebbe essere rimossa o sostituita con un link.
- [Medio] H2 #3 "Se opti per l'ultima modalita, il messaggio SMS sara cosi composto: lettera G seguita da uno spazio..." — costruzione procedurale lunga senza lista. Trasformare in elenco numerato (1. lettera G, 2. spazio, 3. codice autolettura, 4. spazio, 5. valori lettura).

### Ortografia [Pass dedicato]

- Nessun errore di accento rilevato (e/e, perche, piu, cosi, gia correttamente marcati nella fonte HTML).
- [Basso] Coerenza tipografica numeri telefonici: "800 038083" (intro) vs "800 038 083" (CTA) — uniformare spaziatura standard "800 038 083".
- [Basso] Apostrofi: "l'azienda", "l'ultima", "l'autolettura" corretti. OK.

### Coerenza (registro + tono + topic + lessico)

- [Medio] **Registro misto**: corpo pagina usa impersonale ("e possibile contattare", "attraverso questo network", "puoi provvedere") mescolato a "tu" nei CTA ("stai cercando", "il tuo"). Uniformare a "tu".
- [Medio] **Topic drift H2 #5 vs H2 #4**: H2 #4 elenca come sedi Carpi+Mirandola; le recensioni in H2 #5 citano Este e Ellera di Corciano — l'utente si chiede se Sinergas abbia altre sedi. Fix: introdurre frase chiarificatrice ("Sinergas opera anche in altre regioni attraverso sportelli commerciali convenzionati") oppure sostituire le recensioni con altre attinenti a Carpi/Mirandola.
- [Basso] **Tono box Papernest** ("le migliori offerte", "senza compromessi", "4,8/5 su Trustpilot ⭐⭐⭐⭐⭐") — marketing aggressivo + claim senza data di validita. Spostare i claim in un callout con fonte + data.

### Score: **3/5**

Motivazione pesata:
- Grammatica/ortografia (30%): 3.5/5 — un errore di duplicazione + coerenza formattazione numeri
- Sintassi (25%): 2.5/5 — Gulpease 45 (sotto target), frase da 58 parole, nesting
- Registro (15%): 2.5/5 — mix tu/impersonale
- Coerenza (15%): 2.5/5 — recensioni fuori sedi dichiarate + box Papernest marketing
- Ritmo (15%): 3/5 — poche frasi brevi, distribuzione sbilanciata verso long

Media pesata ~2.9 → arrotondato **3/5**.

### Pass 2
Non eseguito: score < 4 e finding gia emersi.

---

## 4. Internal Linking

### Summary
- **Total internal in-body links a papernest.it: 5** (target >= 10) — **UNDER, servono 5 proposte minime**
- 1 link esterno (prontobolletta.it) — non in link pool papernest, va sostituito con alternativa papernest
- Broken: 0 (tra i 5 link papernest) | Weak match: 0 | Generic anchors: 0
- Link density: ~0.7/100 parole (pagina ~720 parole) — molto basso

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "offerte gas o luce di Sinergas" | /fornitori-energia-elettrica/sinergas/ | 0.67 | OK | — |
| 2 | "voltura gas o luce" | /trasloco/voltura-contatore/ | 0.67 | OK | — |
| 3 | "disdetta contrattuale" | /operazioni/disdetta-luce-gas/ | 0.50 | Weak | Consigliato anchor "disdetta luce e gas" (match 1.0) |
| 4 | "subentro gas o luce" | /trasloco/subentro-contatore/ | 0.50 | Weak | Consigliato "subentro contatore" (match 1.0) |
| 5 | "fornitori di energia elettrica e gas" | /fornitori-energia-elettrica/ | 1.0 | OK | — |
| 6 | "allaccio gas" | prontobolletta.it/allaccio-gas/ | n/a | **Medio** | Link esterno a dominio prontobolletta.it (non papernest). **Sostituire** con `/fornitori-energia-elettrica/iren/allaccio-gas/` o rimuovere; papernest non ha pillar allaccio-gas generico ma l'external link su pagina editoriale papernest.it e un'anomalia |

### Proposte link da aggiungere (min 5, count = 5 → target 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "cambio fornitore luce e gas" | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0.85 | H2 #2, paragrafo 2, bullet "lo switch, ovvero il **cambio di fornitore**" |
| 2 | "autolettura del contatore" (pillar) | https://www.papernest.it/luce-gas/contatore/ *(verificare esistenza pillar)* oppure /iren/autolettura/ come ancoraggio tematico | 0.70 | H1 intro, frase "inviare l'autolettura del contatore" |
| 3 | "mercato libero dell'energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.75 | H1 intro, frase "attivo nel mercato libero" |
| 4 | "riattivazione del contatore gas" | https://www.papernest.it/luce-gas/contatore/gas/riattivazione/ | 0.80 | H2 #2, paragrafo 2, bullet "subentro gas o luce per riattivare una fornitura cessata" |
| 5 | "recesso contratto luce e gas" | https://www.papernest.it/luce-gas/operazioni/recesso-contratto-luce-gas/ | 0.80 | H2 #2, paragrafo 3, frase "questioni amministrative legate a ... rateizzazione" — aggiungere frase su recesso |
| 6 (upgrade) | "leggere la bolletta luce e gas" | https://www.papernest.it/luce-gas/bolletta/ | 0.75 | H2 #3, paragrafo 1, frase "il codice autolettura e indicato nella **prima pagina della bolletta**" |

### Cannibalization flags
- [Basso] Fingerprint overlap tra questa pagina (`sinergas numero verde contatti assistenza`) e `/luce-gas/fornitori-energia-elettrica/sinergas/` ("Sinergas: offerte, contatti e recensioni dei clienti") — entrambe targettizzano "Sinergas contatti" + "Sinergas recensioni" (ultimo H2 sovrapposto). Medio: confermare differenziazione intent (numero-verde = assistenza telefonica vs sinergas/ = overview).

### Pass 2
Non eseguito: count link < 10 + 2 Weak + 1 Medio esterno gia emersi al pass 1.

---

## 5. CTA Consistency

### Intent H1
- H1: "Sinergas Numero Verde: Contatti, Assistenza e Autolettura"
- Primary intent: **Informare** (trovare contatti ufficiali Sinergas)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn/call | top (header sticky) | — |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | mid (box consulente) | attivazione papernest |
| 3 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | btn | mid | attivazione papernest |
| 4 | "Assistenza utenze luce e gas senza compromessi con Papernest" | box informativo | bottom | orari indicati |
| P1 | Phone box Numero Verde Sinergas | call | corpo H2 #1 | 800 038 083 |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Mismatch intent**: H1 e informativo (trovare numero verde Sinergas), ma 3 CTA su 4 spingono attivazione Papernest = hijack intent. Utente che cerca "sinergas numero verde" e in mood assistenza, non cambio fornitore. | Medio | Mantenere 1 CTA "callback Papernest" soft + ridurre push attivazione a 1 blocco finale |
| C4 | **Orari box Papernest errati**: pagina dichiara "Lun-Ven 9:00-20:00, Sab 9:00-17:00" — ufficiali su /contact/ sono "Lun-Ven 9:00-20:00, Sab 9:00-**17:30**" (consulenti) / servizio clienti ha orari estesi diversi | **Critico** | Aggiornare a "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (consulenti) |
| C1b | Claim **"Papernest non e partner di Sinergas"** — disclosure corretta, ma formato "Annuncio:" poco chiaro. Segnalare come disclaimer formale con piu visibilita | Basso | Rendere il disclaimer visivo (box dedicato, non prefisso "Annuncio:") |
| C5 | **Densita CTA Papernest eccessiva** su pagina informativa: 4 CTA distinte con wording diverso ("Chiama senza impegno" / "Attiva gratis" / "Risparmia in bolletta" / "Assistenza senza compromessi") = over-solicitation | Medio | Ridurre a 2 CTA Papernest max, wording coerente |
| C6 | **Friction**: CTA Papernest "senza compromessi" vicino a disclaimer "non e partner di Sinergas" — messaggio ibrido per utente che cerca aiuto Sinergas | Basso | Separare visivamente sezione "info Sinergas" da sezione "cosa offre Papernest" |
| C3 | Phone box Numero Verde 800 038 083 verificato ufficiale (sinergas.it) — OK | — | — |
| C7 | Nessun link recesso/opt-out vicino ai CTA di attivazione Papernest | Basso | Aggiungere link a /recesso-contratto-luce-gas/ nel box CTA (gia proposto in pillar 4 #5) |

### Verdict
**Misaligned** ⚠ — CTA Papernest che sovrastano intent informativo + 1 Critico su orari.

### Pass 2
Non eseguito: 1 Critico + 2 Medi + 2 Bassi gia emersi al pass 1.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Pillar 2 #8]** Sostituire/rimuovere "Numero sportello Mirandola: 0535 123456 (se disponibile)" — numero fittizio + placeholder non rifinito. Cercare numero reale su sinergas.it o rimuovere la riga.
2. **[Critico — Pillar 2 #13 + Pillar 5 C4]** Allineare orari box Papernest a quelli live su /contact/ — fix "Sab 9:00-17:00" → "Sab 9:00-17:30" (consulenti).
3. **[Medio — Pillar 4]** Internal linking sotto target: aggiungere 5 link papernest con posizione indicata (cambio-fornitore-luce-gas, mercato-libero, riattivazione-contatore-gas, recesso-contratto, bolletta-luce-gas) + rimuovere link esterno prontobolletta.it per "allaccio gas".
4. **[Medio — Pillar 1]** Rewrite H1 + H2 #1 per abbassare keyword density + title case: "Sinergas: numero verde, contatti e come inviare l'autolettura" / "Qual e il numero verde di Sinergas e quando chiamare".
5. **[Medio — Pillar 3]** Uniformare registro (sempre "tu", rimuovere "e possibile contattare" → "puoi contattare") + spezzare intro H1 da 58 parole in 2 frasi per alzare Gulpease da 44 a ~58. Correggere duplicazione "disdetta contrattuale contrattuale".

---

*Report generato da page-checker v2 il 2026-04-24.*
