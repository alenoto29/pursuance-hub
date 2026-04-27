# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/enel-x/contatti/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (7 giorni, OK < 30)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 7 medi | 5 bassi**

Score italiano: **3.5/5**  |  Gulpease medio: **51.2** (OUT of 55-70)  |  page_avg_ai: **3.8**  |  page_avg_spam: **0.0**

Pass 2 eseguiti: P1 si, P2 si, P3 no, P4 no, P5 si

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Numero verde Enel X e contatti utili: assistenza clienti e supporto" | 67 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Enel X: tutti i contatti utili in un unico posto" | 48 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "Quando c'è un guasto chi chiamare: Enel, Enel X o E-Distribuzione?" | 66 | 13 | 15 | 0 | GREEN | query_like_start, double_structure |
| H2 #3: "Valutazione Enel contro altri fornitori" | 39 | 5 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 3.8
- page_avg_spam: 0.0
- page_verdict: GREEN
- repeated_h2_starter: null

### H3 hierarchy
- H3 #1-4 sotto H2 #1 (OK)
- H3 #5 "Enel X Recharge: cosa sapere" sotto H2 #2 (OK ma topic drift: H2 parla di guasti, H3 introduce l'App Recharge — **finding Medio, topic drift H2/H3**, vedi § 3)
- H3 #6 "Altre pagine che potrebbero interessarti" non sotto H2 esplicito (fine pagina, sidebar-like)

### Structural findings
- **[Medio]** H2 #2 → H3 #5 topic drift: H2 promette "chi chiamare in caso di guasto" ma H3 "Enel X Recharge: cosa sapere" introduce app di ricarica veicoli, non guasti. Fix: spostare H3 Recharge come H2 dedicato ("App Enel X Recharge: cos'è e come usarla") oppure creare H2 intermedio "Servizi digitali Enel X Recharge".
- **[Basso]** H2 #3 "Valutazione Enel contro altri fornitori": il blocco sotto è una lista auto-generata di confronti Enel vs X (Edison, Hera, Estra, ecc.). Titolo generico, non comunica valore. Fix wording: "Enel a confronto: come si posiziona rispetto ai principali fornitori".

### Rewrite proposte

**Nessuna H2 YELLOW/RED** — nessun rewrite obbligatorio. Però H2 #2 con `ai_score=15` ha 2 segnali subtle (query_like + double_structure): rewrite consigliato non obbligatorio.

**Original** (ai=15 spam=0 GREEN borderline):
"Quando c'è un guasto chi chiamare: Enel, Enel X o E-Distribuzione?"

**Rewrite** (ai=0 spam=0 GREEN):
"Guasti: competenze di Enel, Enel X ed E-Distribuzione a confronto"
Changes: rimosso query-like starter "Quando" + double structure "?:"; mantiene le 3 entità.

### Pass 2 — filler subtle / monotony / topic drift

Eseguito perche page_verdict = GREEN con ai medio 3.8.
- **Filler subtle**: "in un unico posto" (H2 #1) è filler SEO leggero. Non blocca GREEN ma è basso.
- **Rhythm monotony**: H2 lunghezze 48/66/39 char → variazione sana, OK
- **Topic drift H1/H2**: H1 promette "Enel X contatti", H2 #3 "Valutazione Enel" scivola sul brand genitore Enel (non Enel X). **Finding Medio drift cross-heading** (vedi § 3).

---

## 2. Fact-Check

| # | Claim | Fonte verificabile | Stato | Note |
|---|---|---|---|---|
| 1 | "Enel X è la divisione del Gruppo Enel specializzata in efficienza energetica e mobilità sostenibile" | enel.it, corporate.enelx.com | ⏰ Obsoleto | Dal 2024-2025 Enel X è stata integrata/assorbita in Enel e Enel X Way. I domini `enelx.com` e `enelxway.com` redirigono a `enel.it`. La pagina presenta "Enel X" come entità autonoma, ma il brand è in dismissione/fusione. Aggiornare con disclaimer. |
| 2 | Numero verde **800.900.129** "Per la casa" | enel.it | ⚠ Non confermato | Il numero casa ufficiale Enel Energia attualmente pubblicato è **800 900 860** (clienti domestici). `800.900.129` non è riscontrabile su enel.it/supporto/contatti (pagina 404). DA VERIFICARE urgentemente. |
| 3 | Numero verde **800.069.850** "Mobilità elettrica" | enel.it mobilità | ⚠ Non confermato | Enel per Enel X Way pubblica **800 069 419** (Lun-Dom 9-22) per servizi integrati. Il numero in pagina potrebbe essere storico Enel X Way. DA VERIFICARE. |
| 4 | Numero verde **800.901.050** "Imprese e PA / Per le città" | enel.it business | ⚠ Non confermato | Numero non riscontrato su fonti ufficiali attuali. DA VERIFICARE. |
| 5 | Numero verde **800.904.545** "Per i condomini" | enel.it | ⚠ Non confermato | Non riscontrato. DA VERIFICARE. |
| 6 | Orari "Lunedì-Venerdì 08:00-20:00" su 3 numeri | enel.it | ⚠ Non confermato | Enel Energia oggi pubblica orari L-D 8-22 per clienti domestici. Orari in pagina potrebbero essere obsoleti. |
| 7 | "Mobilità elettrica 24 ore su 24" su 800.069.850 | enel.it mobilità | ⚠ Non confermato | Pagina enel.it mobilità indica L-D 9-22. 24/7 non trova riscontro pubblico. DA VERIFICARE. |
| 8 | Email `sole.segnalazioni@enel.com` per reclami PA | enel.com | ⚠ Non confermato | Email plausibile ma non verificabile pubblicamente. DA VERIFICARE (il dominio @enel.com esiste). |
| 9 | Email `direzionecustomercare-enelx@enel.com` | — | ⚠ Non confermato | Non riscontrabile in fonti pubbliche. DA VERIFICARE. |
| 10 | Email `enelxway.italy.support@enel.com` | — | ⚠ Non confermato | Non riscontrabile. DA VERIFICARE. |
| 11 | "Papernest non è partner di Enel" (disclaimer) | papernest policy | ✓ Confermato | Disclaimer legale corretto e presente 2 volte. |
| 12 | Orari Papernest CTA: "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il **Sabato dalle 9:00 alle 17:00**" | https://www.papernest.it/contact/ | ✗ **Errato** | Live contact: "sabato dalle 9:00 alle 17:**30**". Differenza di 30 minuti. **Critico**. |
| 13 | Numero Papernest **02 94 75 68 03** | https://www.papernest.it/contact/ | ✓ Confermato | Matcha live contact page. |
| 14 | "4,8/5 su Trustpilot" Papernest | trustpilot.com/review/papernest.it | ⚠ Non confermato | Senza data di rilevazione = claim datato. Aggiungere data snapshot (es. "4,8/5 su Trustpilot, aprile 2026"). |
| 15 | "Ultima modifica il 14 aprile 2026 alle ore 12:18" | — | ✓ Confermato | Marca di data recente, coerente. |

### Pass 2 non necessario — 2 errati/obsoleti + 8 non confermati al pass 1.

**Sintesi fact-check**:
- 2 Critici: orari Papernest sbagliati (sab 17:00 vs 17:30 live); Claim strutturale "Enel X come entità autonoma" obsoleto post-integrazione in Enel/Enel X Way.
- 1 Medio: claim Trustpilot senza data.
- 8 "DA VERIFICARE": i numeri verdi e gli orari citati non trovano riscontro immediato su fonti ufficiali (i domini enelx.com ed enelxway.com redirigono oggi a enel.it). Richiesta verifica con fonte interna Papernest (ufficio contenuti) + uno snapshot enel.it/supporto.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Word count articolo | 1.125 | 800-1.500 | ✓ |
| Gulpease medio (3 campioni) | 51.2 | 55-70 | ⚠ OUT |
| Gulpease campione intro | 70.2 | 55-70 | ⚠ (sopra, troppo semplice) |
| Gulpease campione H2 #1 | 45.0 | 55-70 | ⚠ (hard) |
| Gulpease campione guasti | 38.5 | 55-70 | ⚠ (very hard) |
| Registro | tu misto a impersonale | tu | ⚠ |
| Tono | informativo, qualche filler | informativo-pratico | ⚠ |

### Grammatica (pass dedicato)

- **[Basso]** "L' App Enel X Recharge" — spazio dopo l'apostrofo (errore tipografico). Fix: "L'App".
- **[Basso]** "l'indirizzo email sole.segnalazioni@enel.com , utili per inviare reclami" — concordanza numero: "indirizzo email" è singolare, "utili" è plurale. Fix: "utile per inviare" oppure riformulare "il numero verde e l'email, utili per..." (soggetto plurale).
- **[Basso]** "online puoi trovare i numeri aggiornati" — frase vaga, soggetto implicito ("il servizio clienti è disponibile tramite linee dedicate (online puoi trovare...)"). Riformulare.

### Sintassi (pass dedicato)

- **[Medio]** H2 #1 apertura: "Enel X, società del gruppo Enel, è specializzata in energie rinnovabili, installazione di impianti fotovoltaici e infrastrutture per la mobilità elettrica, come le colonnine di ricarica per auto elettriche." — 35 parole, 6 virgole, lettura faticosa. Fix: spezzare in 2 frasi.
- **[Medio]** "Identificare il responsabile corretto in caso di malfunzionamento è fondamentale per risolvere il problema rapidamente ed evitare attese inutili al telefono. **È quindi essenziale distinguere** le competenze amministrative dei fornitori dagli interventi tecnici gestiti da E-Distribuzione." — 2 frasi da 19 e 18 parole ma Gulpease 38.5 (very hard) per densità lessicale ("malfunzionamento", "competenze amministrative", "interventi tecnici"). Semplificare vocabolario.
- **[Basso]** Connettore "È quindi essenziale" e "è fondamentale" nello stesso paragrafo = raddoppio di intensificatori. Rimuovere uno.

### Ortografia (pass dedicato)

- **[Basso]** Apostrofi "L' App" (spazio in più), "nell'ecosistema" OK, "l'ambito" OK. Solo 1 occorrenza errata.
- **[Basso]** Uso di "è" (accento grave) corretto in tutto il testo visibile.
- **[Basso]** "Lunedì–Venerdì" usa en-dash (–) in tabella orari — coerenza tipografica OK con "08:00–20:00"; nel corpo invece "Lunedì al Venerdì" (preposizione). Uniformare: en-dash ovunque oppure preposizione ovunque. Basso.

### Coerenza (registro + tono + topic + lessico)

- **[Medio]** Registro misto **tu** ("puoi contattare", "ti consigliamo", "se preferisci") con **impersonale** ("è possibile parlare", "si rivolgono a noi", "è importante sapere"). Uniformare a "tu".
- **[Medio]** Topic drift nella H2 #2 "Quando c'è un guasto": l'H3 "Enel X Recharge: cosa sapere" parla di App ricarica veicoli elettrici, non di guasti. Spostare la sezione Recharge fuori da H2 guasti.
- **[Medio]** Topic drift H1 vs H2 #3: H1 parla di **Enel X**, H2 #3 "Valutazione Enel contro altri fornitori" e il blocco sotto confronta Enel (non Enel X) con Edison/Hera/Estra/Acea/Iren/Dolomiti/A2A/Sorgenia/Eni. Il contenuto è fuori scope della pagina "contatti Enel X". Fix: rimuovere blocco oppure restringere a "Enel X a confronto nel fotovoltaico / mobilità".
- **[Basso]** Lessico: "Numero Verde" (maiuscolo in tabella) e "numero verde" (minuscolo nel corpo). Uniformare.
- **[Basso]** "area clienti Enel" vs "Area Clienti" (maiuscolo/minuscolo) — scegliere una forma.

### Score: 3.5/5

Motivazione pesata:
- Grammatica e ortografia (30%): 4/5 — solo errori bassi
- Sintassi (25%): 3/5 — 2 frasi lunghe + Gulpease 38.5 su sezione guasti
- Registro (15%): 3/5 — misto tu/impersonale
- Coerenza topica (15%): 2/5 — **topic drift cross-sezione grave** (H2 #2+H3 #5, H2 #3)
- Ritmo (15%): 4/5 — varietà accettabile ma Gulpease sbilanciato

Score pesato: 0.30·4 + 0.25·3 + 0.15·3 + 0.15·2 + 0.15·4 = 3.30 → arrotondato 3.5 considerando che i fondamentali grammaticali reggono.

### Pass 2 non necessario (score 3.5, non ≥ 4). 3 campioni Gulpease già analizzati.

---

## 4. Internal Linking

### Summary
- Total internal links in-body: **16**
- Count status: **OK ≥ 10**
- Broken (target not in pool): **0** verificati
- Generic/weak anchors: **3** ("Leggi l'articolo" × 3, Basso-Medio)
- Link density: 16 / 1.125 parole = **1,4 link per 100 parole** → target 1-3 ✓
- Unique targets: 13/16 (Enel linkato 2 volte → ridondanza lieve)

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Enel" | /fornitori-energia-elettrica/enel/ | 1.0 | OK | — |
| 2 | "area clienti Enel" | /enel/numero-verde-contatti-assistenza/ | 0.33 | Weak | Anchor promette "area clienti" ma target è pagina contatti. Fix anchor: "contatti e numero verde Enel" |
| 3 | "E-Distribuzione" | /distributori/e-distribuzione/numero-verde-contatti-assistenza/ | 0.33 | Weak | Anchor generico, target è pagina contatti specifica. Fix: "contatti E-Distribuzione" |
| 4 | "fasce orarie più convenienti" | /enel/fasce-orarie/ | 0.75 | OK | — |
| 5 | "Enel 79 VS Edison 78 Enel vs Edison →" | /compara/enel-o-edison/ | 0.80 | OK | Anchor auto-generato dal modulo comparazione; accettabile |
| 6 | "Enel 79 VS Hera 58 Enel vs Hera →" | /compara/enel-o-hera/ | 0.80 | OK | Idem — ma topic drift (vedi § 3) |
| 7 | "Enel 79 VS Estra 69 ..." | /compara/enel-o-estra/ | 0.80 | OK | Topic drift |
| 8 | "Enel 79 VS Acea 65 ..." | /compara/enel-o-acea/ | 0.80 | OK | Topic drift |
| 9 | "Enel 79 VS Iren 69 ..." | /compara/enel-o-iren/ | 0.80 | OK | Topic drift |
| 10 | "Enel 79 VS Dolomiti 73 ..." | /compara/enel-o-dolomiti/ | 0.80 | OK | Topic drift |
| 11 | "Enel 79 VS A2A 70 ..." | /compara/enel-o-a2a/ | 0.80 | OK | Topic drift |
| 12 | "Enel 79 VS Sorgenia 56 ..." | /compara/enel-o-sorgenia/ | 0.80 | OK | Topic drift |
| 13 | "Eni Plenitude 71 VS Enel 79 ..." | /compara/eni-o-enel/ | 0.80 | OK | Topic drift |
| 14 | "Leggi l'articolo" (→ /enel/numero-verde-contatti-assistenza/) | /enel/numero-verde-contatti-assistenza/ | 0.0 | **Medio** | Anchor generico. Fix: "Numero Verde Enel: tutti i contatti e assistenza" (matcha titolo target) |
| 15 | "Leggi l'articolo" (→ /enel/portale-produttori/) | /enel/portale-produttori/ | 0.0 | **Medio** | Fix: "Portale Produttori Enel" |
| 16 | "Leggi l'articolo" (→ /enel/pec/) | /enel/pec/ | 0.0 | **Medio** | Fix: "PEC Enel: come e quando usarla" |

### Proposte missed opportunity (upgrade anchor quality + copertura topic Enel X)

Count già >= 10: **5 upgrade consigliati** (minimo skill).

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "fasce orarie Enel F1, F2, F3" | /luce-gas/fornitori-energia-elettrica/enel/fasce-orarie/ | 1.0 | H3 "Enel X Recharge: cosa sapere", ultimo bullet "programmare sessioni in base alle fasce orarie più convenienti". *(Già linkato al § 4, anchor migliorabile)* |
| 2 | "contatti PEC Enel" | /luce-gas/fornitori-energia-elettrica/enel/pec/ | 1.0 | H2 #1 "Contattare Enel X via email", primo paragrafo, ultima frase — aggiungere: "Per comunicazioni formali con valore legale, puoi usare anche i [contatti PEC Enel]." |
| 3 | "guasti e mancanza di corrente" | /luce-gas/fornitori-energia-elettrica/enel/guasti/ | 1.0 | H2 #2 "Quando c'è un guasto", paragrafo 1, prima frase — sostituire "caso di malfunzionamento" con link a pagina guasti Enel dedicata |
| 4 | "come contestare una bolletta" | /luce-gas/bolletta/gas/contestazione/ | 0.75 | H2 #1 paragrafo intro, frase "utili per inviare reclami o segnalazioni" — linkare "reclami" a guida contestazione |
| 5 | "potenza del contatore Enel" | /luce-gas/fornitori-energia-elettrica/enel/contatore/scegliere-potenza/ | 0.80 | H3 "Enel X Recharge", paragrafo sull'energia fotovoltaica — linkare riferimento a potenza contatore (pertinente se si installa wallbox) |

### Cannibalization flag

- **[Medio]** Pagina `/enel/enel-x/contatti/` condivide fingerprint con `/enel/numero-verde-contatti-assistenza/` (titolo: "Numero Verde Enel: Tutti i Contatti e Assistenza"). Entrambe targettano "numero verde enel contatti". Differenziare con: questa pagina focus Enel X (mobilità, fotovoltaico); l'altra focus Enel Energia (luce/gas). Oggi la pagina Enel X nei primi 200 parole di corpo parla soprattutto di Enel (brand genitore), amplificando il rischio cannibalizzazione.

### Pass 2 non necessario (count 16 >= 10 ma 3 anchor generici già flaggati).

---

## 5. CTA Consistency

### Intent H1
Primary intent: **Informare** (pagina contatti, non attivazione) → CTA soft attese: numeri, email, link correlati. Ma la pagina mixa CTA di attivazione Papernest con intento informativo Enel X = potenziale misalignment.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | link/btn | Header principale | 02 94 75 68 03 (presunto) |
| 2 | "Attiva gratis un'offerta in 5 minuti" | button | Sotto intestazione | Papernest form/tel |
| 3 | "Cerchi tariffe vantaggiose per luce e gas? Contatta Papernest per maggiori informazioni!" | in-text CTA | Paragrafo intro | 02 94 75 68 03 |
| 4 | "Fatti Richiamare" (accanto a "02 94 75 68 03") | phone box | Intro | 02 94 75 68 03 |
| 5 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | button con icona | Dopo tabella guasti | 02 94 75 68 03 |
| 6 | "Attiva la tariffa luce e gas più conveniente per te in soli 5 minuti, chiama Papernest!" | button/CTA | Fine H3 Enel X Recharge | 02 94 75 68 03 |
| 7 | "Leggi l'articolo" ×3 | link | Sezione "Altre pagine" | /enel/* |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Orari in CTA box sbagliati**: "Sabato dalle 9:00 alle **17:00**" vs ufficiale `/contact/` "sabato 9:00 alle **17:30**" | **Critico** | Sostituire con "Sabato dalle 9:00 alle 17:30" |
| C2 | CTA #5 ("Risparmia in bolletta... migliori offerte") — superlativo "migliori" su landing informativa contatti. Spam_score alto per CTA | Medio | Riformulare: "Confronta le offerte luce e gas con Papernest" |
| C3 | CTA #6 ("migliori offerte per te in soli 5 minuti") — doppio superlativo + iperbole temporale. Su pagina informativa contatti Enel X è fuori contesto | Medio | Riformulare: "Confronta luce e gas in pochi minuti con Papernest" |
| C4 | Intent mismatch H1 (Informare contatti Enel X) vs CTA #2-#6 (Attivare offerte Papernest). Il lettore arriva cercando numeri Enel X, la pagina spinge verso attivazione Papernest. Tollerato (è il modello papernest) ma la densità (5 CTA di attivazione) è alta | Medio | Ridurre a 2 CTA di attivazione (top + mid). Lasciare CTA #1 header + 1 in contesto appropriato. Rimuovere #5 e #6. |
| C5 | Claim prezzo non presente ma "migliori offerte" senza data/filtro = affermazione vaga | Basso | Aggiungere riferimento "aggiornato aprile 2026" o rimuovere superlativo |
| C6 | CTA #6 è all'interno di H3 "Enel X Recharge: cosa sapere" (ricarica veicoli) ma invita ad attivare **tariffa luce e gas domestica**. Friction semantica + topic drift | Medio | Se si vuole CTA in quella sezione, allinearla: "Scopri le offerte luce e gas compatibili con la tua wallbox" |
| C7 | "Papernest non è partner di Enel" disclaimer presente 2 volte (vicino al box e nel CTA box stelle). Positivo ma testo molto compresso "Annuncio: Papernest non è partner di Enel. 4,8/5 su Trustpilot" — mescola disclaimer + review score in una riga | Basso | Separare in 2 righe distinte |

### Pass 2 eseguito (anti-complacency)

- Re-check telefono Papernest **02 94 75 68 03** contro live `/contact/` → ✓ Confermato.
- Re-check orari contro live → ✗ sabato 17:00 in pagina vs 17:30 live → **Critico confermato**.
- Re-check wording vs intent → CTA density 5 di attivazione è alta per landing informativa. Confermo finding C4 Medio.

### Verdict CTA: Minor drift ⚠

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** Orari CTA Papernest: "Sabato 17:00" → "Sabato **17:30**" (§ 5 C1). Fix globale per tutte le landing con stesso box.
2. **[Critico]** Disclaimer "Enel X è una divisione autonoma": riscrivere considerando integrazione in Enel / Enel X Way (§ 2 claim 1). Oppure aggiungere nota "dal 2024 Enel X è stata integrata nel Gruppo Enel sotto Enel X Way".
3. **[Medio]** Verifica numeri verdi Enel X (4 numeri + orari): oggi i domini enelx.com / enelxway.com redirigono a enel.it e i numeri pubblicati ufficialmente sono diversi. Confermare fonte interna o snapshot enel.it prima del go-live (§ 2 claim 2-7).
4. **[Medio]** Topic drift: (a) H2 #3 "Valutazione Enel contro altri fornitori" è fuori scope pagina Enel X — rimuovere o rifocalizzare; (b) H3 "Enel X Recharge" non va sotto H2 guasti (§ 1 + § 3). Riorganizzare hierarchy.
5. **[Medio]** Anchor "Leggi l'articolo" ×3 in sezione correlati: sostituire con titoli descrittivi delle pagine target (§ 4 finding #14-16). Piccolo effort, boost SEO immediato.

---

*Report generato con page-checker v2 — 2026-04-24. Link pool 2026-04-17. Gulpease medio 51.2 su 3 campioni (intro 70.2 / H2 45.0 / guasti 38.5). Score heading aggregati: ai 3.8 / spam 0.0. Score italiano 3.5/5. Verdetto: Fix necessari.*
