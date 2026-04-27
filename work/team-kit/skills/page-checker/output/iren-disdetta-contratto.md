# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren-2/disdetta-contratto/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni, OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 11 medi | 7 bassi**

Score italiano: 3/5 | Gulpease: 54.8 (media 4 campioni) | page_avg_ai: 0.7 | page_avg_spam: 5.7

Pass 2 eseguiti: P1 si | P2 si | P3 si | P4 si | P5 si

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Iren Disdetta contratto: come chiudere le utenze luce e gas" | 59 | 10 | 0 | 0 | GREEN | — |
| H2 #1: "Come disdire il contratto con Iren" | 34 | 6 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Iren disdetta contratto: modulo di recesso e modulistica PDF" | 60 | 9 | 0 | 0 | GREEN | — |
| H2 #3: "Tempi e costi della disdetta Iren" | 33 | 6 | 0 | 0 | GREEN | — |
| H2 #4: "Disdetta contratto Iren per decesso" | 35 | 5 | 0 | 30 | YELLOW | kw_stuffing: density=0.60 |
| H2 #5: "Chiusura contratto Iren, voltura o cambio fornitore?" | 52 | 7 | 0 | 0 | GREEN | — |
| H2 #6: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates

- page_avg_ai: 0.7
- page_avg_spam: 5.7
- page_verdict: GREEN
- repeated_h2_starter: null

### Rewrite proposte

**H2 #4 — Original** (ai=0 spam=30 YELLOW):
"Disdetta contratto Iren per decesso"
Reasons: kw_stuffing density 0.60 (3 token su 5 sono primary keyword stem)

**Rewrite** (ai=0 spam=0 GREEN):
"Chiudere le utenze Iren in caso di decesso del titolare"
Changes: rimosso "disdetta contratto" ridondante, chiarito semantica (titolare), keyword "Iren" preservata. 54ch, 9 parole.

### Findings strutturali

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| H-1 | Hierarchy skip: H2 "Disdetta contratto Iren per decesso" seguito da tabella contatti ma NO H3 dedicato (poi arrivano H3 sotto H2 successivo) | Mid-page | Basso | Normalizzare: o aggiungere H3 "Documenti necessari" sotto, o spostare tabella contatti al di fuori |
| H-2 | H3 "Come disdire online" vive sotto H2 #1, ma tutti gli altri H3 sono raggruppati sotto H2 #3 e H2 #6. Distribuzione squilibrata | Struttura | Basso | Considerare elevazione di alcuni H3 sotto H2 dedicate |
| H-3 | H2 "FAQ" (3 char) e generico: meglio "Domande frequenti sulla disdetta Iren" per SEO + coerenza stile pagina | FAQ section | Basso | Rinominare "Domande frequenti sulla disdetta Iren" |

### Pass 2 (pass 1 all-GREEN tranne 1 YELLOW)

Eseguito pass 2 su filler subtle, monotony rhythm, topic drift:
- Filler subtle: "tutte le informazioni" (opening summary) — generico ma tollerabile
- Rhythm: H2 variano 33-60 char, range sano
- Topic drift: tutti gli H2 restano sul tema disdetta/chiusura. Nessun drift.
- Conferma: page_verdict GREEN solido, 1 YELLOW confermato.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F-1 | Numero verde Iren 800.999.500 come Servizio Clienti | irenlucegas.it/assistenza/contatti | ✗ | **Il numero verde ufficiale Servizio Clienti Iren Luce e Gas e 800 969 696** (rete fissa). 011 022 033 da rete mobile. 800.999.500 NON risulta sul sito ufficiale Iren. Possibile numero storico/errato o linea dedicata non documentata. **Critico** |
| F-2 | Email disdette@irenlucegas.it per richieste disdetta | irenlucegas.it/assistenza/gestisci-il-tuo-contratto/disdetta-utenze-domestiche | ⚠ | La pagina ufficiale Iren disdetta NON menziona questa email: indica di telefonare al 800 969 696, recarsi in filiale, o inviare richiesta scritta con dettagli in bolletta. Email `disdette@irenlucegas.it` non verificata su fonte ufficiale. **Da confermare** |
| F-3 | Indirizzo Iren S.p.A., Via Nubi di Magellano 30, 10148 Torino | Registro imprese + sito gruppoiren.it | ✓ | Indirizzo sede corretto. Tuttavia per la posta raccomandata relativa a disdetta Iren Luce e Gas, il sito ufficiale rimanda all'indirizzo "indicato nel contratto / in bolletta", non fornisce questa via come indirizzo dedicato disdetta. **Medio** (indirizzo giusto ma uso fuorviante) |
| F-4 | App IrenYou con chat 24/7 | App Store + sito Iren | ✓ | App esistente. Il claim "supporto via chat 24 ore su 24" e coerente con descrizione app. |
| F-5 | Disdetta elaborata entro 30 giorni dalla ricezione | irenlucegas.it | ⚠ | Fonte ufficiale parla di "pochi giorni lavorativi" (Iren inoltra al distributore) + "5 giorni lavorativi" (distributore chiude contatore) per disdetta standard. I "30 giorni" sono coerenti con preavviso contrattuale generico (switch ARERA) ma NON e lo standard citato da Iren per cessazione. **Medio — semplificazione ambigua** |
| F-6 | Tabella "Verifica della richiesta 3-5 giorni lavorativi" | Fonte interna pagina | ⚠ | Non verificabile su fonte ufficiale Iren. Il sito Iren parla di "pochi giorni lavorativi" per inoltro, senza cifre esatte. **Da confermare o sostituire con wording "alcuni giorni"** |
| F-7 | Diritto di recesso/ripensamento entro 14 giorni | Codice del Consumo D.Lgs. 206/2005 | ✓ | Corretto, termine legale 14 giorni per contratti a distanza/fuori locali. |
| F-8 | "Papernest partner diretto di Iren" | — | ⚠ | Claim commerciale, non falso ma non evidenza ufficiale Iren. **Da verificare con team**. Se partnership reale, ok. Se no = Critico |
| F-9 | "4,8/5 su Trustpilot" | trustpilot.com/review/papernest.it | ⚠ | Valore Trustpilot oscilla: a metà 2025 Papernest era sopra 4,6. **Verificare live prima di pubblicare**. Claim senza data = Medio |
| F-10 | "Più di 1 Milione di clienti" | sito papernest.it claim generico | ⚠ | Claim corporate ripetuto, non verificabile pubblicamente. Tollerato se coerente con altre pagine papernest.it |
| F-11 | Bolletta di chiusura + indennizzi automatici se tempi non rispettati | Delibera ARERA 413/2016, 301/2012 | ✓ | Confermato: ARERA prevede indennizzi automatici per ritardi voltura/subentro/cessazione oltre soglie. |
| F-12 | Codici POD (luce) e PDR (gas) | ARERA | ✓ | Corretto. |
| F-13 | Timestamp "Ultima modifica 16 marzo 2026" | Pagina stessa | ✓ | Recente (38 giorni fa alla data analisi). |
| F-14 | "Servizio senza costo aggiuntivo" CTA Papernest | papernest.it/contact | ✓ | Pagina contatti papernest conferma "tutti i nostri numeri sono gratuiti". |

### Pass 2 (applicato comunque per rigore)

- Ricerca citazioni datate: pagina ultima modifica marzo 2026, coerente con contenuto.
- Unita di misura: nessuna unita energetica citata, non applicabile.
- Claim tautologici: "disdetta del contratto Iren per decesso del titolare, la disdetta con Iren puo essere effettuata senza costi" — ripetizione "disdetta … disdetta" + "Iren … Iren" tautologica nella stessa frase. **Finding Basso stilistico**.
- Prezzi: nessun prezzo numerico (penale/costo di disattivazione) con importi → ok, ma la pagina dice "potrebbero essere addebitati costi" senza mai quantificare. Coerente con approccio informativo, **non finding**.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease media (4 campioni) | 54.8 | 55-70 | ⚠ fuori per 0.2 |
| Campione 1 (intro) | 58.7 | 55-70 | ✓ |
| Campione 2 (H2 #1 primo paragrafo) | 62.8 | 55-70 | ✓ |
| Campione 3 (H2 #3 Tempi e costi) | 44.2 | 55-70 | ✗ OUT |
| Campione 4 (H2 #4 Decesso) | 53.4 | 55-70 | ✗ OUT |
| Avg word length | 5.5 | 4.5-5.2 | ⚠ leggermente alto |
| Avg sentence length | 15.6 | 15-22 | ✓ |
| Registro | misto tu / impersonale | tu | ⚠ |

### Grammatica (pass dedicato)

| # | Problema | Posizione | Severita | Correzione |
|---|---|---|---|---|
| G-1 | Uso impersonale "si" dove il resto della pagina usa "tu" — rottura registro | Opening summary: "Se si desidera disdire il contratto con Iren, lo si puo fare…" | Medio | Riscrivere: "Se vuoi disdire il contratto con Iren, puoi farlo contattando…" |
| G-2 | Stesso errore registro: "In questo articolo si possono trovare tutte le informazioni" | Opening summary, seconda frase | Medio | "In questo articolo trovi tutte le informazioni" |
| G-3 | "La disdetta avverra entro 30 giorni dalla ricezione della documentazione" — ok grammatica, ma confronta F-5 per accuratezza fattuale | H2 #4 | — | (cross-ref fact-check) |
| G-4 | "disdetta in caso di decesso o di diritto di ripensamento" — zeugma: "disdetta di diritto di ripensamento" non e italiano corretto. Il diritto di ripensamento NON e un tipo di disdetta | Opening summary, ultima frase | Medio | "dettagli su disdetta per decesso e su esercizio del diritto di ripensamento" |
| G-5 | Capitalizzazione incoerente del brand nel H2 #2: "Iren disdetta contratto: modulo di recesso e modulistica PDF" vs H3 "Modulo ripensamento contratto iren" (iren minuscolo) | H3 sotto H2 #2 | Basso | Rendere sempre "Iren" maiuscolo. Il corretto e "Modulo ripensamento contratto Iren" |
| G-6 | "Se hai firmato il contratto di fornitura Iren a distanza o fuori dai locali commerciali, puoi esercitare il diritto di recesso entro 14 giorni" — ok, ma "fuori dai locali commerciali" e linguaggio giuridico non user-friendly | H3 ripensamento | Basso | Mantenere ma aggiungere parentetica: "(es. porta a porta, presentazione a domicilio)" |

### Sintassi (pass dedicato)

| # | Problema | Posizione | Severita | Correzione |
|---|---|---|---|---|
| S-1 | Frase da 23 parole con 2 subordinate incassate: "La disdetta del contratto con Iren viene elaborata entro 30 giorni dalla ricezione della richiesta, a meno di specifiche condizioni contrattuali che prevedano un termine diverso" — pesante, abbatte Gulpease al 44,2 | H2 #3 primo paragrafo | Medio | Spezzare: "La disdetta viene elaborata entro 30 giorni dalla ricezione della richiesta. Alcune condizioni contrattuali possono prevedere termini diversi." |
| S-2 | Ripetizione lessicale nella stessa frase: "disdetta del contratto Iren per decesso del titolare, la disdetta con Iren puo essere effettuata" (disdetta×2, Iren×2, in 2 proposizioni) | H2 #4 primo paragrafo | Medio | "In caso di decesso del titolare, la disdetta con Iren puo essere effettuata senza costi aggiuntivi." |
| S-3 | Elenco puntato che non parallelismo: bullet 1 "Penale per disdetta anticipata:" (sostantivo) + bullet 2 "Costi di disattivazione:" (sostantivo) + bullet 3 "Fatture non saldate:" (sostantivo) — **ok qui**, ma in altro elenco (H3 "Tempi tecnici") le voci sono miste: "Disattivazione: oltre alla gestione…" (frase) / "Bolletta di chiusura: viene emessa…" (frase) / "Ritardi: se i tempi standard…" (proposizione con "se") — il terzo rompe il pattern | H3 Tempi tecnici | Basso | Uniformare terzo bullet: "Ritardi: scattano indennizzi automatici quando i tempi standard non vengono rispettati per cause non dipendenti dal cliente." |
| S-4 | "Dopo la disdetta: cosa succede" — frase nominale seguita da "Una sintesi rapida di tempi e documenti che potresti ricevere dopo l'invio della richiesta." Incipit spezzato, manca di fluidita | H3 Tempi tecnici, apertura | Basso | "Dopo aver inviato la richiesta di disdetta, ricevi una serie di documenti entro tempi precisi. Ecco una sintesi." |

### Ortografia (pass dedicato)

| # | Problema | Posizione | Severita | Correzione |
|---|---|---|---|---|
| O-1 | "iren" minuscolo in H3 "Modulo ripensamento contratto iren" | H3 sotto H2 #2 | Basso | "Iren" (maiuscolo, brand) |
| O-2 | Numerazione numero verde con punti "800.999.500" vs convenzione italiana spazi "800 999 500". Coerenza con sito Iren che usa spazi | Multipli (top CTA, body, FAQ) | Basso | Uniformare in "800 999 500" (ma vedi anche F-1: numero stesso da verificare) |

### Coerenza (registro + tono + topic + lessico)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| C-1 | Registro misto "tu" (corpo) vs impersonale "si" (opening summary + alcuni passaggi H2 #3 "si rescinde il contratto") | Opening + H2 #3 | **Medio** | Uniformare "tu": "Se rescindi il contratto prima della scadenza" |
| C-2 | Oscillazione lessicale: "disdetta" / "chiusura contratto" / "cessazione" / "disattivazione" usate intercambiabilmente senza definizione. Utente si confonde | Tutta la pagina | Medio | Definire all'apertura: "Disdetta (o cessazione, chiusura) indica la chiusura definitiva della fornitura". Poi usare prevalentemente "disdetta" |
| C-3 | Tono info-pratico ok, niente marketing aggressivo nella prosa, solo nei CTA box. Coerente. | — | — | — |
| C-4 | Promo CTA "Confronta le offerte luce del mercato libero" in pagina dedicata a **disdetta** (intent diverso: chiudere, non confrontare) — soft drift | Mid-page | Basso | Riposizionare come "Dopo la disdetta valuta una nuova offerta" con framing coerente |

### Score: 3/5

Motivazione pesata:
- Grammatica (30%): 2.5/5 — G-1, G-2 (registro), G-4 (zeugma), G-5 (caps) sommati pesano
- Sintassi (25%): 3/5 — frasi pesanti in sezione chiave (Gulpease 44), ripetizioni, parallelismo rotto
- Registro (15%): 2/5 — mix tu/si nella opening (prima impressione critica)
- Coerenza (15%): 3/5 — oscillazione lessicale disdetta/cessazione/chiusura
- Ritmo (15%): 4/5 — distribuzione frasi decente, qualche blocco denso

Media pesata: 2.85 → round 3/5.

### Pass 2

- Campione aggiuntivo (quarto già incluso sopra): Gulpease 53.4 sul paragrafo H2 #4 → conferma pesantezza localizzata, non diffusa.
- Pass dedicato punteggiatura: 4 frasi con `,` prima di "a meno di" / "a seconda di" — uso corretto ma frequente. Pagina non sforza: ~6.5 virgole/100 parole, in range Paisa.
- Pass dedicato tono: conferma tono info-pratico nel body; i CTA box ("inizia a risparmiare", "guarda che prezzi") sono piu marketing ma confinati ai box, non contaminano prosa. OK.

---

## 4. Internal Linking

### Summary

- **Total internal in-body links: 3** (escludendo footer/nav/breadcrumb)
- **Count status: UNDER (3/10, servono 7 proposte minime)**
- Broken (L1 target pool): 2 (vedi sotto, pattern slug `/iren-2/`)
- Weak match: 0
- Generic anchors: 0
- Link density: ~0.5 / 100 parole (sotto target 1-3)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L-1 | "Iren: offerte, bolletta, recensioni e area clienti" | /luce-gas/fornitori-energia-elettrica/iren-2/ | 0.67 vs fingerprint pool `/iren/` ("Iren Luce e Gas: tutto cio che devi sapere") | **Critico slug** | URL usa slug `iren-2` (duplicato WP), pool ha `iren`. Entrambi risolvono live ma l'anchor text "offerte, bolletta, recensioni e area clienti" NON combacia con l'H1 reale della pagina di destinazione ("Iren Luce e Gas: tutto cio che devi sapere"). Anchor fuorviante. Fix: allineare anchor a H1 target (es. "Iren Luce e Gas: panoramica completa") + decidere canonical tra `/iren/` e `/iren-2/`. Problema di tassonomia WP, non solo anchor |
| L-2 | "Voltura" | /luce-gas/fornitori-energia-elettrica/iren/voltura/ | 1.00 | OK | — |
| L-3 | "fornitori di energia elettrica" | /luce-gas/fornitori-energia-elettrica/ | 1.00 | OK anchor, **ma contesto sbagliato**: link inserito vicino a "alcuni fornitori di energia elettrica addebitano spese per la disattivazione dei contatori" — il link porta a hub fornitori, non a info su costi disattivazione. **Medio** — contesto non allineato allo scopo informativo |

### Cannibalization flag

| # | Problema | Dettaglio |
|---|---|---|
| CA-1 | **Slug duplicato `/iren/` vs `/iren-2/`** | Il pool contiene entries sotto `/iren/` (38 URL). La pagina audited vive sotto `/iren-2/`. Live entrambi i path rispondono (serve capire canonical). Rischio cannibalizzazione Google per keyword "iren disdetta contratto" e intera famiglia `iren/*`. **Critico strutturale** — non risolvibile con fix in pagina, richiede audit tassonomia WP |

### Proposte link da aggiungere (obbligo: 7 nuovi minimi)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P-1 | "recesso del contratto luce e gas" | /luce-gas/operazioni/recesso-contratto-luce-gas/ | 0.85 | Sotto H3 "Modulo ripensamento contratto iren: il recesso entro 14 giorni", prima frase — dopo "puoi esercitare il diritto di recesso entro 14 giorni" linkare a guida generale recesso |
| P-2 | "bolletta di chiusura" | /luce-gas/bolletta/chiusura/ | 1.00 | Sotto H3 "Tempi tecnici, bolletta di chiusura e indennizzi", bullet 2 "Bolletta di chiusura: viene emessa una fattura finale" — ancorare la label "Bolletta di chiusura" |
| P-3 | "voltura contatore" | /luce-gas/trasloco/voltura-contatore/ | 0.85 | Sotto H2 "Chiusura contratto Iren, voltura o cambio fornitore?", bullet 2 "Voltura: quando si vuole cambiare il nome dell'intestatario" — ancorare "Voltura" |
| P-4 | "cambio fornitore luce e gas" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | 1.00 | Stesso H2, bullet 3 "Cambio fornitore: quando si vuole cambiare fornitore" — ancorare "Cambio fornitore" |
| P-5 | "trasloco utenze luce e gas" | /luce-gas/trasloco/ | 0.85 | Sotto H3 "Disdetta contratto Iren per trasloco o fine locazione", prima frase "Se stai lasciando l'abitazione (trasloco o fine affitto)" — ancorare "trasloco" |
| P-6 | "voltura mortis causa" | /luce-gas/trasloco/voltura-contatore/mortis-causa/ | 0.90 | Sotto H2 "Disdetta contratto Iren per decesso", penultima frase (dopo documenti richiesti) — linkare alternativa: "In alternativa puoi valutare la voltura mortis causa se gli eredi vogliono mantenere attiva la fornitura" |
| P-7 | "codice POD" | /luce-gas/contatore/luce/pod/ | 1.00 | Sotto H3 "Come disdire online", bullet "codici della fornitura da chiudere (es. POD per la luce, PDR per il gas)" — ancorare "POD" |
| P-8 | "codice PDR" | /luce-gas/contatore/gas/pdr/ | 1.00 | Stesso elenco, ancorare "PDR" |
| P-9 | "Iren numero verde e contatti" | /luce-gas/fornitori-energia-elettrica/iren/contatti/ | 1.00 | Sotto H2 #1, prima frase "contattare il Servizio Clienti Iren al numero verde" — ancorare "numero verde" |
| P-10 | "Iren modulistica" | /luce-gas/fornitori-energia-elettrica/iren/modulistica/ | 1.00 | Sotto H2 #2, dove si parla di modulo di disdetta e ripensamento — ancorare "modulistica Iren" |

**Totale raccomandazioni: 10 nuovi link** (minimo richiesto era 7, fornite 10 per margine + tutte con posizione esatta H2+frase).

### Pass 2

Eseguito con soglia abbassata 0.50 per missed-opportunity:
- Nessuna ulteriore opportunita ad alto valore oltre le 10 gia proposte.
- Confermato che `Disdetta luce e gas generica` (/luce-gas/operazioni/disdetta-luce-gas/) e gia coperta concettualmente da P-1 (recesso) e non va aggiunta per evitare overlap semantico con la pagina audit.
- Flag cannibalization strutturale `/iren/` vs `/iren-2/` documentato in CA-1.

---

## 5. CTA Consistency

### Intent H1

H1: "Iren Disdetta contratto: come chiudere le utenze luce e gas"
**Primary intent: Attivare** (no — qui Disdire/Chiudere) — **intent specifico: Disdetta/Trasloco** (processo). Utente vuole chiudere, non confrontare ne attivare.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn/call (header) | Top nav | — |
| 2 | "Chiama ora Papernest e inizia a risparmiare!" | call box | Sotto H1 | 02 94 75 68 03 (presumibile, non estratto letteralmente in fetch — VERIFICARE) |
| 3 | "Scarica il modulo disdetta contratto Iren" | download btn | H2 #2 | PDF |
| 4 | "Scarica il modulo di ripensamento del contratto Iren" | download btn | H3 sotto H2 #2 | PDF |
| 5 | "Confronta le offerte luce del mercato libero. Guarda che prezzi: la tua nuova bolletta ti aspetta!" | promo box | Mid-page | — |
| 6 | "Chiama ora Papernest e inizia a risparmiare!" | call box | Bottom | stesso n° top |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C-C1 | **Orari CTA top errati**: pagina mostra "Lun-Ven 9:00-20:00, Sab 9:00-17:00". Official papernest.it/contact Consultant Service: **Lun-Ven 9:00-20:00, Sab 9:00-17:30** | **Medio** | Correggere Sab a 17:30 |
| C-C2 | **Mismatch intent**: H1 = "Disdetta Iren" (intent chiudere). CTA principale "Chiama ora Papernest e **inizia a risparmiare**!" punta al confronto nuove offerte, non alla disdetta. Utente arrivato per disdire NON vuole "risparmiare attivando" | **Critico intent** | Cambiare messaggio CTA: "Hai bisogno di aiuto con la disdetta? Chiamaci senza impegno". Oppure mantenere risparmio ma solo in CTA secondaria post-disdetta |
| C-C3 | **Promo "Confronta le offerte luce"** in pagina disdetta genera friction (vedi C6 friction statement reference): utente sta chiudendo, offerta luce sembra offtopic | Medio | Sostituire con soft CTA: "Cerchi un nuovo fornitore dopo la disdetta? Confronta offerte luce e gas" |
| C-C4 | **Numero di telefono Papernest non estratto verbatim** nel fetch (il modello ha omesso il numero esatto dai box) — **rischio che CTA usi numero non coerente con contact page** | Medio | Verificare manualmente che i CTA mostrino 02 94 75 68 03 (Main contact page). Se usano vecchio 02 82 94 48 14 o altro = Critico |
| C-C5 | CTA "Scarica il modulo" — per C7 compliance: manca proximity a disclaimer/condizioni ("il modulo va inviato a…") e info privacy. Utente scarica senza indicazioni su dove inviarlo (istruzioni nel testo sopra, ma non nel CTA) | Basso | Aggiungere micro-copy sotto bottone: "Compila e invia a disdette@irenlucegas.it o via raccomandata" (dopo risoluzione F-2) |
| C-C6 | CTA ripetuta identica top + bottom ("Chiama ora Papernest e inizia a risparmiare!") — 5+ CTA con stesso wording = over-solicitation UX | Basso | Variare bottom: "Parla con un consulente Papernest per chiudere il contratto" |
| C-C7 | "Papernest e partner diretto di Iren. 4,8/5 su Trustpilot" — claim senza data Trustpilot + claim partnership non verificata (cross-ref F-8, F-9) | Medio | Aggiungere data Trustpilot + verificare claim partnership con legal |

### Pass 2

Eseguita re-verifica phone/hours:
- Hours: confermato discrepanza sabato 17:00 vs 17:30 (vedi C-C1)
- Phone: non estratto letteralmente nel fetch iniziale, ma la pagina contatti ufficiale ha UN solo numero "main" (02 94 75 68 03). Rischio latente se CTA mostra numero diverso.
- Re-check intent match: confermato mismatch critico (C-C2): CTA "inizia a risparmiare" semanticamente opposto a intent "disdetta".

### Verdetto CTA
**Misaligned** ✗ — intent H1 e CTA principale non allineati (Critico).

---

## Fix Prioritari (top cross-pilastro)

1. **[Critico] Verifica e correggi numero verde Iren 800.999.500 → ufficiale 800 969 696** (F-1). Presenza in 4 punti (top CTA box Iren, opening summary, FAQ, tabella contatti). Se 800.999.500 fosse un numero interno/dedicato, citare fonte; altrimenti sostituire ovunque.
2. **[Critico] Allinea CTA principale all'intent disdetta** (C-C2): sostituire "Chiama ora Papernest e inizia a risparmiare!" con copy che include supporto disdetta (es. "Hai bisogno di aiuto con la disdetta Iren? Chiamaci").
3. **[Critico strutturale] Risolvi cannibalization `/iren/` vs `/iren-2/`** (CA-1): decidere canonical WP, redirect o consolidamento. Blocca l'ottimizzazione SEO di tutta la famiglia Iren.
4. **[Medio] Uniforma registro "tu" in opening summary** (G-1, G-2, C-1): riscrivere 2 frasi iniziali eliminando impersonale "si".
5. **[Medio] Aggiungi 7-10 internal link con posizione esatta** (P-1..P-10): under-linked (3/10).
6. **[Medio] Correggi orari CTA sabato 17:00 → 17:30** (C-C1) coerente con papernest.it/contact.
7. **[Medio] Riscrivi H2 #4 YELLOW** "Disdetta contratto Iren per decesso" → "Chiudere le utenze Iren in caso di decesso del titolare".
8. **[Medio] Verifica claim email disdette@irenlucegas.it** (F-2) e indirizzo postale dedicato (F-3) contro sito ufficiale Iren o tramite contatto diretto fornitore.
9. **[Medio] Chiarisci tempi disdetta 30 giorni vs "pochi giorni lavorativi" ufficiali Iren** (F-5, F-6): aggiungere nota "entro 30 giorni secondo le condizioni contrattuali; i tempi tecnici distributore sono di 5 giorni lavorativi".
10. **[Medio] Sostituisci promo "Confronta offerte luce" con copy coerente con intent chiusura** (C-C3).

---

*Report generato 2026-04-24 — page-checker v2 — 5 pilastri + pass 2 documentati su tutti.*
