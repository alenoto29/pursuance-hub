# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (7 giorni, OK)
**Verdetto**: Fix necessari

---

## Riepilogo

1 critico | 7 medi | 6 bassi

- Score italiano: 3,5/5
- Gulpease medio (4 campioni): 54,9 (target 55-70, borderline OUT)
- page_avg_ai: 2,1 | page_avg_spam: 4,3 | page_verdict: GREEN
- Pass 2 eseguiti: P1 si | P2 si | P3 si | P4 si | P5 si

---

## 1. Heading Quality (AI/Spam Scoring)

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: Tutti i numeri di telefono di Eni Plenitude da cellulare e da fisso | 67 | 13 | 0 | 0 | GREEN | - |
| H2#1: I numeri verde di Eni Plenitude per assistenza sulla fornitura | 62 | 10 | 0 | 0 | GREEN | - |
| H2#2: Come parlare con un operatore del servizio clienti? | 51 | 8 | 5 | 0 | GREEN | query_like_start |
| H2#3: Quando conviene chiamare il centralino per trovare subito un operatore disponibile? | 83 | 11 | 5 | 15 | GREEN | query_like_start, too_long |
| H2#4: Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude? | 90 | 15 | 0 | 15 | GREEN | too_long |
| H2#5: Come difendersi dalle truffe telefoniche con Eni Plenitude | 58 | 8 | 5 | 0 | GREEN | query_like_start |
| H2#6: Gli altri contatti: PEC, area clienti, app | 42 | 7 | 0 | 0 | GREEN | - |

Aggregates: page_avg_ai 2,1 | page_avg_spam 4,3 | page_verdict GREEN | repeated_h2_starter null (2 "Come" su 6 = 33%, sotto 40%).

### Pass 2 (tutti GREEN al pass 1, obbligatorio)

- **F1.1 [Basso]** H2#1 contiene errore grammaticale: "I numeri verde" va "I numeri verdi" (dettaglio par.3).
- **F1.2 [Basso]** H2#3 (83ch) e H2#4 (90ch) oltre 80 chars. GREEN ma margine minimo.
- **F1.3 [Basso]** 4 H2 su 6 iniziano con interrogativo diretto. Non viola repeated_starter ma genera monotonia.

### Rewrite proposte

H2#1 (errore grammaticale):
- Original: "I numeri verde di Eni Plenitude per assistenza sulla fornitura"
- Rewrite: "I numeri verdi di Eni Plenitude per l'assistenza sulla fornitura"

H2#3 (83ch):
- Original: "Quando conviene chiamare il centralino per trovare subito un operatore disponibile?"
- Rewrite (70ch): "Quando chiamare il centralino per trovare subito un operatore libero"

H2#4 (90ch):
- Original: "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?"
- Rewrite (62ch): "C'e un numero Eni Plenitude per segnalare guasti o anomalie?"

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | 800.900.700 (numero verde fisso) | WebSearch + Eni | Confermato | |
| 2 | 02.444.141 (mobile) | WebSearch | Confermato | |
| 3 | +39 02.444.141 (estero) | Coerente | Confermato | |
| 4 | 800.689.829 (antifrode) | WebSearch | Plausibile | citato su fonti multiple |
| 5 | 800.900.400 (Imprese fisso) | WebSearch | Confermato | lun-ven 9:00-18:00 |
| 6 | 02.444.130 (Imprese mobile/estero) | - | Non confermato | DA VERIFICARE sul sito ufficiale Eni |
| 7 | Orari commerciale lun-sab 8:00-20:00 esclusi festivi | WebSearch | Confermato | |
| 8 | Autolettura tutti i giorni 6:00-24:00 | Standard Eni | Confermato | |
| 9 | 803.500 esempio E-Distribuzione guasti | Conoscenza settore | Confermato | possibile confusione gas/luce per utente |
| 10 | Tabella disponibilita 9:00-20:00 vs narrativa 8:00 | Incoerenza interna | Incoerente | ufficiale 8:00-20:00 |
| 11 | CTA Papernest "Sab 9:00-17:00" | papernest.it/contact | Errato | reale Consulenti Sab 9:00-17:30 |
| 12 | Sede legale "Via Giovanni Lorenzini 4, 20139 Milano" | Verificare | Non coerente | sede Plenitude storica e Piazza Vanoni 1, San Donato Milanese |
| 13 | Casella Postale 71 - 20068 Peschiera Borromeo (MI) | Standard Eni | Confermato | |
| 14 | Rating "4,8/5 Trustpilot" senza data | - | Da datare | |

### Finding

- **F2.1 [Critico]** Claim 12: sede legale indicata non corrisponde alla sede Plenitude ufficiale storica. Verificare su registro imprese prima di pubblicare.
- **F2.2 [Medio]** Claim 11: CTA Papernest "Sab 9:00-17:00" vs reale 17:30. Fix su ogni occorrenza.
- **F2.3 [Medio]** Claim 6: 02.444.130 non riscontrato su fonti ufficiali, verificare o rimuovere.
- **F2.4 [Basso]** Claim 10: incoerenza narrativa vs tabella orari, uniformare a 8:00-20:00.
- **F2.5 [Basso]** Claim 14: rating Trustpilot senza data ne numero recensioni.

### Pass 2

Ricerca citazioni obsolete, unita misura errate, claim tautologici: nessun finding aggiuntivo.

---

## 3. Qualita Italiano

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease medio 4 campioni | 54,9 | 55-70 | borderline OUT |
| Gulpease intro | 50,1 | 55-70 | OUT hard |
| Gulpease centralino | 47,4 | 55-70 | OUT hard |
| Gulpease truffe | 57,4 | 55-70 | OK |
| Gulpease guasto | 64,6 | 55-70 | OK |
| Avg sent len intro | 27 parole | 15-22 | lungo |
| Avg sent len centralino | 28 parole | 15-22 | lungo |
| Registro | tu | tu | OK |

### Grammatica

- **F3.1 [Medio]** H2#1: "I numeri verde" -> "I numeri verdi". Concordanza agg-sost plurale.
- **F3.2 [Basso]** "Numero verde per assistenza sulle truffe telefoniche" -> preferire "Numero verde antifrode".
- **F3.3 [Basso]** Articoli davanti a numeri: "l'800.900.700" + "lo 02.444.141" nella stessa frase = inconsistenza.

### Sintassi

- **F3.4 [Medio]** Paragrafo intro sotto H1: 40+ parole con 3 subordinate. Impatto diretto su Gulpease 50,1. Spezzare in 2 frasi.
- **F3.5 [Basso]** "i consulenti risultano solitamente piu liberi": burocratese fuori tono. Sostituire con "sono di solito piu liberi".
- **F3.6 [Basso]** "il sabato si rivela spesso l'opzione piu comoda": perifrasi. Meglio "il sabato e di solito il giorno piu tranquillo".

### Ortografia

- **F3.7 [Basso]** "priorita d'attesa in coda": "d'attesa" pleonastico.
- Accenti / apostrofi / maiuscole: OK in generale.
- **F3.8 [Basso]** "Servizio Clienti" alterna maiuscolo/minuscolo, uniformare.

### Coerenza

- Registro "tu" mantenuto: OK.
- **F3.9 [Medio]** H2#5 (truffe) tangenziale vs intent "numero verde", occupa circa 25% del corpo. Valutare cannibalizzazione light con cluster truffe-Eni se esiste.
- **F3.10 [Basso]** "!" in "non perdere la priorita d'attesa in coda!" = enfasi in testo informativo, rimuovere.

### Score complessivo: 3,5/5

Rubrica pesata: Grammatica & ortografia (30%) 3/5 | Sintassi & periodo (25%) 3/5 | Registro & tono (15%) 4/5 | Coerenza topica (15%) 4/5 | Ritmo & varieta (15%) 3,5/5.

### Pass 2

Campione extra da "Gli altri contatti": 24 parole, Gulpease stimato ~55, nella norma. Pass punteggiatura: 1 "!" da rimuovere (F3.10). Pass tono: 1 slittamento burocratico (F3.5).

---

## 4. Internal Linking

Total in-body links: 6 (target >= 10) -> UNDER. Broken 0, weak match 0, generic 0. Density ~0,6/100 parole (target 1-3) -> under.

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | voltura a Eni Plenitude | /eni-plenitude/voltura/ | 1,00 | OK | - |
| 2 | servizio per l'autolettura | /eni-plenitude/autolettura/ | 0,67 | OK | - |
| 3 | richiedere la rateizzazione | /eni-plenitude/bolletta/rateizzazione/ | 1,00 | OK | - |
| 4 | area clienti | /eni-plenitude/area-clienti/ | 1,00 | OK | - |
| 5 | E-Distribuzione | /distributori/e-distribuzione/numero-verde-contatti-assistenza/ | 0,80 | OK | - |
| 6 | stato delle tue fatture | /eni-plenitude/bolletta/ | 0,60 | OK borderline | Upgrade anchor a "bolletta Eni Plenitude" |

### Finding

- **F4.1 [Medio FISSO]** 6/10 in-body links, sotto target. Obbligo proporre link con posizione esatta.
- **F4.2 [Basso]** Anchor #6 "stato delle tue fatture" match 0,60, sostituire con "bolletta Eni Plenitude".

### Proposte link da aggiungere (6 proposte, min richiesto 4)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | offerte di Eni Plenitude | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/ | 0,85 | Sotto H2#1, dopo tabella contatti: "Se vuoi confrontare prima di chiamare, consulta le offerte di Eni Plenitude." |
| P2 | bolletta Eni Plenitude | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/bolletta/ | 1,00 | Sotto H3 "Esiste un numero specifico per la voltura?": "il tuo numero cliente che trovi in alto a destra sulla bolletta Eni Plenitude." |
| P3 | cambiare fornitore | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0,80 | Sotto H2#5, paragrafo 1: "scuse come la scadenza del contratto o finti rincari per spingerti a cambiare fornitore". |
| P4 | diritto di ripensamento | https://www.papernest.it/luce-gas/operazioni/recesso-contratto-luce-gas/ | 0,85 | Sotto H2#5, ultimo paragrafo: "puoi sempre esercitare il diritto di ripensamento o disconoscere il contratto". |
| P5 | codice POD | https://www.papernest.it/luce-gas/contatore/luce/pod/ | 1,00 | Sotto H3 "Come riconoscere e segnalare una truffa": "farsi dettare i dati della tua bolletta (come i codici POD/PDR)". |
| P6 | Eni Plenitude (pillar) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/ | 1,00 | Sotto H1, paragrafo intro, prima occorrenza "Eni Plenitude" -> link pillar fornitore per topical authority. |

### Cannibalization flags

Light flag: pagina condivide token (eni, plenitude, assistenza) con pillar /eni-plenitude/. Rischio basso (intent diverso: FAQ numeri vs overview). Monitorare in Ahrefs.

### Pass 2

Soglia missed-opportunity abbassata a 0,50: P3-P5 gia inclusi con match >= 0,70. Upgrade a 0,50 non produrrebbe proposte di valore (link troppo laterali). Documentato.

---

## 5. CTA Consistency

- H1: "Tutti i numeri di telefono di Eni Plenitude da cellulare e da fisso"
- Primary intent: Informare (assistenza); secondario: Attivare (CTA Papernest)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | Chiama senza impegno + Attiva gratis un'offerta in 5 minuti | call+btn | top | 02 94 75 68 03 (atteso) |
| 2 | Chiama Papernest e attiva la migliore offerta luce e gas per te... | banner | mid | - |
| 3 | Quiz "Simula la tua bolletta - 2 min" | widget | mid | - |
| 4 | Phone box "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | call | ripetuto | numero Papernest |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| F5.1 | Intent mismatch: H1 informativo ma CTA principale spinge attivazione senza bridge editoriale | Medio | Aggiungere soft-CTA informativo (Scopri le offerte Eni Plenitude) prima del CTA attivazione |
| F5.2 | Orari Sab 9:00-17:00 errati vs live 17:30 | Medio | Aggiornare a Sab 9:00-17:30 ovunque |
| F5.3 | CTA "la migliore offerta luce e gas" = superlativo generico | Basso | Togliere "migliore", usare "un'offerta luce e gas su misura" |
| F5.4 | Friction: "Attiva in 5 minuti" vs paragrafi su tempi Eni (coda, pratica) | Basso | Chiarire che i 5 min valgono per callback Papernest |
| F5.5 | Rating "4,8/5 Trustpilot" senza data ne numero recensioni | Basso | Aggiungere "su N recensioni - aggiornato aprile 2026" |

Verdict CTA: Minor drift.

### Pass 2

Re-check phone vs live: numero Papernest reale 02 94 75 68 03 (verificato su papernest.it/contact). Verificare che tutti i CTA lo riportino. Orari Sab: ufficiale 17:30, pagina dice 17:00 -> fix F5.2.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico] F2.1** Verificare/correggere sede legale Eni Plenitude: "Via Giovanni Lorenzini 4, 20139 Milano" non corrispondente alla sede storica Plenitude (Piazza Vanoni 1, San Donato Milanese). Check registro imprese prima di pubblicare.
2. **[Medio] F5.2 + F2.2** Aggiornare tutti i CTA Papernest: "Sab 9:00-17:00" -> "Sab 9:00-17:30" (live contact page).
3. **[Medio] F4.1** Portare link in-body da 6 a >= 10 usando P1-P6 con posizione gia specificata (H2/paragrafo/frase).
4. **[Medio] F3.1 + F3.4** Fix H2#1 ("numeri verdi") + riscrivere paragrafo intro sotto H1 spezzando la frase di 40 parole in 2 (impatto Gulpease 50,1 verso >= 55).
5. **[Medio] F2.3 + F2.5 + F5.1** Verificare/rimuovere 02.444.130; uniformare orari commerciale Eni a "lun-sab 8:00-20:00 esclusi festivi" (tabella + narrativa); inserire soft-CTA informativo prima del CTA attivazione per colmare salto di intent.

---

*Report generato da page-checker v2, 2026-04-24*
