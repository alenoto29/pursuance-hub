# Page Check Report

**URL**: https://www.papernest.it/luce-gas/bolletta/gas/contestazione/
**Data analisi**: 2026-04-24
**Link pool version**: data/link_pool.json (Apr 17, 7 giorni fa — OK)
**Verdetto**: Da revisionare ✗

---

## Riepilogo

**3 critici | 9 medi | 6 bassi**

Score italiano: 2.5/5 | Gulpease: 45.3 (hard, OUT OF TARGET) | page_avg_ai: 2.5 | page_avg_spam: 7.5

Pass 2 eseguiti: P1 sì (page_verdict GREEN al pass 1), P2 no (findings al pass 1), P3 no (findings al pass 1), P4 no (count link < 10 → finding fisso Medio), P5 no (findings al pass 1)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "A chi rivolgersi per contestare una bolletta: tutte le informazioni per un reclamo efficace" | 91 | 14 | 0 | 15 | GREEN | too_long (91ch) |
| H2 #1: "Come contestare una bolletta: a chi mi posso rivolgere e tutti i passaggi" | 73 | 13 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Come contestare una bolletta: la procedura di conciliazione" | 59 | 8 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Come contestare una bolletta: causa al fornitore, quando è possibile e cosa comporta" | 84 | 13 | 5 | 15 | GREEN | query_like_start, too_long (84ch) |
| H2 #4: "Bolletta gas e luce troppo alta? tutti i motivi della contestazione" | 67 | 11 | 0 | 0 | GREEN | — |
| H2 #5: "Tempistiche necessarie per contestare bolletta gas" | 50 | 6 | 0 | 15 | GREEN | kw_heavy:density=0.50 |

### Aggregates
- page_avg_ai: 2.5
- page_avg_spam: 7.5
- page_verdict: GREEN
- repeated_h2_starter: **{word: "come", count: 3, total: 5}** — 60% degli H2 inizia con "Come contestare una bolletta:" → anti-pattern strutturale

### Findings strutturali

| # | Issue | Severità | Note |
|---|---|---|---|
| 1.1 | Repeated H2 starter: 3 H2 su 5 aprono con "Come contestare una bolletta:" (60%) | **Medio** | Sopra soglia 40%. Segnale di scaletta AI/templata. Variare il pattern di apertura |
| 1.2 | H1 troppo lungo (91 char) | **Basso** | Spam marker. Target 60-75 char. Anche meta title eredita la lunghezza |
| 1.3 | H2 #3 troppo lungo (84 char) con virgola interna che spezza leggibilità | **Basso** | Target ≤ 75 char |
| 1.4 | H2 #4 minuscola dopo "?" ("troppo alta? **tutti**") | **Basso** | Dopo punto interrogativo la parola successiva va maiuscola in italiano standard, o si ristruttura. Stesso problema in H2 #5 (kw_heavy) |
| 1.5 | Solo 1 H3 sull'intera pagina (~1400 parole) — gerarchia piatta | **Medio** | Le sotto-sezioni "Lettera di reclamo", "Dove e come inviare", "Motivi", "Tempistiche", "Autorità" meritano H3 per scansione |

### Rewrite proposte (H2 con pattern ripetuto — anche se GREEN, rewrite obbligatorio per risolvere structural finding 1.1)

**Original H2 #1** (ai=5 spam=0 GREEN, ma repeated_h2_starter):
"Come contestare una bolletta: a chi mi posso rivolgere e tutti i passaggi"
**Rewrite**: "A chi rivolgersi e quali passaggi seguire per aprire un reclamo" (ai=0 spam=0 GREEN, 60ch)

**Original H2 #2**:
"Come contestare una bolletta: la procedura di conciliazione"
**Rewrite**: "Procedura di conciliazione ARERA: quando e come attivarla" (ai=0 spam=0 GREEN, 56ch)

**Original H2 #3**:
"Come contestare una bolletta: causa al fornitore, quando è possibile e cosa comporta"
**Rewrite**: "Causa al fornitore davanti al giudice di pace: quando e cosa comporta" (ai=0 spam=0 GREEN, 68ch)

**Original H2 #4**:
"Bolletta gas e luce troppo alta? tutti i motivi della contestazione"
**Rewrite**: "Bolletta gas troppo alta: i motivi più comuni di contestazione" (rimuove la minuscola dopo "?", allinea al topic gas della URL, 60ch)

**Original H2 #5**:
"Tempistiche necessarie per contestare bolletta gas"
**Rewrite**: "Tempi di risposta, rimborso e indennizzo automatico" (rimuove kw_heavy, aggiunge indennizzo che è un dato ARERA chiave, 51ch)

### Pass 2 documentato
Saltato per P1 perché 2 finding strutturali (repeated starter + gerarchia piatta) sono stati trovati al pass 1. Non serve pass 2 con soglie abbassate: già in Medio.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 2.1 | "Il fornitore ha **40 giorni** per rispondere al reclamo" | ARERA — Atlante Consumatore | **✗ Errato** | ARERA prescrive **30 giorni solari** per la risposta scritta motivata (Art. TIQV). I 40 giorni sono solo la soglia dopo cui, in assenza di risposta, si può attivare la Conciliazione |
| 2.2 | "Rimborso entro 90 giorni in caso di errore accertato" | ARERA | **⚠ Non confermato** | Il riferimento ai 90 giorni in ARERA è per la **durata massima della procedura di Conciliazione**, non per il rimborso. Dato impreciso o fuori contesto |
| 2.3 | Indennizzo automatico per ritardo risposta | Non menzionato in pagina | **✗ Omissione** | ARERA prevede **€25** se ritardo > 30gg, **€50** se > 60gg, **€75** se > 90gg (una volta l'anno). La pagina NON menziona l'indennizzo automatico, che è il vantaggio pratico più concreto per il consumatore |
| 2.4 | "PDR per gas - codici alfanumerici di 14 o 15 cifre" | Sito ARERA / papernest stesso | **✗ Errato** | Il PDR è **numerico a 14 cifre** (non alfanumerico). Il POD è alfanumerico (IT001E...). Confusione tra i due codici |
| 2.5 | "Conciliazione: procedura gratuita e obbligatoria prima del giudizio" | ARERA | **✓ Confermato** | OK |
| 2.6 | "Non verranno accettate contestazioni inviate tramite posta ordinaria o semplice email" | ARERA / prassi fornitori | **⚠ Da rafforzare** | È vero che raccomandata/PEC sono le vie consigliate e probatorie. ARERA accetta anche reclami via moduli online sul sito fornitore e numero verde (con registrazione). La pagina presenta la regola in modo assoluto e può indurre in errore |
| 2.7 | Data ultima modifica "8 aprile 2026" | Pagina | **✓ Confermato** | OK, fresca |
| 2.8 | "Più di 1 Milione di clienti si rivolgono a noi" | Papernest claim | **⚠ Non verificato in questa analisi** | Claim generico, spesso in footer/chrome. Fuori scope audit pagina, ma se è nella pagina va segnalato come "DA VERIFICARE" |
| 2.9 | "4,8/5 su Trustpilot" | it.trustpilot.com/review/papernest.it | **⚠ Da ricontrollare** | Valore plausibile ma cambia nel tempo. Mettere data snapshot o rimuovere |
| 2.10 | Orari: "Lun-Ven 9:00-20:00, Sab 9:00-17:00" (header/phone box) | papernest.it/contact/ | **✗ Errato** | Contact page **live** (verificato oggi): consulenti "Lun-Ven 9:00-20:00, Sab 9:00-**17:30**". Sabato chiude alle 17:30, non 17:00 |

### Finding fact-check (mapped)

| # | Issue | Severità | Fix |
|---|---|---|---|
| 2.A | "40 giorni" per risposta fornitore è **errato**: ARERA prescrive 30 | **Critico** | Riscrivere: "Il fornitore deve rispondere entro 30 giorni solari. Se non risponde in 30 giorni scatta l'indennizzo automatico di €25. Dopo 40 giorni senza risposta puoi attivare la Conciliazione ARERA" |
| 2.B | PDR definito come "alfanumerico" | **Critico** | PDR = numerico 14 cifre. POD = alfanumerico (IT001E...). Correggere la frase |
| 2.C | Manca indennizzo automatico ARERA (€25/50/75) | **Critico** | Aggiungere paragrafo su indennizzo automatico nella sezione Tempistiche — è il dato più concreto a favore del consumatore |
| 2.D | "Rimborso entro 90 giorni" riportato come dato certo | **Medio** | Chiarire che 90gg è la durata max della Conciliazione, non del rimborso. Il rimborso dipende da accordo/sentenza |
| 2.E | Orari Sabato 17:00 invece di 17:30 ufficiale | **Medio** | Allineare a "Sab 9:00-17:30" come da papernest.it/contact/ |
| 2.F | Affermazione assoluta "solo raccomandata/PEC" accettate | **Basso** | Ammorbidire: "Le vie con valore legale sono raccomandata A/R e PEC; sono accettati anche i moduli online del fornitore, con meno garanzie probatorie" |

### Pass 2 documentato
Non necessario: 3 critici + 1 medio + 1 basso già al pass 1.

---

## 3. Qualità Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Gulpease (media 3 campioni) | **45.3** | 55-70 | **✗ OUT OF TARGET (hard)** |
| Avg parole/frase (3 campioni) | 23.9 | 15-22 | ⚠ troppo alto |
| Avg lettere/parola | 5.71 | 4.5-5.2 | ⚠ parole troppo lunghe |
| Registro (tu/Lei/impersonale) | misto tu + impersonale | tu | ⚠ incoerente |
| Connettori (quindi/inoltre/pertanto) | pochi, dominano "se" e "quando" | variato | ⚠ piatto |

**Campioni Gulpease**:
- Intro ("Contestare una bolletta..."): 45.2 — hard
- Conciliazione ("Puoi inoltrare..."): 41.5 — hard (avg 32.5 parole/frase → frase monstre)
- Causa ("Se, dopo aver seguito..."): 49.3 — hard

### Grammatica (pass dedicato)

| # | Frase problematica | Problema | Fix |
|---|---|---|---|
| 3.G1 | "Contatta il fornitore del gas per esporre il problema, spiegando il motivo della tua contestazione ed approfondendo i dettagli rilevanti" | "ed approfondendo" → `ed` solo davanti a vocale **identica**. Qui "a" non è "e", quindi va solo **e** | "e approfondendo" |
| 3.G2 | "ed il Sabato dalle 9:00 alle 17:00" (phone box) | Stesso errore `ed` + consonante. Anche "Sabato" maiuscolo errato | "e il sabato dalle 9:00 alle 17:30" |
| 3.G3 | "Puoi inoltrare una richiesta di conciliazione dopo aver inviato un reclamo al **proprio** gestore e aver ricevuto una risposta scritta ritenuta **da te** insoddisfacente" | Mix registro: "al proprio" (impersonale) + "da te" (tu) nella stessa frase | "al **tuo** gestore" |
| 3.G4 | "il consumatore non può intraprendere azioni legali contro la compagnia fornitrice" | "Compagnia fornitrice" è traduzione-calque da EN ("supplier company"). In italiano: fornitore/gestore | "contro il fornitore" |
| 3.G5 | "L'importo dell'indennizzo sarà stabilito dal giudice" | Qui "indennizzo" è usato come sinonimo di risarcimento. In contesto ARERA "indennizzo" è tecnicamente l'indennizzo automatico (€25/50/75). Confusione lessicale | Usare "risarcimento" per il giudice, riservare "indennizzo" al meccanismo automatico ARERA |
| 3.G6 | "Problemi di qualità del servizio fornito" | "servizio fornito" pleonastico (il servizio è per definizione fornito) | "Problemi di qualità del servizio" |

### Sintassi (pass dedicato)

| # | Frase | Problema | Severità |
|---|---|---|---|
| 3.S1 | "Puoi inoltrare una richiesta di conciliazione dopo aver inviato un reclamo al proprio gestore e aver ricevuto una risposta scritta ritenuta da te insoddisfacente, oppure dopo che siano trascorsi 40 giorni dall'invio del reclamo" | Frase da 32 parole con 2 subordinate gerundivo/participio + subordinata temporale finale. Sovraccarico | Medio — spezzare in 2 frasi |
| 3.S2 | "Se, dopo aver seguito la procedura di conciliazione, la risposta del fornitore risulta insoddisfacente o non arriva nei tempi previsti, il consumatore ha il diritto di avviare una causa legale" | Incidentale lunga tra "Se" e verbo principale → ambiguità subordinata | Basso — "Se la risposta del fornitore è insoddisfacente anche dopo la conciliazione (o non arriva nei tempi previsti), puoi avviare una causa legale" |
| 3.S3 | "Conoscere ogni passaggio è fondamentale per tutelare i propri interessi" | Frase nominale generica, tipo filler. "Ogni passaggio", "fondamentale", "tutelare i propri interessi" = pattern AI | Medio — rimuovere o rendere specifica: "Sapere quali documenti servono e rispettare le scadenze evita che il reclamo venga respinto per forma" |
| 3.S4 | Nessuna frase < 8 parole nei 3 campioni. Distribuzione sbilanciata verso long/very-long | Ritmo piatto | Medio — introdurre frasi brevi di stacco |

### Ortografia (pass dedicato)

| # | Problema | Occorrenza | Fix |
|---|---|---|---|
| 3.O1 | "Sabato" maiuscolo | phone box header | giorni settimana minuscoli → "sabato" |
| 3.O2 | "Codice Fiscale", "Codice Cliente", "Indirizzo della fornitura" | checklist dati lettera | Tutto inutilmente maiuscolo. Italiano standard: minuscolo (`codice fiscale`, `codice cliente`) |
| 3.O3 | "ed approfondendo" | testo passaggi | `e approfondendo` |
| 3.O4 | "piú" con accento acuto | CTA "che piú si adatta" | `più` con accento **grave** |
| 3.O5 | "ed il Sabato" (phone box + possibili altre occorrenze) | ricorrente | `e il sabato` |

### Coerenza (registro + tono + topic + lessico)

| # | Problema | Severità |
|---|---|---|
| 3.C1 | Oscillazione registro tu/impersonale: "puoi inoltrare" / "al proprio gestore" / "il consumatore non può" | **Medio** — scegliere tu e uniformare. Almeno 6 switch registro nella pagina |
| 3.C2 | Lessico: "fornitore" / "gestore" / "compagnia fornitrice" usati come sinonimi nello stesso testo | **Medio** — scegliere "fornitore" (termine ARERA), mantenere uniforme |
| 3.C3 | Topic drift: H2 "Bolletta gas **e luce** troppo alta" su URL/pagina dedicata solo al **gas** (`/bolletta/gas/contestazione/`) | **Medio** — allineare al gas o rendere esplicito "luce e gas" in tutta la pagina (scelta editoriale) |
| 3.C4 | Tono: "Conoscere ogni passaggio è fondamentale per tutelare i propri interessi" = filler AI. Anche "permette di ottenere chiarimenti, rettifiche e, se necessario, un rimborso" è listing templato | **Basso** |
| 3.C5 | Acronimi: PDR definito in-line come "Punto Di Riconsegna" solo nella sezione procedura, ma usato prima. POD **non** definito mai (appare solo come "codice POD per luce") | **Basso** — definire alla prima occorrenza |

### Score: **2.5/5**

Rubrica pesata:
- Grammatica e ortografia (30%): 2/5 — 6 errori grammaticali + 5 ortografici trovati
- Sintassi (25%): 2.5/5 — periodi lunghi, frasi monstre, ritmo piatto
- Registro e tono (15%): 2/5 — mix tu/impersonale + filler AI
- Coerenza topica (15%): 3/5 — topic drift luce/gas su pagina gas, lessico fornitore/gestore/compagnia
- Ritmo e varietà (15%): 3/5 — Gulpease 45 (hard), ma pagina informativa tecnica accettabile al limite

**Motivazione**: sotto standard per pubblicazione. Non è un AI dump massivo (page_avg_ai 2.5), ma è editoriale di qualità modesta con errori fattuali gravi (pillar 2), registro incoerente, frasi troppo lunghe e Gulpease fuori range su **tutti** i 3 campioni.

### Pass 2 documentato
Non necessario: score 2.5/5 < 4 soglia anti-complacency. Pass 1 già abbondante di finding.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body**: **7** (esclusi header/footer/nav/breadcrumb/articoli correlati block)
- Count status: **UNDER (7/10)** → finding Medio fisso + obbligo di proporre ≥ 3 link aggiuntivi
- Broken: 0 (verificato contro link_pool.json: 6/7 match diretti, 1 redirect benevolo su PDR path alternativo)
- Weak match anchor: 1 ("Calcola il prezzo..." → simulatore: anchor descrittivo ma generico)
- Generic anchors: 0
- Link density: ~0.5/100 parole (sotto range 1-3)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "Servizio Conciliazione ARERA" | /luce-gas/mercato-energetico/arera/ | 0.50 (arera match, conciliazione no) | Weak | Target migliore: esiste `/mercato-energetico/arera/sportello-del-consumatore/` — più pertinente alla conciliazione |
| L2 | "leggere la bolletta" | /luce-gas/bolletta/ | 0.33 (solo "bolletta") | Basso | Anchor un po' generico. Target OK come hub |
| L3 | "bolletta del gas" | /luce-gas/bolletta/gas/ | 1.00 | OK | — |
| L4 | "codice POD" | /luce-gas/contatore/luce/pod/ | 1.00 | OK | — |
| L5 | "codice PDR" | /luce-gas/contatore-gas/pdr/ | 1.00 ma URL alternativa | Medio | URL canonica nel pool: `/luce-gas/contatore/gas/pdr/`. L'attuale path funziona via redirect ma è incoerente con altri link (POD usa `/contatore/luce/`). Allineare |
| L6 | "indennizzo" | /luce-gas/operazioni/distacco-gas-senza-preavviso/rimborso/ | 0.10 (solo "indennizzo" implicito) | Mismatch | Target parla di interruzione fornitura, non di rimborso da reclamo bolletta. Contesto sbagliato → Medio |
| L7 | "Calcola il prezzo della tua bolletta..." | /luce-gas/compara/simulatore-bolletta-luce-gas/ | 0.67 (bolletta, simulatore, prezzo) | OK | CTA, non link in-body puro |

### Proposte link da aggiungere (min 3 nuovi per raggiungere 10 + upgrade L1/L6)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "Sportello del Consumatore ARERA" | /luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | 0.85 | Sotto H2 #2 "procedura di conciliazione", par. 1, frase su "Autorità competenti", sostituire/affiancare L1 |
| P2 | "autolettura del contatore gas" | /luce-gas/contatore/gas/lettura/ | 0.80 | Sotto H2 FAQ #3 "Come evitare addebiti ingiustificati?", frase "Comunicare regolarmente l'autolettura" |
| P3 | "consumi stimati vs effettivi" (o "costo medio bolletta gas") | /luce-gas/bolletta/gas/costo-medio/ | 0.75 | Sotto H2 #4 "Bolletta gas troppo alta", primo motivo ("Importo elevato non rispondente ai consumi effettivi"), aggiungere link al confronto con il costo medio |
| P4 | "cambio fornitore gas" | /luce-gas/operazioni/cambio-fornitore-luce-gas/gas/ | 0.85 | Sotto H2 #3 "Causa al fornitore", paragrafo "Ultima risorsa", aggiungere "in alternativa alla causa puoi valutare il cambio fornitore gas" |
| P5 | "distacco del gas per morosità" | /luce-gas/bolletta/morosita/distacco-gas/ | 0.90 | Sotto H2 #4 "Motivi della contestazione", ultimo bullet, link contestuale al rischio distacco se non si contesta in tempo |
| P6 | "imposte bolletta gas" | /luce-gas/bolletta/gas/imposte/ | 0.85 | Sotto H2 #4, motivo "Dettagli in fattura poco chiari", link per capire accise/IVA che spesso sono la voce "poco chiara" |
| P7 | "mercato libero gas" | /luce-gas/mercato-energetico/mercato-libero/ | 0.60 | Introduzione, frase sulla scelta del fornitore, contesto informativo |
| P8 | "verifica codice PDR" | /luce-gas/contatore/gas/pdr/verifica/ | 0.85 | Nella checklist dati lettera, frase su "Codice del contatore", link per spiegare dove verificare il PDR |

### Cannibalization flags
Controllo light: fingerprint H1 = `[rivolgersi, contestare, bolletta, informazioni, reclamo, efficace]` vs pool. Nessun'altra pagina del pool condivide ≥ 3 token → nessuna cannibalizzazione rilevata.

### Pass 2 documentato
Non necessario per P4: count < 10 già al pass 1 → finding Medio fisso generato. Proposte P1-P8 coprono abbondantemente il gap.

---

## 5. CTA Consistency

### Intent H1
H1: "A chi rivolgersi per contestare una bolletta: tutte le informazioni per un reclamo efficace"
**Primary intent**: **Informare** (guida procedurale, non comparatore né attivazione)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA1 | "Attiva subito l'offerta che piú si adatta alle tue esigenze!" | btn + phone box | top + bottom | Numero non visibile nel fetch (phone box dinamico) |
| CTA2 | "Calcola il prezzo della tua bolletta in meno di un minuto - Scopri quanto puoi risparmiare con il simulatore Papernest" | link-btn | mid | /luce-gas/compara/simulatore-bolletta-luce-gas/ |
| CTA3 | "Chiama senza impegno" + orari "Lun-Ven 9:00-20:00 ed il Sabato 9:00-17:00" | phone box | top (header banner) | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | **Mismatch di intent**: pagina è guida informativa su come **contestare una bolletta**; CTA1 ("Attiva l'offerta") spinge ad attivare una fornitura. Azione non coerente col momento dell'utente | **Medio** | Sostituire (o affiancare) con CTA specifica: "Hai un reclamo da gestire? Parla con un consulente" o "Scopri come cambiare fornitore se la bolletta è troppo alta" |
| C2 | CTA1 testo contiene errore ortografico: "piú" (acuto) invece di "più" (grave) | **Basso** | Correggere `più` |
| C3 | Orari CTA3: "Sab 9:00-**17:00**" vs live contact page "Sab 9:00-**17:30**" | **Medio** | Allineare a 17:30 (fonte: papernest.it/contact/ verificato 2026-04-24) |
| C4 | CTA3 usa "ed il Sabato" (err. grammaticale + maiuscolo giorno settimana) | **Basso** | "e il sabato" |
| C5 | Numero di telefono non visibile/verificabile nel fetch ma presumibile dal phone box papernest. Se inserito in pagina deve essere **02 94 75 68 03** (fonte live contact). Se la pagina riporta numero diverso → Critico | **DA VERIFICARE** | Ispezionare HTML renderizzato. Se numero ≠ 02 94 75 68 03 → **Critico**, sostituire |
| C6 | CTA2 (simulatore) OK come intent soft, ma il testo è lungo (121 char) e può essere spezzato per leggibilità | **Basso** | "Calcola la tua bolletta in 1 minuto con il simulatore Papernest" |
| C7 | Nessuna CTA indirizza l'azione coerente con l'intent della pagina (compilare lettera reclamo / scaricare fac-simile PEC / link al Servizio Conciliazione ARERA online). Opportunità mancata | **Medio** | Aggiungere CTA "Scarica il fac-simile della lettera di reclamo" o "Attiva la procedura di Conciliazione sul portale ARERA" |

### Verdict CTA
**Misaligned ⚠** — 2 medi di intent/hours + 1 DA VERIFICARE (telefono) + micro-errori ortografici.

### Pass 2 documentato
Non necessario: P5 ha già findings medi + uno DA VERIFICARE. Hours e ortografia ricontrollati contro live contact page.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — 2.A]** Correggere "40 giorni risposta fornitore" → **30 giorni solari** (ARERA), e aggiungere la distinzione: 30gg per la risposta, 40gg soglia per attivare Conciliazione. Questo è il dato tecnico che rende la pagina utile o inutile.
2. **[Critico — 2.C]** Aggiungere paragrafo su **indennizzo automatico ARERA**: €25 (ritardo >30gg), €50 (>60gg), €75 (>90gg). È l'info più azionabile per il lettore e oggi manca del tutto.
3. **[Critico — 2.B]** Correggere definizione **PDR**: numerico a 14 cifre (non alfanumerico; quello è il POD). Sono i codici base: sbagliarli mina l'autorevolezza editoriale.
4. **[Medio cumulativo]** Fix registro + grammatica: uniformare "tu", rimuovere "ed approfondendo" / "ed il Sabato", correggere "piú" → "più", minuscolo giorni/mesi, sostituire "compagnia fornitrice" → "fornitore". 11 fix micro ma sistemici.
5. **[Medio — 4 + 5]** Aggiungere almeno 3 link interni (priorità P1 sportello consumatore, P2 autolettura, P5 distacco per morosità) e sostituire CTA1 "Attiva offerta" con CTA coerente all'intent informativo (reclamo/conciliazione). La pagina oggi mescola intent informativo con spinta commerciale non pertinente.

---

*Report generato 2026-04-24 via page-checker v2. Link pool data: link_pool.json 2026-04-17 (7gg, OK). Fonti fact-check: arera.it (Atlante Consumatore), papernest.it/contact (live). 5 pilastri eseguiti, pass 2 non necessario (finding sufficienti al pass 1 per ogni pilastro).*
