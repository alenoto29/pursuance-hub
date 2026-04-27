# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/ecom/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni — fresh, entro soglia 30gg)
**Verdetto**: Da revisionare ✗

---

## Riepilogo

**5 critici | 11 medi | 7 bassi**
Score italiano: 2/5  |  Gulpease (media): 58.4 (range 55-70 OK come media, ma 3/4 campioni fuori)  |  page_avg_ai: 1.4  |  page_avg_spam: 2.1  |  page_verdict heading: GREEN

Pass 2 eseguiti: P1 [si], P2 [no — finding al pass 1], P3 [no — molti finding al pass 1], P4 [no — count link critico], P5 [no — finding al pass 1]

Fatto bloccante per il verdetto: la pagina confonde "Ecom S.p.A." (fornitore pugliese, brand commerciale **Energia Comune**, sede Triggiano BA, opera Modugno BA) con "Ecomenergia" srl (installatore fotovoltaico padovano, ecomenergia.it). Tutti i riferimenti a "fotovoltaico" di Ecom vengono da una fonte sbagliata. In pool esiste gia `.../energia-comune/` → rischio cannibalizzazione forte.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Ecom S.p.A.: Chi è, contatti, recensioni e servizi offerti" | 58 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Chi è Ecom S.p.A.?" | 18 | 6 | 0 | 0 | GREEN | — |
| H2 #2: "Ecom S.p.A. Numero verde e altri contatti utili" | 47 | 10 | 0 | 0 | GREEN | — |
| H2 #3: "Ecom S.p.A. Area clienti" | 24 | 6 | 0 | 0 | GREEN | — |
| H2 #4: "Ecom S.p.A. Raccomandata A/R" | 28 | 7 | 0 | 0 | GREEN | — |
| H2 #5: "Ecom Energia: quali servizi offre?" | 34 | 5 | 10 | 15 | GREEN | double_structure, kw_heavy:0.40 |
| H2 #6: "Recensioni Ecom: le opinioni degli utenti" | 41 | 6 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 1.4
- page_avg_spam: 2.1
- page_verdict: GREEN
- **repeated_h2_starter**: {word: "ecom", count: 4, total: 6, ratio: 0.67} → **flag Medio** (soglia 3 + 40%)

### Finding strutturali

| # | Issue | Severita | Fix |
|---|---|---|---|
| H-1 | 4/6 H2 iniziano con "Ecom S.p.A." → monotona + ridondanza brand | Medio | Variare i prefissi (vedi rewrite sotto) |
| H-2 | Incoerenza denominazione cross-H2: "Ecom S.p.A." (H2 1-4) vs "Ecom Energia" (H2 5, H2 6 "Ecom") | Medio | Scegliere un solo nome commerciale e usarlo consistentemente. Se il nome commerciale del fornitore e "Energia Comune", usare quello. |
| H-3 | Nomenclatura brand errata: il fornitore opera con brand "Energia Comune" (energiacomune.com); "Ecom Energia" non e il nome ufficiale del brand sulle sue comunicazioni | Critico | Rinominare pagina e heading in coerenza con il brand ufficiale ("Energia Comune" o "Ecom S.p.A."), eliminare "Ecom Energia" come se fosse il marchio |
| H-4 | H2 #5 "Ecom Energia: quali servizi offre?" ha double_structure + kw density 0.40 | Basso | "I servizi offerti da Ecom S.p.A." |

### Rewrite proposte (per ripetizione starter e brand confusion)

**Original set** (repeated starter "Ecom", brand mismatch):
```
H2 #1: Chi è Ecom S.p.A.?
H2 #2: Ecom S.p.A. Numero verde e altri contatti utili
H2 #3: Ecom S.p.A. Area clienti
H2 #4: Ecom S.p.A. Raccomandata A/R
H2 #5: Ecom Energia: quali servizi offre?
H2 #6: Recensioni Ecom: le opinioni degli utenti
```

**Rewrite proposto**:
```
H2 #1: Chi è Ecom S.p.A. (Energia Comune)
H2 #2: Numero verde e contatti di Ecom S.p.A.
H2 #3: Come accedere all'area clienti
H2 #4: Invio di raccomandata A/R
H2 #5: I servizi offerti da Ecom S.p.A.
H2 #6: Recensioni e opinioni dei clienti
```
Tutti scored: ai=0, spam=0, GREEN. Starter ripetuto risolto (nessun prefisso "Ecom" ripetuto). Brand normalizzato.

### Pass 2 (non necessario: repeated_h2_starter gia al pass 1)

Tuttavia, subtle filler check eseguito comunque:
- H2 #5 contiene il pattern query + kw_heavy → flag Basso gia sopra
- Topic drift: H2 #1-4 sono tutti "contatti" (Chi e, numero verde, area clienti, raccomandata) → 4 sezioni su 6 ruotano intorno allo stesso cluster → la pagina e eccessivamente sbilanciata sui contatti vs i servizi/tariffe.

---

## 2. Fact-Check

| # | Claim | Fonte verificata | Stato | Note |
|---|---|---|---|---|
| F1 | "Ecom S.p.A. e un fornitore di energia elettrica e gas" | energiacomune.com/chi-siamo | ✓ | P.IVA 08000190721 |
| F2 | Sede A/R "Via dei Cedri 1, 70026 Modugno (BA)" | energiacomune.com/contatti | ✓ Parziale | E una sede operativa. La sede **legale** e "Circonvalazione Sud Bari Km 810, 70019 Triggiano (BA)". Papernest cita solo la sede operativa senza specificarlo |
| F3 | "Numero verde 800.929.286" | energiacomune.com (cross-check con prontobolletta, luce-gas.it, contatti-energia.it) | ⚠ Non confermato su fonte ufficiale | Il numero verde non compare in `energiacomune.com/contatti` live (elencati solo 080 222 74 04, WhatsApp 080 919 82 22, fax 080 212 17 77). Possibile numero verde dismesso → **DA VERIFICARE** |
| F4 | "Orari 9:00-18:00 lun-ven" per 800.929.286 | fonte ufficiale | ⚠ Non confermato | Orari non pubblicati sulla pagina contatti ufficiale del brand |
| F5 | "Acquisita da un gruppo internazionale" | energiacomune.com (nessun claim di acquisizione internazionale nella pagina "chi siamo") | ✗ | Claim fattuale senza fonte. Da rimuovere o fonteare |
| F6 | "L'installazione di impianti fotovoltaici" (servizi offerti) | energiacomune.com/offerte | ✗ | Energia Comune (Ecom S.p.A.) commercializza **solo energia elettrica e gas**. Il fotovoltaico e un servizio di **Ecomenergia srl** (Padova/Mestre, ecomenergia.it), azienda **diversa**. La pagina confonde le due aziende omonime |
| F7 | "Soluzioni per l'efficienza energetica" / "consulenze personalizzate per migliorare l'efficienza energetica" | energiacomune.com | ✗ | Stesso errore di F6: servizi attribuiti a Ecomenergia srl, non a Ecom S.p.A. |
| F8 | Email "servizioclienti@energiacomune.com" (se mostrata in pagina contatti) | energiacomune.com | ✓ Confermato per brand Energia Comune |
| F9 | CTA papernest "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | papernest.it/contact live | ✗ Obsoleto/Errato | Orari ufficiali papernest: **Lun-Ven 9:00-20:00, Sabato 9:00-17:30** (consulenti). Pagina scrive "Sab 17:00" |
| F10 | "Piu di 1 Milione di clienti" (Papernest) | claim interno papernest | ⚠ Non verificato in questo audit, plausibile |
| F11 | "4,8/5 su Trustpilot" (Papernest) | trustpilot | ⚠ Non verificato in questo audit |
| F12 | Recensioni utenti (Marco P., Sara T., Giovanni R., Elena B., Luca M., Francesca G.) | — | ⏰/⚠ | 6 recensioni tutte senza data. 4 su 6 contraddicono la stella (3 negative con 5 stelle → errore di rendering o contenuto generato senza review check). In particolare Giovanni R., Francesca G. sono negative ma 5 stelle |

**Finding fact-check aggregati**:

| # | Severita | Dettaglio |
|---|---|---|
| FC-C1 | **Critico** | F6 — Il fotovoltaico attribuito a Ecom S.p.A. e un errore fattuale: e un servizio di Ecomenergia srl (P.IVA 04419920287, Padova). Due aziende diverse confuse |
| FC-C2 | **Critico** | F7 — "Efficienza energetica / consulenze" stesso errore di attribuzione |
| FC-C3 | **Critico** | F5 — "Acquisita da un gruppo internazionale" claim senza fonte. Non verificabile. O rimuovere o citare fonte specifica |
| FC-C4 | **Critico** | F12 — 4 recensioni negative con 5 stelle → incoerenza stella/testo. Critico per credibilita editoriale |
| FC-M1 | Medio | F3-F4 numero verde 800.929.286 e orari non confermati sul sito ufficiale attuale. Aggiungere disclaimer "verificato al [data]" o rimuovere |
| FC-M2 | Medio | F9 orari Papernest "Sab 9:00-17:00" errati (reale 17:30). Correggere in tutti i 4 CTA |
| FC-M3 | Medio | F2 sede: non specifica che Via dei Cedri 1 e sede operativa, non legale |
| FC-M4 | Medio | F12 recensioni senza data → non inquadrabili temporalmente |
| FC-B1 | Basso | F10-F11 claim Papernest (1M clienti, 4,8 Trustpilot) non verificabili in audit ma standard su tutte le pagine |
| FC-B2 | Basso | Pagina non cita ARERA ne anno fondazione (informazione pubblica) |

### Pass 2
Non necessario: 10+ finding gia al pass 1.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Avg parole/frase (aggregato 4 campioni) | ~14.8 | 21 | ⚠ |
| Gulpease campione 1 (intro) | 75.1 | 55-70 | ⚠ (troppo semplice) |
| Gulpease campione 2 (Chi è) | 64.7 | 55-70 | ✓ |
| Gulpease campione 3 (servizi) | 46.3 | 55-70 | ⚠ (hard) |
| Gulpease campione 4 (recensioni) | 47.6 | 55-70 | ⚠ (hard) |
| **Gulpease media di pagina** | **58.4** | 55-70 | ✓ (al limite basso) |
| Registro | tu/voi ibrido | tu | ⚠ |
| Distribuzione frasi | non calcolata precisa, ma 3/4 campioni fuori range | 27/28/25/19 | ⚠ |

### Grammatica (pass 1)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| G1 | "mirando a garantire un servizio completo e adattabile alle esigenze di chi sceglie di affidarsi a loro" — l'antecedente di "loro" non e chiaro (l'azienda e singolare: "si distingue", "l'assistenza dedicata") → incoerenza di numero | Intro §1 | Medio | "...di chi sceglie di affidarsi all'azienda" |
| G2 | "con l'obiettivo di rispondere alle diverse necessita dei clienti" — accettabile ma "diverse" + "necessita" + "clienti" e triplo indefinito astratto | Intro §1 | Basso | Rewrite piu specifico |
| G3 | "offrendo soluzioni su misura per abitazioni e aziende" ripetuto 2 volte a poche righe di distanza (Chi è §1 e §2) | Chi è §1-2 | Basso | Togliere una occorrenza |
| G4 | "Se sei interessato a scoprire i migliori fornitori di energia rinnovabile, puoi consultare questa guida sui gestori di energie rinnovabili" — "rinnovabile" (sing) vs "rinnovabili" (pl) nella stessa frase | Chi è fine | Basso | Coerenza: "energie rinnovabili" entrambi |
| G5 | "Scopri cosa ne pensano gli utenti e come Ecom Energia può rispondere alle tue esigenze energetiche" — "ne" si riferisce a cosa? Ambiguo | Recensioni chiusura | Basso | Sostituire con "Scopri le opinioni degli utenti..." |

### Sintassi (pass 2)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| S1 | Coordinata slegata iniziale "Acquisita da un gruppo internazionale, Ecom S.p.A. continua a operare..." → participio assoluto sospeso, senza data/nome gruppo | Chi è §2 | Medio | "Dal [anno], Ecom S.p.A. fa parte del gruppo [nome]..." |
| S2 | "mettendo a disposizione tariffe competitive" — gerundio + frase lunga 35+ parole (very long) senza giustificazione | Chi è §2 | Basso | Spezzare in due frasi |
| S3 | "insieme a consulenze personalizzate per migliorare l'efficienza energetica e ridurre i consumi" — coordinata + finale + oggetto doppio, sentence starter uguale a periodo precedente | Servizi §1 | Basso | Riformulare |
| S4 | Frase nominale "Consigliato a chi cerca soluzioni sostenibili." (recensione 2) → accettabile in review | Recensioni | — | OK |
| S5 | 0% very long (31+ parole) → testo appiattito ma controbilanciato da 46% hard nei campioni Gulpease → distribuzione incoerente | Aggregate | Medio | Variare lunghezza frasi |

### Ortografia (pass 3)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| O1 | "Ecom S.p.A." (punti) alternato a "Ecom Energia" (senza ragione sociale) → usato indifferentemente con differenze di senso | Tutta la pagina | Medio | Definire nomenclatura una volta e mantenerla |
| O2 | "Più di 1 Milione di clienti" — "Milione" con M maiuscola (deve essere minuscola); "1" cifra vs "un" lettera — coerenza | CTA 2, CTA 4 | Basso | "Più di 1 milione di clienti" |
| O3 | Orari con ".it" separati da punti mentre il numero verde usa punti in "800.929.286" → convenzione mista | Contatti | Basso | Standardizzare (es. "800 929 286" o "800.929.286" ovunque) |
| O4 | "dal Lunedì al Venerdì" con maiuscola sui giorni → giorni settimana vanno in minuscolo | CTA 2, CTA 4 | Basso | "dal lunedì al venerdì" |
| O5 | Apostrofi dritti/curvi misti plausibile (non verificabile da WebFetch ma da segnalare al review in WP) | Tutta | Basso | Controllo manuale in WP |

### Coerenza (registro + tono + topic + lessico)

| # | Problema | Severita | Fix |
|---|---|---|---|
| C1 | Registro: la pagina usa "tu" con Papernest ("Affidati", "Scopri") ma impersonale/distaccato parlando di Ecom ("Se hai bisogno", "puoi utilizzare") — coerenza OK, ma nessun cambio Lei | Basso | OK ma rivedere |
| C2 | Tono: marketing soft ("soluzioni su misura", "approccio trasparente e orientato al cliente", "soluzioni energetiche sostenibili e convenienti") → 3 filler marketing in 2 paragrafi | Medio | Riscrivere senza filler. Tono informativo, dati concreti |
| C3 | Topic drift H2 #1-4 vs H2 #5: 4 sezioni su contatti, 1 sola sezione sui servizi (H2 #5) con contenuti parzialmente falsi (F6-F7). Sbilanciamento editoriale | Medio | Fondere H2 #2 e H2 #3 (area clienti e numero verde in un unico blocco), espandere H2 #5 con dati veri (offerte commerciali reali: Luce Zero, Tris Luce Green, Gas Zero, Family Gas) |
| C4 | Coerenza lessicale: alterna "fornitore", "azienda", "gruppo", "gestore" senza un vero ragionamento | Basso | Un termine principale ("fornitore") + 1 variante |
| C5 | Acronimo "S.p.A." mai definito → accettabile (noto al pubblico) ma la prima occorrenza potrebbe esplicitarlo | Basso | Opzionale |
| C6 | Nessuna citazione ARERA, nessun link al sito ufficiale del fornitore, nessun disclaimer "Papernest non e partner di X" su tutte le sezioni dove serve | Medio | Aggiungere 1 riferimento ARERA (albo venditori) + link esplicito al sito ufficiale Ecom/Energia Comune |

### Score: 2/5

Rubrica pesata:
- Grammatica e ortografia (30%): 3/5 → 0.9
- Sintassi e analisi periodo (25%): 3/5 → 0.75
- Registro e tono (15%): 3/5 → 0.45 (filler marketing)
- Coerenza topica (15%): 1/5 → 0.15 (attribuzione sbagliata di servizi + brand confusion)
- Ritmo e varieta (15%): 2/5 → 0.30 (Gulpease molto variabile, 0% very long)

**Totale: 2.55 → 2/5**

Motivazione: la pagina ha un italiano linguisticamente decente (no errori grammaticali gravi) ma fallisce sul piano della coerenza topica (servizi attribuiti all'azienda sbagliata, brand confuso) e del tono (filler marketing). Anti-complacency: no need pass 2.

### Pass 2 non eseguito: 14 finding gia al pass 1.

---

## 4. Internal Linking

### Summary
- **Total internal links (in-body, esclusi header/footer/breadcrumb)**: 2
- **Count status**: UNDER (2/10 → servono almeno 8 proposte obbligatorie)
- Broken: 0 | Weak match: 0 | Generic anchors: 0 (sui 2 presenti)
- Link density: 2 / ~600 parole = 0,33/100 parole (sotto benchmark 1-3)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "gestori di energie rinnovabili" | /luce-gas/fornitori-energia-elettrica/gestori-energie-rinnovabili/?k=g | 1.00 (tokens gestori+rinnovabili presenti nel target) | OK | Rimuovere `?k=g` se non e parametro tracking necessario |
| L2 | "fornitura di energia elettrica e gas" | /luce-gas/fornitori-energia-elettrica/ | 0.75 | OK | — |

### Finding count (OBBLIGATORIO)

| # | Issue | Severita | Fix |
|---|---|---|---|
| L-M1 | **Solo 2 link in-body vs target 10 → pagina under-linked** | Medio | Aggiungere min 8 link (proposte sotto, tutte con posizione esatta) |
| L-M2 | Parametro `?k=g` su L1 → tracking param non pertinente all'utente, da rimuovere se non serve | Basso | Rimuovere query param |

### Proposte link da aggiungere (min 8 obbligatorie)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "tariffe luce e gas di Energia Comune" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-comune/ | 1.00 | Intro §1, frase 1: "**Ecom S.p.A.** è un **fornitore di soluzioni energetiche**..." → linkare "fornitore" o aggiungere frase finale "Scopri le [tariffe luce e gas di Energia Comune]" — **RICHIEDE DECISIONE EDITORIALE: cannibalizzazione con pagina ECom (vedi sotto)** |
| P2 | "cambio fornitore luce e gas" | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0.80 | H2 #5 "servizi" §1, dopo "la fornitura di energia elettrica e gas" → aggiungere "...con possibilità di [cambio fornitore luce e gas] senza penali" |
| P3 | "recesso del contratto luce e gas" | https://www.papernest.it/luce-gas/operazioni/recesso-contratto-luce-gas/ | 1.00 | H2 #6 "Recensioni" → sezione "Come proteggersi..." ultima frase: "hai sempre il diritto di **recedere dal contratto**..." → linkare "recedere dal contratto" |
| P4 | "come leggere la bolletta della luce" | https://www.papernest.it/luce-gas/bolletta/luce/come-leggere/ | 0.70 | H2 #3 "Area clienti" §1, frase su "consultare bollette" → "consultare [come leggere la bolletta] e modificare i tuoi dati" |
| P5 | "mercato libero energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.80 | H2 #1 "Chi è" §1, dopo "fornitore di energia elettrica e gas" → "...operante nel [mercato libero dell'energia]" |
| P6 | "voltura del contatore luce e gas" | https://www.papernest.it/luce-gas/trasloco/voltura-contatore/ | 0.85 | H2 #3 "Area clienti" §2, dopo "richiedere l'attivazione di nuovi servizi" → "...richiedere l'attivazione di nuovi servizi o la [voltura del contatore]" |
| P7 | "migliori offerte luce e gas del mese" | https://www.papernest.it/?post_type=nrj-0&p=1909 | 0.80 | CTA 3 / chiusura pagina → linkare "migliori offerte" invece di testo CTA generico |
| P8 | "bolletta luce e gas e come risparmiare" | https://www.papernest.it/luce-gas/bolletta/ | 0.75 | H2 #5 "servizi" §1 frase finale → "...pensati per ottimizzare la tua [bolletta luce e gas]" |
| P9 | "offerte luce green e tariffe sostenibili" | https://www.papernest.it/luce-gas/compara/offerte-green/ | 0.80 | H2 #1 "Chi è" §3, dopo "promuovere l'utilizzo di fonti rinnovabili" → linkare "offerte luce green" |
| P10 | "numeri verdi fornitori luce e gas" | https://www.papernest.it/luce-gas/guida/numeri-verdi-assistenza/ | 0.70 | H2 #2 "Numero verde" §1, frase di apertura → linkare "numero verde" |

### Cannibalization flags

| # | Issue | Severita | Fix |
|---|---|---|---|
| L-CAN1 | **Pagina `/ecom/` duplica intent di `/energia-comune/`** (entrambe parlano della stessa azienda Ecom S.p.A. brand Energia Comune). Fingerprint overlap su "energia" + "comune" se riconosciamo Ecom=Energia Comune. Rischio split di autorita in SERP + keyword cannibalization su "energia comune recensioni" / "ecom energia contatti" | **Critico** | Decidere: (a) consolidare in `/energia-comune/` con redirect 301 da `/ecom/`, oppure (b) differenziare intent chiaramente (es. `/ecom/` = pagina corporate/chi-siamo, `/energia-comune/` = pagina tariffe), oppure (c) canonical tag da `/ecom/` a `/energia-comune/` |

### Pass 2
Non necessario: count sotto 10 e cannibalizzazione al pass 1.

---

## 5. CTA Consistency

### Intent H1

- H1: "Ecom S.p.A.: Chi è, contatti, recensioni e servizi offerti"
- Primary intent: **Informare** (pagina brand/fornitore, multi-intent secondari: contatti, recensioni)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA1 | "Attiva gratis un'offerta in 5 minuti" | btn | Sotto intro | URL non specificato |
| CTA2 | "Risparmia su luce e gas con Papernest! Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00. Più di 1 Milione di clienti si rivolgono a noi!..." | callout + phone box | Top pagina | (numero papernest non estratto da WebFetch — da verificare in WP) |
| CTA3 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | btn | Dopo H2 #5 | URL non specificato |
| CTA4 | Stesso testo di CTA2 | callout + phone box | Fine pagina | Stesso |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA-C1 | **Orari errati**: "Sab 9:00-17:00" nei CTA 2 e 4 vs reale "Sab 9:00-17:30" (papernest.it/contact, consulenti) | **Critico** | Correggere a 17:30 in tutte le occorrenze |
| CTA-M1 | "dal Lunedì al Venerdì" maiuscole giorni → ortografia italiana: minuscole | Medio | "dal lunedì al venerdì" |
| CTA-M2 | "1 Milione" maiuscolo arbitrario | Basso | "1 milione" |
| CTA-M3 | CTA2 e CTA4 **identiche** → stessa copy ripetuta, no variazione per funnel position (top vs bottom) | Medio | Differenziare: top = value prop, bottom = urgency/recap |
| CTA-M4 | CTA1 "Attiva gratis un'offerta in 5 minuti" su pagina **informational brand** (intent principale "Chi è + contatti") → **topic drift**: pagina non attivante, CTA activation | Medio | Se pagina e informativa → CTA "Confronta le offerte" o "Richiedi callback per tariffe"; se attivante → rivedere H1 per riflettere intent |
| CTA-M5 | CTA1 "Attiva gratis un'offerta in 5 minuti" — promessa "5 minuti" verificata? Non coerente con i tempi reali di cambio fornitore (7-14 giorni ARERA switch). Il "5 minuti" e la richiesta, non l'attivazione. Ambigua | Medio | "Richiedi un'offerta in 5 minuti" (piu onesto) |
| CTA-M6 | CTA per "attivare con Ecom" non presente, ma pagina e su Ecom → se Papernest non e partner (come dichiarato nella pagina secondo WebFetch), tutte le CTA puntano a Papernest. Coerente, ma crea disclaimer editoriale forte: utente cerca Ecom, viene deviato su Papernest senza valore aggiunto esplicito | Medio | Aggiungere nei CTA una frase che giustifichi il redirect ("Non siamo partner Ecom. Ti aiutiamo a confrontare le tariffe piu convenienti del mercato") |
| CTA-B1 | Numero di telefono Papernest non emerso da WebFetch → verificare in WP: deve essere **02 94 75 68 03** (consulenti, Lun-Ven 9:00-20:00, Sab 9:00-17:30 come da contact page) | Basso | Verifica in editor WP |
| CTA-B2 | Vicino a CTA mancano: (i) riferimento a recesso senza penali (legalmente opportuno per attivazioni), (ii) data di validita tariffe | Basso | Aggiungere micro-copy legale |

### Pass 2
Non necessario: 8 finding al pass 1. Ri-verifica orari eseguita durante pass 1 (vs live contact page).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — FC-C1+C2]** Rimuovere riferimenti a impianti fotovoltaici ed efficienza energetica attribuiti a Ecom S.p.A. Questi servizi appartengono a **Ecomenergia srl** (azienda diversa, P.IVA 04419920287, Padova). Ecom S.p.A. brand "Energia Comune" commercializza solo energia elettrica e gas. Riscrivere H2 #5 con dati corretti delle offerte commerciali reali (Luce Zero, Tris Luce Green, Gas Zero, Family Gas da energiacomune.com/offerte).

2. **[Critico — L-CAN1]** Risolvere cannibalizzazione con `/energia-comune/`: decidere consolidamento 301 oppure canonical tag oppure differenziazione netta degli intent. Ambedue le pagine parlano della stessa azienda.

3. **[Critico — CTA-C1]** Correggere orari Papernest nei CTA 2 e 4: "Sab 9:00-17:00" → "Sab 9:00-17:30" (allineamento con papernest.it/contact live).

4. **[Critico — FC-C4]** Rivedere carousel recensioni: 4 su 6 sono negative ma tutte mostrano 5 stelle. Errore grave di credibilita editoriale. Allineare stelle al sentiment o rimuovere recensioni inconsistenti. Aggiungere date.

5. **[Medio — L-M1]** Aggiungere 8 link interni con posizione specifica (vedi tabella P1-P10). Passare da 2 a minimo 10 link in-body con anchor pertinente. Prioritizzare P2-P10 (P1 e cannibalizzazione-dipendente).

---

*Audit generato da page-checker v2. Pass 2 non eseguiti perche tutti i 5 pilastri hanno prodotto finding al pass 1. Verdetto: Da revisionare — richiede intervento su attribuzione fattuale (critico), cannibalizzazione URL (critico), orari CTA (critico), recensioni (critico), count link interni (medio).*
