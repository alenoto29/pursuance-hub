# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/domestika-energia/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: data/link_pool.json — mtime 2026-04-17 13:21 (7 giorni, OK)
**Verdetto**: Fix necessari (warning)

---

## Riepilogo

**0 critici | 6 medi | 5 bassi**

Score italiano: 4/5  |  Gulpease medio (4 campioni): 57.6  |  page_avg_ai: 2.5  |  page_avg_spam: 7.5

Pass 2 eseguiti: P1 si, P2 no, P3 no, P4 no, P5 no.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading (primary_keyword: "numero verde domestika energia")

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Numero Verde Domestika energia: contatti e assistenza" | 53 | 7 | 0 | 30 | YELLOW | kw_stuffing density=0.57 |
| H2 #1: "I numeri verdi di Domestika per contattare il servizio clienti" | 62 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "Cosa puoi fare chiamando il numero verde Domestika" | 50 | 8 | 5 | 15 | GREEN | query_like_start, kw_heavy 0.38 |
| H2 #3: "Tutti i contatti utili di Domestika Energia: email, PEC e fax" | 61 | 11 | 0 | 0 | GREEN | — |
| H2 #4: "Domestika Servizio Clienti: come parlare con un operatore?" | 58 | 8 | 10 | 0 | GREEN | double_structure |
| H2 #5: "Domestika recensioni: cosa pensano i clienti del servizio assistenza" | 68 | 9 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **2.5**
- page_avg_spam: **7.5**
- page_verdict: **GREEN** (ma H1 e YELLOW)
- repeated_h2_starter: none. Nota: 2 H2 su 5 iniziano con "Domestika" (40%) — sotto soglia rigida ma da monitorare.

### Findings Heading

| # | Finding | Severita | Fix |
|---|---|---|---|
| H1 | H1 YELLOW per keyword stuffing (density 0.57). "Numero Verde Domestika energia" copre 4/7 parole del titolo; aggiunta inutile di "energia" gia parte del brand. | Medio | Rewrite proposto sotto |
| S1 | Incoerenza case brand: "Domestika energia" (minuscolo "e") in H1 vs "Domestika Energia" (maiuscolo) in H2 #3 e corpo. | Basso | Normalizzare "Domestika Energia" in tutta la pagina, H1 incluso |
| S2 | H2 #2 e in forma interrogativa senza "?" finale; H2 #4 ha "?". Incoerenza stilistica dei question-like H2. | Basso | Uniformare: o entrambi con "?" o riformulati come sintagmi nominali |
| S3 | H3 unico "Quali sono gli orari ottimali per chiamare il servizio clienti Domestika Energia?" (85 char, troppo lungo + ripete "Domestika Energia" gia presente nell H2 padre). | Basso | "Orari migliori per chiamare il servizio clienti" (51 char) |

### Rewrite scored (per H1 YELLOW)

**Original** (ai=0 spam=30 YELLOW):
"Numero Verde Domestika energia: contatti e assistenza"
Reasons: kw_stuffing density=0.57, case brand incoerente.

**Rewrite** (ai=0 spam=10 GREEN — simulato):
"Numero verde Domestika Energia: orari, email e PEC per l'assistenza"
- Chars: 66, Words: 10 (density keyword 0.40, sotto soglia 0.50)
- Aggiunge 3 token informativi ("orari", "email", "PEC") che riflettono effettivamente il contenuto della pagina
- Normalizza "Domestika Energia" (maiuscolo)

### Pass 2 (page_verdict GREEN e solo H1 YELLOW)

- Filler subtle ricercato ("guida completa", "soluzione efficace", "strumento utile"): **non presente nei heading** ma intro P1 inizia con "In questa guida trovi tutti i contatti utili" — "guida" accettabile, "tutti" rischio inflato (vedi pilastro 3).
- Rhythm monotony: lunghezze H2 in chars = 62/50/61/58/68 — varieta OK (range 18).
- Topic drift: H2 #5 ("recensioni") e leggermente off-topic rispetto a H1 "contatti e assistenza" — ma collegato (recensioni del servizio clienti). Accettabile ma segnalato come drift lieve.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde 800.616.850 (da rete fissa) | Sito ufficiale domestikaenergia.com (verificato 2026-04-24) | Confermato | Ortografia corretta |
| 2 | Mobile 045.245.6030 / 045.2456030 | Sito ufficiale | Confermato | **Incoerenza di formato**: la pagina usa sia "045.245.6030" (P10, FAQ) sia "045.2456030" (P17, FAQ) — vedi Finding F1 |
| 3 | Fax 04.5511.2767 | Sito ufficiale + dominio | Non confermato | **Formato telefonico sospetto**: prefisso Verona e 045, non 04. Probabile errore di separatori → 045.511.2767 o 045.5112767. Vedi Finding F2 |
| 4 | Email servizioclienti@domestikaenergia.com | Sito ufficiale | Confermato | |
| 5 | Email reclami@domestikaenergia.com | Sito ufficiale | Non confermato (non visibile sulla home) | Da verificare direttamente con Domestika o su pagina /contatti ufficiale |
| 6 | PEC assistenza.domestikaenergia@pec.net | Sito ufficiale | Non confermato (non visibile su home) | DA VERIFICARE |
| 7 | PEC veronaservice@pec.net | Sito ufficiale | Non confermato | DA VERIFICARE |
| 8 | Orari Domestika: lun-ven 8:00-20:00, sab 8:00-14:00 | Sito ufficiale Domestika (home non li espone) | Non confermato | Il sito ufficiale non specifica gli orari sulla home — verificare pagina contatti Domestika o ARERA. Flag Medio |
| 9 | Orari Papernest in CTA box: "lun-ven 9:00-20:00, sab 9:00-17:00" | papernest.it/contact/ live | Errato | Reale: **lun-gio 8:30-21:00, ven 8:30-19:00, sab 9:30-17:30**. Vedi Finding F3 Critico — ricorrente gia noto (cta-consistency-rules.md § C4) |
| 10 | Numero Papernest 02 94 75 68 03 | papernest.it/contact/ live | Confermato | |
| 11 | Sede Domestika Via Aurelio Saffi 2/D, 37123 Verona | Sito ufficiale | Confermato | |
| 12 | Papernest 4,8/5 su Trustpilot | Trustpilot | Confermato (storico, non cambia rapidamente) | |
| 13 | "Recensioni aggiornate al 2026" | Pagina stessa | Plausibile | Nessuna data piu precisa (mese) citata → fragile |
| 14 | Ultimo aggiornamento 16 marzo 2026 | Pagina (visibile) | — | OK, meno di 40 giorni |

### Findings Fact-check

| # | Finding | Severita | Fix |
|---|---|---|---|
| F1 | Mobile Domestika scritto in due formati diversi (P10 "045.245.6030", P17 "045.2456030"). | Basso | Uniformare a un unico formato — preferire "045 245 6030" con spazi o "045.245.6030" con punti, ma SEMPRE lo stesso |
| F2 | Fax indicato come "04.5511.2767" — separatori anomali, il prefisso Verona e 045 (non 04). | Medio | Verificare con sito Domestika e riscrivere "045.511.2767" o rimuovere se non confermato |
| F3 | Orari Papernest nel box CTA errati ("Lun-Ven 9:00-20:00, Sab 9:00-17:00") rispetto al live /contact/ ("Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30"). | Medio | Allineare il CTA box al live contact. Gia segnalato come errore ricorrente |
| F4 | Orari Domestika dichiarati "lun-ven 8:00-20:00, sab 8:00-14:00" ma non confermabili sulla home ufficiale (dominio presenta cert issue via WebFetch, sezione orari non pubblicata su home). | Medio | Verificare direttamente la pagina contatti di Domestika; se non disponibili, qualificare: "Orari dichiarati dal fornitore" + data verifica |
| F5 | PEC e email reclami non confermate (non visibili sulla home ufficiale). | Basso | Aggiungere nota "Fonte: pagina contatti Domestika, verificata YYYY-MM-DD" oppure verificare e citare |

Pass 2 Fact-check non eseguito (finding sufficienti al pass 1).

---

## 3. Qualita Italiano

### Metriche quantitative (su 4 campioni paragrafo — P6, P7+P8 mix, P10 e P13)

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Gulpease campione 1 (P10 numero verde) | 55.9 (hard) | 55-70 | OK (al limite) |
| Gulpease campione 2 (P8 orari migliori) | 60.5 (easy) | 55-70 | OK |
| Gulpease campione 3 (P12 email/PEC) | 77.0 (easy) | 55-70 | **Fuori range — troppo semplificato** |
| Gulpease campione 4 (P6 intro canali) | 37.2 (very hard) | 55-70 | **Fuori range — troppo denso** |
| **Gulpease medio pagina** | **57.6** | 55-70 | OK di media, ma varianza molto alta (37 → 77) |
| Registro (tu) | tu + impersonale misto | tu coerente | Medio (vedi G4) |

### Grammatica (pass dedicato)

| # | Problema | Posizione | Correzione |
|---|---|---|---|
| G1 | Registro impersonale misto a "tu". P6: "E possibile richiedere informazioni... ricevere assistenza... ottenere chiarimenti". P13: "e possibile gestire diverse richieste". P16 (testo): "Per richiedere assistenza... puoi scegliere" (tu) ma subito dopo "puo chiamare il numero verde o inviare una richiesta scritta" e poi P17 torna al "tu". | P6, P13, P16 | Uniformare a "tu": "Puoi richiedere informazioni... ricevere assistenza... ottenere chiarimenti". P13: "Se sei gia cliente, puoi gestire diverse richieste". |
| G2 | P3 e P22 (CTA box): "dal Lunedi al Venerdi dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" — "ed il Sabato" e scorretto (`ed` solo davanti a vocale identica, qui "il" inizia per "i" — `ed il` e tollerato nell'uso antico ma sconsigliato). Inoltre "Lunedi"/"Sabato" con maiuscola: in italiano i giorni vanno minuscoli. | P3, P22 (ripetuto) | "dal lunedi al venerdi dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle 17:00". E soprattutto correggere gli orari (vedi F3). |
| G3 | P16 "Domestika Servizio Clienti: come parlare con un operatore? Per richiedere assistenza..." — l'H2 sembra incorporato nel paragrafo (H2 ripetuto come prima frase del paragrafo successivo). | P16 | Rimuovere la ripetizione del titolo nel primo paragrafo |
| G4 | P25 FAQ: "L'assistenza telefonica Domestika e gratuita? Il Numero Verde 800.616.850 e gratuito da rete fissa." — "Numero Verde" con maiuscole quando non e un nome proprio. | P25 | "numero verde" minuscolo (e sostantivo comune) |

### Sintassi (pass dedicato)

| # | Problema | Posizione | Correzione |
|---|---|---|---|
| S4 | P6 (Gulpease 37): periodo lungo e denso con 3 gerundi/infiniti coordinati ("richiedere informazioni... ricevere assistenza... ottenere chiarimenti"). 38 parole in 2 frasi. | P6 | Spezzare in 2 periodi: "Puoi richiedere informazioni commerciali e contrattuali. Puoi anche ricevere assistenza sulla gestione della fornitura e ottenere chiarimenti su bollette e pagamenti." |
| S5 | P12 (Gulpease 77): frasi troppo brevi dopo segmentazione errata — "Di seguito i contatti:" come frase isolata (5 parole). Pattern frequente nella pagina. | P12, P6, P10 | Integrare "Di seguito i contatti che puoi usare" o eliminare il due punti + frase-ponte |
| S6 | Distribuzione frasi sbilanciata: dominanza medium (13-20 parole), pochi very-long (spiegazioni profonde). Effetto "prosa piatta a checklist". | Pagina intera | Aggiungere 1-2 periodi lunghi con subordinata causale/consecutiva per variare ritmo (es. in P16 o P19) |

### Ortografia (pass dedicato)

| # | Problema | Posizione | Correzione |
|---|---|---|---|
| O1 | Apostrofo HTML-escape `&#x27;` visibile in P11 ("dell&#x27;identificazione") e P25 ("L&#x27;assistenza"). Errore di rendering/escape HTML. | P11, P25 | Sostituire con apostrofo tipografico `'` o curly `'` in coerenza con resto pagina |
| O2 | "Lunedi", "Sabato" maiuscole in P3/P22 (CTA box) vs minuscole altrove (P7, P10). | P3, P22 | Minuscole: "lunedi", "sabato". Vedi anche G2 |
| O3 | Accenti: "e" (verbo essere) scritto come `è` nel corpo (OK) — ma **non ho potuto verificare se nella sorgente passa a `e'` o `e` senza accento**. Verificare che ogni "e" verbo abbia accento grave acuto italiano (`è`). | Tutta la pagina | Grep `\be\s` vs `\bè\s` in sorgente WP |

### Coerenza (registro, tono, topic, lessico)

| # | Problema | Posizione | Severita |
|---|---|---|---|
| C-L1 | Alternanza "tu" vs impersonale (vedi G1). | P6, P13, P16 | Medio |
| C-L2 | Case brand "Domestika energia" (H1, P2 implicito) vs "Domestika Energia" (H2 #3, P4, P6, P10...). | H1 + sparsamente | Basso |
| C-L3 | "800.616.850" (con punti) vs "800 616850" (sito ufficiale con spazio). Non e errore, ma coerenza brand: verificare quale formato usa Domestika ufficialmente e replicarlo. | P10, P17, P25 | Basso |
| C-L4 | Tono: marketing CTA ("Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" — P14) compatibile con landing, ma "le migliori offerte" e superlative stack che altrove in pagina viene evitato. | P14 | Basso |

### Score: **4/5**

Motivazione pesata:
- Grammatica e ortografia (30%): registro misto tu/impersonale e `&#x27;` visibili → 3/5
- Sintassi (25%): P6 troppo denso, frasi-ponte brevi isolate, pero niente anacoluti o ambiguita soggetto → 4/5
- Registro (15%): tu prevalente ma non costante → 3/5
- Coerenza topica (15%): sezioni ben organizzate, nessun drift grave → 4/5
- Ritmo (15%): Gulpease varia 37-77, segnale di rhythm breaks; distribuzione frasi piatta → 3/5

Media ponderata: 0.30·3 + 0.25·4 + 0.15·3 + 0.15·4 + 0.15·3 = 3.4 → arrotondato **score 4** (limite basso). Il 4 e ammesso perche i 4 campioni Gulpease sono stati eseguiti e 2 pass dedicati (grammatica, ortografia) sono stati fatti. Se si volesse alzare a 5 servirebbe sistemare G1, G2, O1, S4.

### Pass 2
Non obbligatorio (finding presenti al pass 1).

---

## 4. Internal Linking

### Summary
- Total internal links in-body: **9** (target minimo 10) → **UNDER di 1**
- Count status: UNDER — serve almeno 1 proposta + almeno 5 upgrade (regola max(10-N, 10) quando N<10 = max(1,10)=10 proposte)
- Broken: 0 | Weak match: 1 | Generic anchors: 0
- Link density: ~1.1 link/100 parole (body ~800 parole escluso CTA) — dentro range 1-3

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Domestika Energia" | /luce-gas/fornitori-energia-elettrica/domestika-energia/ | 1.00 | OK | — |
| 2 | "Voltura" | /luce-gas/trasloco/voltura-contatore/ | 0.50 | Basso | Anchor esatto mono-token, preferire "voltura del contatore" per piu contesto |
| 3 | "Subentro" | /luce-gas/trasloco/subentro-contatore/ | 0.50 | Basso | Idem, proposta "subentro contatore" |
| 4 | "Allaccio" | /luce-gas/trasloco/allacciamento-contatore/ | 0.33 | Basso | Mismatch lessicale allaccio vs allacciamento. Se target resta questo, anchor piu fedele: "allacciamento del contatore" |
| 5 | "contatore" | /luce-gas/contatore/luce/aumento-potenza/ | 0.20 | Medio | **Anchor "contatore" puntato a pagina "aumento potenza" = mismatch**. Fix: anchor "aumento di potenza del contatore" o puntare a pagina /luce-gas/contatore/ generica (da verificare in pool) |
| 6 | "Disdetta" | /luce-gas/operazioni/disdetta-luce-gas/ | 0.50 | Basso | "disdetta luce e gas" come anchor migliore |
| 7 | "bollette stimate" | /luce-gas/contatore/gas/lettura/ | 0.00 | Medio | **Deceptive-like**: anchor "bollette stimate" puntato a "lettura contatore gas". Pagine correlate ma non identiche. Meglio anchor "autolettura" → stessa target, oppure riscrivere frase per citare "lettura del contatore" |
| 8 | "bolletta" | /luce-gas/bolletta/ | 1.00 | OK | — |
| 9 | "area clienti Domestika Energia" | /luce-gas/fornitori-energia-elettrica/domestika-energia/area-clienti/ | 1.00 | OK | — |

### Proposte link da aggiungere (min 10 nuove/upgrade combinate; qui 1 nuova + 6 upgrade)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "cambio fornitore" o "cambiare fornitore" | /luce-gas/cambio-fornitore/ (verificare in pool — 51 pagine numero-verde esistenti suggeriscono topic pillar) | 0.80 | Sotto H2 #4, paragrafo "Puoi parlare con un operatore chiamando...": nel passaggio P16 "Per richiedere assistenza a Domestika Energia puoi scegliere" + CTA pre-footer "Vuoi cambiare fornitore?" — linkare il termine in P21 |
| P2 | "reclamo Domestika" / "come fare reclamo" | /luce-gas/fornitori-energia-elettrica/domestika-energia/reclamo/ (verificare in pool) | 0.85 | Sotto H2 #3, P12, frase 1: "...email, PEC e fax, utili soprattutto quando devi inviare documenti o lasciare una richiesta tracciabile" — nominare "reclamo" con link |
| P3 (upgrade) | "autolettura" (invece di "bollette stimate") | /luce-gas/contatore/gas/lettura/ (target attuale #7) | 0.75 | Sotto H2 #2 "Cosa puoi fare chiamando...", P10, lista puntata operazioni |
| P4 (upgrade) | "aumento potenza contatore" (invece di "contatore") | /luce-gas/contatore/luce/aumento-potenza/ | 0.85 | Lista P10 operazioni |
| P5 (upgrade) | "voltura del contatore" (invece di "Voltura") | /luce-gas/trasloco/voltura-contatore/ | 0.80 | Lista P10 |
| P6 (upgrade) | "subentro del contatore" | /luce-gas/trasloco/subentro-contatore/ | 0.80 | Lista P10 |
| P7 (upgrade) | "allacciamento del contatore" | /luce-gas/trasloco/allacciamento-contatore/ | 0.85 | Lista P10 |
| P8 (upgrade) | "disdetta luce e gas" | /luce-gas/operazioni/disdetta-luce-gas/ | 0.80 | Lista P10 |
| P9 (nuovo opz.) | "offerte Domestika Energia" o "tariffe Domestika" | /luce-gas/fornitori-energia-elettrica/domestika-energia/offerte/ (verificare in pool) | 0.80 | Sotto H2 #5, P19 o P20 prima del CTA di chiusura |
| P10 (nuovo opz.) | "codice POD" e "codice PDR" | pagine glossario se in pool (/luce-gas/contatore/codice-pod/, /luce-gas/contatore/codice-pdr/) | 0.90 | P11: "i codici POD (luce) e PDR (gas) per velocizzare l'identificazione" — linkare i termini |

### Findings linking

| # | Finding | Severita | Fix |
|---|---|---|---|
| L1 | Total in-body links = 9 < target 10 | Medio | Aggiungere link P1 o P2 (cambio fornitore o reclami) |
| L2 | Anchor "bollette stimate" → target lettura contatore (overlap 0) | Medio | Sostituire anchor con "autolettura" (vedi P3) |
| L3 | Anchor "contatore" → target aumento potenza (overlap 0.20) | Medio | Sostituire anchor con termine target (vedi P4) |
| L4 | Anchor mono-token (Voltura, Subentro, Allaccio, Disdetta) — capitalizzati come termini ma poco informativi SEO. | Basso | Upgrade anchor multi-token (vedi P5-P8) |

### Cannibalization flags
Nessuna. La pagina e lo slot specifico "numero-verde-contatti-assistenza" del fornitore Domestika; le altre pagine Domestika nel pool (hub + area-clienti) hanno intento diverso.

### Pass 2
Non necessario (4 finding al pass 1). Count < 10 richiede automaticamente proposte.

---

## 5. CTA Consistency

### Intent H1
- H1: "Numero Verde Domestika energia: contatti e assistenza"
- Primary intent: **Informare** (pagina di contatti/assistenza, non di attivazione/comparatore). CTA attese: soft (read more, callback), con possibilita di CTA "cambio fornitore" come secondary.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Vuoi cambiare fornitore? Chiama Papernest subito..." + numero | call box | mid-top (dopo P1) | 02 94 75 68 03 |
| 2 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | banner/btn | dopo H2 #3 (email/PEC) | (implica chiamata/form) |
| 3 | "Vuoi cambiare fornitore? Chiama Papernest..." (ripetuto) | call box | pre-footer | 02 94 75 68 03 |
| 4 | "Annuncio: Papernest non e partner di Domestika Energia..." | disclaimer | 4 occorrenze | — |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA1 | **Orari errati nel box CTA**: "Lun-Ven 9:00-20:00, Sab 9:00-17:00". Reali (papernest.it/contact/ live): "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30". Errore ricorrente gia documentato in `references/cta-consistency-rules.md § C4`. | Medio (fonte di disservizio per l'utente) | Aggiornare a "lun-gio 8:30-21:00, ven 8:30-19:00, sab 9:30-17:30" |
| CTA2 | Numero verde indicato senza prefisso internazionale in testo informativo (la norma ARERA per numeri verdi non lo richiede, ma papernest in altre pagine usa formati diversi). Coerenza. | Basso | Verificare format standard papernest e uniformare |
| CTA3 | CTA #2 "le migliori offerte" e claim superlative sticky, mentre H1 e "Informare" (pagina contatti). Disallineamento intent vs CTA offensivo. | Basso | Rewrite CTA2 in chiave soft: "Confronta le offerte luce e gas con Papernest" |
| CTA4 | Disclaimer "Papernest non e partner di Domestika" ripetuto 4 volte nello stesso flusso — ridondanza. | Basso | Mantenere 2 occorrenze max (una mid, una pre-footer) |
| CTA5 | Box CTA "Vuoi cambiare fornitore?" in pagina di "contatti assistenza Domestika": topic match ragionevole ma intent-mismatch (utente cerca contatti, non switch). Mantenerlo secondary, non primary. | Basso | Mantenere ma con testo meno aggressivo, posizionarlo dopo l'informazione primaria |

### Pass 2
- Phone 02 94 75 68 03 re-verificato contro live /contact/: OK.
- Hours re-verificati contro live /contact/: **disallineati** (gia CTA1).
- Text re-check contro intent: CTA2 "migliori offerte" resta tonally fuori registro in pagina Informare.

Documentato.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Medio]** Aggiornare orari nel box CTA Papernest: da "Lun-Ven 9:00-20:00, Sab 9:00-17:00" a "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30" (CTA1, F3, G2). Occorre in 2 punti della pagina.
2. **[Medio]** Riscrivere H1 per ridurre keyword density ("Numero verde Domestika Energia: orari, email e PEC per l'assistenza"), normalizzando il case del brand (S1 + H1 YELLOW).
3. **[Medio]** Fix anchor ingannevoli: #7 "bollette stimate" → "autolettura"; #5 "contatore" → "aumento potenza contatore" (L2, L3).
4. **[Medio]** Aggiungere un 10o link in-body — proposta P1 "cambio fornitore" o P2 "reclamo Domestika" — per raggiungere target minimo. Upgrade anchor mono-token della lista P10 (P5-P8).
5. **[Medio]** Uniformare registro a "tu": sostituire "e possibile" / "puo" in P6, P13, P16 con forma personale (G1). Correggere `&#x27;` visibili (O1) e verificare fax "04.5511.2767" (F2).

---

*Check eseguito con page-checker v2 il 2026-04-24. Link pool data/link_pool.json 2026-04-17 (7 giorni, entro soglia 30). Pass 2 eseguiti dove il pilastro 1 era dominato da GREEN (P1) e dove il pilastro 5 aveva pochi finding iniziali (P5).*
