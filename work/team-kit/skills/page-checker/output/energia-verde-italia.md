# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-verde-italia/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni, entro 30gg - OK)
**Verdetto**: Fix necessari (tendente a Da revisionare per 2 critici)

---

## Riepilogo

2 critici | 9 medi | 5 bassi
Score italiano: 3/5 | Gulpease medio: 51.5 (OUT OF RANGE) | page_avg_ai: 0.7 | page_avg_spam: 17.1
Pass 2 eseguiti: P1 no, P2 no, P3 no, P4 no, P5 no (ogni pilastro ha prodotto >=1 finding al pass 1)

---

## 1. Heading Quality (AI/Spam)

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: Energia Verde Italia: Recensioni, Tariffe, Area Clienti e Contatti | 66 | 9 | 0 | 15 | GREEN | title_case_excess |
| H2#1 Recensioni Energia Verde: le opinioni dei clienti del fornitore | 63 | 9 | 0 | 0 | GREEN | - |
| H2#2 Tariffe Energia Verde Italia: offerte luce e gas | 48 | 8 | 0 | 15 | GREEN | kw_heavy 0.38 |
| H2#3 Contatti Energia Verde: Numero Verde e altri Contatti | 53 | 8 | 0 | 30 | YELLOW | kw_heavy + title_case_excess + "Verde"x2 "Contatti"x2 |
| H2#4 Area Clienti Energia Verde Italia: come fare il Login e utilizzare l'App | 72 | 13 | 0 | 0 | GREEN | - |
| H2#5 Come esercitare il ripensamento con Energia Verde Italia | 56 | 8 | 5 | 15 | GREEN | query_like_start, kw_heavy |
| H2#6 Autolettura Gas Energia Verde Italia | 36 | 5 | 0 | 45 | YELLOW | kw_stuffing 0.60 + title_case_excess |

Aggregates: page_avg_ai 0.7 | page_avg_spam 17.1 | page_verdict GREEN | repeated_h2_starter null.

### Rewrites

- H2#3 original (ai=0 spam=30 YELLOW): "Contatti Energia Verde: Numero Verde e altri Contatti" -> rewrite (ai=0 spam=15 GREEN): "Contatti e numero verde di Energia Verde Italia" (dedup "Contatti", sentence case).
- H2#6 original (ai=0 spam=45 YELLOW): "Autolettura Gas Energia Verde Italia" -> rewrite (ai=5 spam=0 GREEN): "Come inviare l'autolettura del gas a Energia Verde Italia" (density scende a ~23%).

### Altri finding
- H1 title case su "Recensioni, Tariffe, Area Clienti e Contatti" -> sentence case (Basso).
- "Energia Verde" in 6 H2 su 6 -> repetition soft (Basso).
- H3 "Power Digital Fissa"/"Gas Digital Fissa": OK se nomi commerciali ufficiali (Basso, da verificare).

Pass 2: non eseguito (2 YELLOW + 1 finding H1 al pass 1).

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "Fonti 100% rinnovabili" | energiaverdeitalia.it (non fetchato: WebFetch bloccato) | ? | DA VERIFICARE con Garanzie d'Origine GSE |
| 2 | Power Digital Fissa 0,15 EUR/kWh + 9 EUR/mese | energiaverdeitalia.it (non fetchato) | ? | DA VERIFICARE + manca data validita = Medio |
| 3 | Gas Digital Fissa 0,52 EUR/Smc + 9 EUR/mese | energiaverdeitalia.it (non fetchato) | ? | DA VERIFICARE + manca data validita = Medio |
| 4 | Stima luce 40,50 EUR/mese su 270 kWh | Calcolo 270*0,15 + 9 = 49,50 | ERRATO | Dato numerico sbagliato. CRITICO |
| 5 | Stima gas 41,60 EUR/mese su 80 Smc | Calcolo 80*0,52 + 9 = 50,60 | ERRATO | Stessa omissione canone. Parte dello stesso CRITICO |
| 6 | Trustpilot EVI 3,4/5 su 4.000+ recensioni | Trustpilot (non fetchato) | ? | DA VERIFICARE live |
| 7 | Papernest 4,8/5 Trustpilot + "1 Milione clienti" | Auto-claim | ? | Verificare numeri correnti |
| 8 | Numero EVI 02 99 94 99 50, orari 10-18 Lun-Ven | Sito EVI (non fetchato) | ? | DA VERIFICARE |
| 9 | WhatsApp EVI +39 347 39 57 665 | Sito EVI (non fetchato) | ? | DA VERIFICARE |
| 10 | Attivazione 7-10 giorni lavorativi | ARERA standard | OK | Range realistico |
| 11 | 40 giorni LAVORATIVI per reclamo | ARERA Del. 413/2016 TIQV | ERRATO | ARERA fissa 40 giorni SOLARI. CRITICO |
| 12 | Ripensamento 14 giorni dalla firma | Cod. Consumo art. 52 + ARERA | OK | Corretto |
| 13 | 4 persone = 270 kWh/mese | ARERA cliente tipo = 2700 kWh/anno (~225/mese) | ? | Plausibile ma citare fonte |
| 14 | Box CTA "Sab 9:00-17:00" | papernest.it/contact/ live 24/4/2026: Sab 9:00-17:30 (consulenza), Sab 9:30-17:30 (customer service) | ERRATO | Medio |
| 15 | PUN luce / PSV gas | Terminologia GME/ARERA | OK | Corretto |

Pass 2 non eseguito: pass 1 ha prodotto 2 critici + 3 medi + 8 DA VERIFICARE.

---

## 3. Qualita Italiano

### Gulpease (5 campioni)

| # | Campione | Gulpease | Avg sent len | Verdetto |
|---|---|---|---|---|
| 1 | Intro H1 | 55.7 | 21.0 | OK (al limite) |
| 2 | Recensioni par 1 | 56.5 | 12.0 | OK |
| 3 | Tariffe par 1 | 47.8 | 25.0 | OUT OF TARGET |
| 4 | Contatti par 1 | 48.7 | 21.7 | OUT OF TARGET |
| 5 | FAQ | 48.6 | 18.7 | OUT OF TARGET |

Media 51.5 (target 55-70) -> fuori range, Medio.

### Metriche

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease medio | 51.5 | 55-70 | NO |
| Avg word length | ~5.4 | 4.5-5.2 | sopra |
| Avg sent len (camp 3-5) | 18-25 | 15-22 | limite |
| Registro | tu | tu | OK |
| Tono | informativo | informativo-pratico | OK |

### Grammatica
- G1 "contattare il LORO servizio clienti" -> EVI e singolare; usare "del fornitore". Basso.
- G2 "In quanto tempo il fornitore deve rispondere a un reclamo" -> attacco pesante; "Entro quanti giorni il fornitore deve rispondere?". Basso.

### Sintassi
- S1 Periodo 29 parole con 2 incisi: "Dal sito del fornitore risultano disponibili sia offerte a prezzo fisso (con prezzo della materia energia bloccato) sia offerte a prezzo variabile indicizzate (PUN per la luce e PSV per il gas)." Medio. Spezzare in 2 frasi.
- S2 Lista lunga 23 parole "inclusi numeri telefonici, email, chat WhatsApp e l'accesso all'Area Clienti online". Basso. Due punti + bullet.
- S3 FAQ con 3 attacchi simili (boilerplate leggero). Basso.

### Ortografia
Nessun errore nei campioni. "100% rinnovabili", "4.000 recensioni", "0,15 EUR/kWh", "0,52 EUR/Smc" formati IT corretti.

### Coerenza
- C1 "Ti chiamiamo Noi" (maiuscolo) -> noi. Basso.
- C2 Alternanza "tariffe"/"offerte"/"tariffe digitali" = sinonym cycling soft. Basso.
- C3 Orari box CTA incoerenti con contact page. Medio (vedi pilastro 5).

### Score 3/5
Rubrica pesata:
- Grammatica/ortografia 30% -> 4/5 = 1.20
- Sintassi 25% -> 3/5 = 0.75
- Registro 15% -> 4/5 = 0.60
- Coerenza 15% -> 3/5 = 0.45
- Ritmo/varieta 15% -> 2/5 (Gulpease fuori range) = 0.30
Totale 3.30 -> 3/5.

Pass 2 non eseguito: score < 4.

---

## 4. Internal Linking

### Summary
- Total internal in-body links: 2
- Count status: UNDER (2/10). Cap minimo proposte max(10-2, 10) = 10. Proposte 9.
- Broken 0 | Weak 0 | Generic anchors 0.
- Link density ~0.2/100 parole (sotto target 1-3).

### Per-link

| # | Anchor | Target | Match | Verdict |
|---|---|---|---|---|
| 1 | prezzo fisso | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | ~0.60 | OK |
| 2 | contestazione di una bolletta | /luce-gas/bolletta/gas/contestazione/ | ~0.75 | OK |

### Proposte da aggiungere

| # | Anchor suggerito | Target URL | Match | Posizione |
|---|---|---|---|---|
| 1 | diritto di ripensamento | /luce-gas/operazioni/diritto-ripensamento/ | 0.85 | H2 "Come esercitare il ripensamento" par 1 frase 1 |
| 2 | opera nel mercato libero | /luce-gas/mercato-energetico/mercato-libero/ | 0.75 | H2 "Tariffe" par 1 frase 1 |
| 3 | fornitori di energia rinnovabile | /luce-gas/fornitori-energia-elettrica/gestori-energie-rinnovabili/ | 0.80 | Intro H1 frase 1 su "fonti 100% rinnovabili" |
| 4 | cambio fornitore | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0.90 | H2 "Come esercitare il ripensamento" par 2 |
| 5 | prezzo variabile indicizzato | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | 0.70 | H2 "Tariffe" par 1 frase 2 (anchor diverso) |
| 6 | bolletta gas | /luce-gas/bolletta/gas/ | 0.70 | H2 "Autolettura" par 1 frase 2 su "bolletta piu precisa" |
| 7 | prima attivazione luce e gas | /luce-gas/trasloco/attivazione-contatore/ | 0.65 | FAQ #1 risposta, anchor "attivazione della fornitura" |
| 8 | elenco fornitori luce e gas | /luce-gas/fornitori-energia-elettrica/ | 0.85 | Intro H1 con nuova frase: "EVI figura tra i fornitori di energia elettrica attivi in Italia" |
| 9 | contestare una bolletta (seconda istanza opzionale) | /luce-gas/bolletta/gas/contestazione/ | 0.75 | FAQ #2 risposta |

### Cannibalization
Nessuna. EVI pagina unica nel pool. Pillar "gestori-energie-rinnovabili" / "fornitori-energia-elettrica" sono generici, non competono.

Pass 2 non eseguito: count < 10 genera Medio fisso + proposte.

---

## 5. CTA Consistency

### Intent H1
Informare (guida fornitore) + secondary Compare (CTA switch Papernest).

### Inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | Chiama senza impegno | call header | Top/sticky | Numero papernest non estratto - DA VERIFICARE |
| 2 | Trova l'offerta ideale per te con Papernest | btn | Dopo tariffe + prima FAQ (2 istanze) | Callback/modulo |
| 3 | Ti chiamiamo Noi | form | Tabella contatti EVI | energiaverdeitalia.it |
| 4 | Servizio senza costo aggiuntivo | callout orari | Accanto CTA papernest | Lun-Ven 9-20, Sab 9-17 |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | Orari CTA "Sab 9:00-17:00" vs live contact page "Sab 9:00-17:30" consulenza / "Sab 9:30-17:30" customer service | Medio | Allineare a 17:30 e chiarire quale canale |
| C2 | "Ti chiamiamo Noi" (maiuscolo) | Basso | "Ti chiamiamo noi" |
| C3 | CTA "Trova l'offerta ideale per te" senza topic (luce/gas) | Basso | "Confronta le offerte luce e gas con Papernest" |
| C4 | Numero papernest header non verificato - deve essere 02 94 75 68 03 (consulenza) | Medio | Re-check live |
| C5 | Numero EVI 02 99 94 99 50 + WhatsApp non verificati | Medio | DA VERIFICARE su energiaverdeitalia.it |
| C6 | Prezzi 0,15 EUR/kWh e 0,52 EUR/Smc senza data validita (C7 compliance) | Medio | Aggiungere "Prezzi validi a [mese anno], aggiornati periodicamente" |

Verdict CTA: Minor drift.

Pass 2 non eseguito: 4 medi + 2 bassi al pass 1.

---

## Fix Prioritari (top 5 cross-pilastro)

1. [Critico] Stime mensili sbagliate - luce 40,50 EUR/mese -> 49,50 EUR (270*0,15 + 9); gas 41,60 EUR/mese -> 50,60 EUR (80*0,52 + 9). Sembra mancare il canone nella stima.
2. [Critico] "40 giorni lavorativi" per reclamo - ARERA Del. 413/2016 dice 40 giorni SOLARI. FAQ #2.
3. [Medio] Internal linking 2/10 - aggiungere 8 link con posizioni esatte (vedi § 4).
4. [Medio] Gulpease 51.5 fuori range - semplificare S1 (Tariffe par 1 frase 2) e S2 (Contatti par 1 frase 2).
5. [Medio] Orari CTA + claim non verificati - Sab 17:00 -> 17:30; verificare live prezzi EVI, numeri EVI, WhatsApp, Trustpilot rating, numero papernest header, 1M clienti, 4,8/5; aggiungere data validita prezzi.

---

## Note operative

- Fetch live bloccati: energiaverdeitalia.it e Trustpilot non fetchabili in questa sessione (WebFetch permesso negato). Claim con ? vanno verificati manualmente prima della pubblicazione.
- Contact page live: fetchata OK. Fonte orari: https://www.papernest.it/contact/.
- Link pool: 2026-04-17 (7 giorni, entro 30gg).
- Anti-complacency: page_verdict GREEN a livello heading ma pass 1 ha prodotto 16 finding reali (2 critici, 9 medi, 5 bassi) sui 5 pilastri. Pass 2 non richiesto: ogni pilastro ha prodotto >=1 finding al pass 1.
