# Page Check Report

**URL**: https://www.papernest.it/luce-gas/distributori/ireti/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni, OK)
**Verdetto**: Fix necessari (Da revisionare se 2 critici non risolti)

---

## Riepilogo

**3 critici | 9 medi | 6 bassi**

Score italiano: 4/5  |  Gulpease: 60.5 (media 4 campioni, range 55.8-62.8)  |  page_avg_ai: 0.0  |  page_avg_spam: 10.0

Pass 2 eseguiti: P1 no (1 YELLOW), P2 no (molti claim), P3 no (score=4 → pass extra su 4° campione eseguito comunque), P4 no (count < 10), P5 no (orari errati)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Numero verde Ireti: guida rapida per guasti e pronto intervento" | 63 | 10 | 0 | 0 | GREEN | — |
| H2 #1: "Numero verde pronto intervento Ireti" | 36 | 5 | 0 | 30 | **YELLOW** | kw_stuffing density=0.60 |
| H2 #2: "Numero verde Ireti per zona: Torino, Parma, Genova e tante altre" | 64 | 11 | 0 | 0 | GREEN | — |
| H3 #1: "Prima di chiamare: i dati essenziali da avere pronti" | 52 | 9 | 0 | 0 | GREEN | — |
| H3 #2: "Centralino Ireti: informazioni generali" | 40 | 4 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 0.0
- page_avg_spam: 10.0 (solo H1+H2)
- page_verdict: GREEN (ma H2 #1 YELLOW)
- repeated_h2_starter: null (solo 2 H2, entrambi iniziano con "Numero verde" → near-duplicate prefix flag)

### Finding strutturali

| # | Issue | Severita | Fix |
|---|---|---|---|
| H-S1 | **Near-duplicate H2 prefix**: entrambi gli H2 iniziano con "Numero verde". Viola regola `repeated_h2_starter` (5 parole condivise con H1 + H2) | Medio | Differenziare: il primo H2 riguarda i numeri, il secondo la ripartizione geografica. Proposto rewrite sotto. |
| H-S2 | **Gerarchia H2 sottodimensionata** su pagina > 500 parole: solo 2 H2 totali + 2 H3 annidati sotto il primo H2. Il secondo H2 non ha sottosezioni anche se contiene tabella regionale, consigli emergenza, coperture. | Medio | Aggiungere H3 "Cosa fare in attesa del tecnico" (emergency tips) e H3 "Aree e comuni serviti da Ireti" (coverage). |
| H-S3 | FAQ assente. Pagina su "numero verde + contatti" senza FAQ struttura non coglie SEO lungo tail e featured snippet | Basso | Aggiungere sezione FAQ (3-5 domande tipo "Il numero verde Ireti è gratuito?", "Chi chiamare in caso di fuga di gas?", "Differenza tra Ireti e Iren?"). |

### Rewrite proposte (per ogni YELLOW/RED)

**Original** (ai=0 spam=30 YELLOW):
"Numero verde pronto intervento Ireti"
Reasons: kw_stuffing density=0.60 (3 su 5 parole sono stem della primary keyword "numero verde ireti")

**Rewrite #1** (ai=0 spam=0 GREEN):
"Pronto intervento Ireti: numeri attivi 24 ore su 24"
Changes: tolto "numero verde" ridondante (compare gia nell'H1 ed e topic univoco), aggiunto dettaglio fattuale (24h), densita KW scesa a 0.30.

**Rewrite #2 alternativa** (ai=0 spam=0 GREEN):
"Numeri Ireti per guasti gas, luce e acqua 24/7"
Changes: esplicita i tre servizi = migliore match user intent (multi-servizio), densita KW 0.20.

### Pass 2
Non applicabile: pass 1 ha gia prodotto 1 heading YELLOW + 3 finding strutturali. Pass 2 sarebbe ridondante.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F1 | Numero **800 010020** = "Gas - Emilia-Romagna e Liguria" | iretigas.it (ufficiale), gruppoiren.it/ireti.it (supporto.html) | ✓ Confermato | La fonte ufficiale Iren.it indica 800 010020 per tutto il gas (EMR+LIG). Altre fonti secondarie citano 800 343434 per gas EMR, ma NON e confermato da ireti.it. OK come riportato. |
| F2 | Numero **800 910101** = "Energia elettrica - Emilia-Romagna e Piemonte" | ireti.it/supporto.html | ⚠ Parzialmente confermato | La fonte ufficiale cita "aree di Torino e Parma", NON l'intera Emilia-Romagna né Piemonte. L'area coperta e piu ristretta (Torino, Parma, Vercelli). Il claim "Emilia-Romagna e Piemonte" e sovradimensionato. |
| F3 | Numero **800 038038** = "Acqua - Emilia-Romagna" | ireti.it/supporto.html | ✗ Errato (parziale) | 800 038038 copre solo **Parma** in Emilia. Per Piacenza: **800 608070**. Per Reggio Emilia: **800 977 910**. La tabella presenta l'EMR come unico numero → errore fattuale grave per utenti di Piacenza/Reggio Emilia. |
| F4 | Numero **800 010080** = "Acqua - Liguria" | ireti.it/supporto.html | ✓ Confermato | |
| F5 | Numero **800 929393** = "Acqua - Aree ex Sap" | ireti.it/supporto.html | ⚠ Etichetta impropria | La fonte ufficiale ireti.it indica 800 929393 come **Piemonte** (non "ex Sap"). L'etichetta "Aree ex Sap" e tecnica e poco utile all'utente finale. |
| F6 | **800 977 908** = call center tecnico per reclami/autolettura/allaccio, lun-ven 8:00-20:00 | iretigas.it (ufficiale) | ✓ Confermato | Orari corretti. |
| F7 | **010 5586664** = centralino Ireti generale | fonte non ufficiale (non presente su ireti.it/iretigas.it) | ⚠ Non confermato | Il centralino non compare sulle pagine ufficiali ispezionate. Altre fonti (energia-luce.it) citano **02 82956408** come centralino. DA VERIFICARE. |
| F8 | Servizio pronto intervento "gratuito e attivo 24 ore su 24, tutto l'anno" | iretigas.it | ✓ Confermato | |
| F9 | "238 comuni tra Emilia-Romagna, Liguria e Piemonte" (servizio idrico integrato) | claim generico non rintracciato su ireti.it con questo numero preciso | ⚠ Non confermato | Numero non verificato sulla fonte ufficiale al 2026-04-24. Se copiato da fonte datata, potrebbe essere cambiato. |
| F10 | "105 comuni nelle stesse regioni" (distribuzione gas) | non confermato su fonte ufficiale | ⚠ Non confermato | |
| F11 | "oltre 260 comuni in Italia" | non confermato | ⚠ Non confermato | |
| F12 | "Distribuzione luce: Piemonte ed Emilia-Romagna (ad esempio Torino e Parma)" | ireti.it/supporto.html (cita Torino, Parma, Vercelli) | ⚠ Parziale | Manca Vercelli, esagera sulle regioni intere. |
| F13 | "Distribuzione acqua: Emilia-Romagna, Liguria, **Lombardia** e Piemonte (tra le aree citate: … **Cremona, … Mantova**)" | ireti.it/supporto.html non cita Lombardia/Cremona/Mantova come aree Ireti | ✗ Non confermato / rischio errato | Ireti non copre Lombardia in base ai dati ufficiali attualmente consultabili. Il claim va rimosso o sostenuto con fonte. |
| F14 | Papernest "Più di 1 Milione di clienti" | recurring CTA claim standard Papernest | ✓ (assunto) | |
| F15 | Papernest rating "4.8/5 su Trustpilot" (CTA) | Trustpilot papernest.it | ⚠ Da verificare live | — |

### Pass 2
Non applicabile: 2 critici + 7 medi/non confermati gia trovati al pass 1.

---

## 3. Qualita Italiano

### Metriche quantitative (da testo visibile)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease (media 4 campioni) | 60.5 | 55-70 | OK |
| Gulpease intro | 55.8 | 55-70 | OK ma borderline |
| Avg parole/frase (sui 4 campioni, ~55 parole/frase sui totali) | ~14 | 21 | Sbilanciato: troppo corto |
| Distribuzione S/M/L/VL | prevalenza Short (5-12) + Medium (13-20) | 27/28/25/19 | Mancano Long e Very Long → stile appiattito |
| Virgole/100 parole | ~9 | 6-8 | Leggermente alto |
| Registro | tu + impersonale mescolati | solo tu | ⚠ Vedi L1 |

### Grammatica (pass dedicato)

| # | Posizione | Problema | Correzione |
|---|---|---|---|
| G1 | Sotto H2 #1, par. 2: "Questi contatti servono per guasti, anomalie **e richieste di assistenza sulla rete**" | OK grammaticalmente, ma subito dopo: "Sono indicati come gratuiti" → ambiguita soggetto (cosa e indicato? i contatti o le richieste?). Soggetto pronominale implicito confuso. | Rendere esplicito: "I numeri sono gratuiti e attivi 24 ore su 24…". |
| G2 | Sotto H2 #2, par. "Distribuzione acqua": "Emilia-Romagna, Liguria, Lombardia **e** Piemonte" + elenco con virgole. | Nessun errore grammaticale, ma il claim e fattualmente sospetto (vedi F13). | — |

Nessun errore evidente di concordanza, congiuntivi, reggenze. Testo grammaticalmente pulito.

### Sintassi (pass dedicato)

| # | Posizione | Problema | Severita |
|---|---|---|---|
| S1 | Sotto H2 #1, par. 1-2: "Ireti fa parte del Gruppo Iren e gestisce la distribuzione, cioe la rete, di energia elettrica, gas e acqua. Quando c'e un problema… non devi chiamare… In questi casi, usa… Questi contatti servono per… Sono indicati come gratuiti…" | **Ritmo monotono**: 5 frasi consecutive tutte fra 8 e 15 parole, tutte dichiarative, zero subordinate di un certo peso. Stile "AI-piatto". | Basso |
| S2 | Sotto H2 #2, par. "Nell'attesa del tecnico…": 4 frasi imperative consecutive (evita, arieggia/non azionare, limita/proteggi, verifica/non forzare). | **Coordinate slegate** senza connettivi. Utile in contesto emergenza ma ripetitivo. | Basso |
| S3 | Sotto H3 "Prima di chiamare": "Indica indirizzo, comune, un recapito e la natura del problema. **Se possibile**, specifica anche se si tratta di interruzione, anomalia o sospetta perdita." | **Ambiguita/ridondanza**: "indirizzo" + "comune" = sovrapposti (comune e parte dell'indirizzo). | Basso |
| S4 | Sotto H2 #2, "In generale, **descrive** Ireti come attiva in oltre 260 comuni" | Soggetto implicito "la fonte" poco chiaro: prima frase "La fonte indica", poi "riporta", poi "cita", poi "descrive" → 4 verbi di riferimento in 3 frasi = stile copy-from-source non editato. | Medio |

### Ortografia (pass dedicato)

| # | Posizione | Problema | Correzione |
|---|---|---|---|
| O1 | Tutto il testo | Uso coerente di accenti (è, cioè, più, anche, così). Non rilevati errori di `perche` / `poiche` / `qual è`. | OK |
| O2 | Sotto H2 #1, CTA top: "i vostri contratti digitali in 5 minuti" | **Registro Lei/voi** in CTA contrasta con "tu" del body ("non **devi** chiamare", "se **hai** un guasto"). | Medio — allineare a "tu" singolare o riscrivere in impersonale |
| O3 | CTA box bottom: "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 **ed il Sabato** dalle 9:00 alle 17:00" | **"ed il Sabato"** → `ed` solo davanti a vocale identica (qui `il` inizia per vocale `i` ma la regola classica prevede `ed` solo prima di `e`). Inoltre "Lunedì", "Venerdì", "Sabato" con maiuscola iniziale = **errore ortografico** (giorni settimana in italiano sempre minuscolo). | Medio — correggere: "e il sabato", "dal lunedì al venerdì" |
| O4 | Numeri di telefono con spaziatura incoerente: "800 010020" (senza spazio interno), "800 977 908" (con spazio), "010 5586664" (parziale) | **Inconsistenza tipografica**. Standard italiano: gruppi di 3 cifre separati da spazio. | Basso — uniformare a `800 010 020`, `800 910 101`, `800 038 038`, `800 010 080`, `800 929 393`, `800 977 908`, `010 558 6664` |

### Coerenza (registro + tono + topic + lessico)

| # | Check | Stato | Note |
|---|---|---|---|
| C-R1 | Registro: body "tu" vs CTA top "vostri" | ⚠ Incongruente | Medio |
| C-T1 | Tono informativo-pratico | OK | Nessun marketing aggressivo nel body (solo CTA, che e componente stock) |
| C-TO1 | Coerenza topica H2 #2 "Numero verde Ireti per zona: Torino, Parma, Genova e tante altre" | ⚠ Sezione mista: contiene numeri, coperture, emergenze, suggerimenti. Il titolo promette "per zona", il contenuto va ben oltre. | Medio |
| C-L1 | Coerenza lessicale "fonte" usato 4 volte ("la fonte indica", "riporta", "cita", "descrive") | ⚠ Stile copy-from-source: il lettore non sa quale sia "la fonte". | Medio — rimuovere riferimenti meta alla fonte, riformulare come claim diretti (es. "Ireti gestisce il servizio idrico in 238 comuni tra EMR, LIG e PIE") |
| C-L2 | Alternanza "numero verde" / "numeri del pronto intervento" / "contatti" / "riferimento" | ✓ Variazione naturale, non AI-like | OK |

### Score: 4/5

**Motivazione pesata**:
- Grammatica 30% = 4.5 (pulita, minor ambiguita soggetto)
- Sintassi 25% = 3.5 (ritmo monotono, distribuzione frasi sbilanciata, "la fonte" ripetuto)
- Registro 15% = 3 (mix tu/Lei/voi tra body e CTA)
- Coerenza 15% = 3.5 (sezione H2 #2 copre troppi topic, lessico "fonte" copy-from-source)
- Ritmo e varieta 15% = 3 (mancano frasi long/very long)

Score pesato: (4.5×0.30 + 3.5×0.25 + 3×0.15 + 3.5×0.15 + 3×0.15) = 1.35 + 0.875 + 0.45 + 0.525 + 0.45 = **3.65 ≈ 4/5 arrotondato**.

### Pass 2 (score >= 4 → richiesto)

- **4° campione casuale** (chiusura "Nell'attesa del tecnico…"): Gulpease 61.0, OK
- **Pass dedicato punteggiatura**: virgole nel range superiore (~9/100), nessun errore, ma distribuzione concentrata in liste → appiattisce. Zero punto e virgola, zero trattini, zero parentesi. Testo piatto.
- **Pass dedicato tono**: body = informativo-pratico coerente. CTA stock box = marketing standard Papernest (non in controllo di pagina ma segnalato per CTA pillar).

---

## 4. Internal Linking

### Summary

- **Total internal links in-body**: **2** (`iren-2` + `contatore`). Il link breadcrumb "Ireti: tutte le informazioni…" e NAVIGAZIONALE, NON in-body.
- **Count status**: **UNDER (2/10)** — servono **8 proposte minimo** (skill impone min 10 nuove se count < 10).
- **Broken**: 0
- **Weak match**: 0 su i 2 presenti
- **Generic anchors**: 0
- **Link density**: 2/~500 parole = 0.4/100 parole (sotto target 1-3)

### Findings per-link esistenti

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "Gruppo Iren" | /luce-gas/fornitori-energia-elettrica/iren-2/ | 1.0 | OK ma target strano (`iren-2` invece di `/iren/`) | ⚠ Verificare: il pool contiene `/iren/` (id 66 area) come pagina Iren fornitore. `/iren-2/` potrebbe essere **duplicato WP**. Critico: controllare che non sia cannibalizzazione o pagina fantasma. |
| L2 | "contatore" | /luce-gas/contatore/ | 1.0 | OK | Anchor minimo ma accettabile. Possibile upgrade: "contatore di luce, gas o acqua". |

### Finding critico link esistenti

| # | Issue | Severita | Fix |
|---|---|---|---|
| L-C1 | Link #1 punta a `/iren-2/` invece di `/iren/` (pagina canonica Iren esistente nel pool). Se `/iren-2/` e pagina duplicata WP (staging lasciato pubblicato), e un **link interno verso pagina non canonica** → impatto SEO negativo + possibile errore di redirect. | **Critico** | Sostituire l'href con `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/`. |

### Proposte link da aggiungere (minimo 8 nuovi — servono per raggiungere target 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "distributore di luce e gas" | https://www.papernest.it/luce-gas/distributori/ | 0.80 | **H2 #1 "Numero verde pronto intervento Ireti"**, paragrafo 1 ("Ireti fa parte del Gruppo Iren e gestisce la **distribuzione**…"), ancoraggio sulla prima occorrenza di "distribuzione". |
| P2 | "Ireti: tutte le informazioni sul distributore" | https://www.papernest.it/luce-gas/distributori/ireti/ | 1.0 | **Intro (sopra H2 #1)**, frase 1 ("…il riferimento è **Ireti**, che gestisce la distribuzione per il Gruppo Iren"). Link hub esiste nel breadcrumb ma NON in-body — aggiungerlo in-body. |
| P3 | "segnalazione guasti Iren" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/contatti/segnalazione-guasti/ | 0.85 | **H2 #1**, paragrafo 2, frase "In questi casi, usa i numeri del pronto intervento" → aggiungere frase "Per dettagli su come segnalare correttamente un guasto Iren, consulta la nostra guida dedicata." |
| P4 | "contatti e numero verde Iren" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/contatti/numero-verde/ | 0.90 | **H3 "Centralino Ireti"**, chiusura: "Se sei cliente Iren e ti serve il servizio commerciale, consulta i **contatti e numero verde Iren**." (distinguere distributore vs venditore per l'utente). |
| P5 | "contatore del gas" | https://www.papernest.it/luce-gas/contatore/gas/ | 1.0 | **H2 #1**, paragrafo 1, frase "Quando c'è un problema tecnico sulla rete o sul **contatore** del gas…" (sostituzione dell'anchor generico "contatore" attuale L2 con anchor specifico, oppure aggiunta a fianco). |
| P6 | "contatore della luce" | https://www.papernest.it/luce-gas/contatore/luce/ | 1.0 | **H2 #2**, sezione "Distribuzione luce", frase "Per segnalare un guasto sul contatore elettrico…". |
| P7 | "codice POD" | https://www.papernest.it/luce-gas/contatore/luce/pod/ | 1.0 | **H3 "Prima di chiamare"**, paragrafo: aggiungere "Tieni a portata di mano anche il **codice POD** (per i guasti luce) o **PDR** (per il gas)." |
| P8 | "codice PDR" | https://www.papernest.it/luce-gas/contatore/gas/pdr/ | 1.0 | **H3 "Prima di chiamare"**, stesso paragrafo di P7. |
| P9 | "autolettura Iren" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/autolettura/ | 0.85 | **H2 #1**, nuovo paragrafo dopo tabella numeri: "Il numero 800 977 908 non serve solo per i guasti: puoi chiamarlo anche per comunicare l'**autolettura Iren** o presentare un reclamo." |
| P10 | "reclami Iren" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/contatti/reclami/ | 0.90 | Stesso paragrafo di P9, frase successiva: "Per inviare un **reclamo formale**, segui la procedura dedicata." |
| P11 (bonus) | "distributori luce e gas" | https://www.papernest.it/luce-gas/distributori/ | 0.75 | **H2 #2**, frase "Ireti lavora su più territori…" → "A differenza di altri **distributori luce e gas**, Ireti opera in 3 regioni". |
| P12 (bonus) | "Italgas numero verde" | https://www.papernest.it/luce-gas/distributori/italgas/numero-verde-contatti-assistenza/ | 0.90 | **H2 #2 fine** o FAQ (da creare): "Se il tuo distributore non è Ireti ma Italgas, consulta la guida **numero verde Italgas**." (cross-link naturale fra pagine distributori sibling) |

### Cannibalization flags

| # | Issue | Severita |
|---|---|---|
| CA1 | Pagina audit `/luce-gas/distributori/ireti/numero-verde-contatti-assistenza/` vs pagina Iren fornitore `/luce-gas/fornitori-energia-elettrica/iren/contatti/numero-verde/` ("Iren numero verde: tutti i contatti per ricevere assistenza") — entrambe targettano "numero verde Iren/Ireti". Fingerprint overlap 4+ token (numero, verde, iren, contatti, assistenza). | **Medio — rischio cannibalizzazione**. Raccomandazione: differenziare intent (distributore/guasti vs venditore/commerciale) esplicitamente nel title+H1+primo paragrafo e linkarle reciprocamente (vedi P4). |
| CA2 | Link esistente punta a `/iren-2/` invece di `/iren/` | **Critico** (gia in L-C1) |

### Pass 2
Non applicabile: count 2 << 10, gia oltre la soglia di pass 1.

---

## 5. CTA Consistency

### Intent H1
H1: "Numero verde Ireti: guida rapida per guasti e pronto intervento"
**Primary intent: Informare** (guida informativa su come contattare il distributore per emergenze — non e Compare/Attivare/Calcolare).

**Incongruenza intent**: tutte le CTA stock Papernest spingono **Attivare** ("Attiva gratis un'offerta in 5 minuti", "Risparmia in bolletta! Attiva…", "Scegli e trova la tariffa migliore").

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA1 | "Attiva gratis un'offerta in 5 minuti" | btn | Top banner | non specificato |
| CTA2 | Banner copy: "i vostri contratti digitali in 5 minuti con papernest" | testo di supporto | Top | — |
| CTA3 | "Risparmia in bolletta! Attiva con Papernest l'offerta più adatta a te!" | btn heading | Mid | — |
| CTA4 | "Perché pagare di più? Scegli e trova la tariffa migliore per le tue esigenze!" | btn | Bottom | — |
| CTA5 | "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | info text | Bottom | orari |
| CTA6 | "Più di 1 Milione di clienti…" | social proof | Bottom | — |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Mismatch intent**: H1 = Informare (guasti Ireti), CTA top/mid/bottom = Attivare offerta. L'utente su questa pagina cerca un numero di emergenza, non una nuova fornitura. | **Critico** | Sostituire CTA top con "Hai un problema con la bolletta Iren? Chiama 02 94 75 68 03" (compatibile con intent) + mantenere 1 sola CTA soft mid-page. |
| C2 | CTA5 **orari sbagliati** vs live contact page `papernest.it/contact/`: pagina dice "lun-ven 9:00-20:00, sab 9:00-17:00". Ufficiale consulenti: "lun-ven 9:00-20:00, sab 9:00-**17:30**". Ufficiale customer service esistenti: "lun-gio 8:30-21:00, ven 8:30-19:00, sab 9:30-17:30". | **Medio** | Allineare a `contact/` live: consulenti "lun-ven 9:00-20:00, sab 9:00-17:30". |
| C3 | CTA5 **maiuscole errate** "Lunedì", "Venerdì", "Sabato" (giorni sempre minuscoli) + "ed il Sabato" (regola `ed` solo davanti a vocale). | Medio | "dal lunedì al venerdì dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle 17:30". |
| C4 | CTA phone **assente**: la pagina tratta numeri di emergenza Ireti ma NESSUNA CTA propone il numero Papernest 02 94 75 68 03 per consulenza commerciale. L'utente che scopre di aver bisogno di cambiare fornitore resta senza percorso. | Medio | Aggiungere CTA call esplicito con numero Papernest + orari corretti. |
| C5 | CTA2 registro "i **vostri** contratti" vs body "tu" | Basso | Uniformare: "i tuoi contratti digitali in 5 minuti". |
| C6 | CTA density: 4-5 CTA di attivazione su pagina informativa = **over-solicitation** su pagina a basso intento commerciale. | Basso | Ridurre a 1-2 CTA mid/bottom. |
| C7 | CTA4 "Perché pagare di più? Scegli e trova la tariffa migliore" = **marketing aggressivo + superlativo** ("migliore") su pagina che non confronta nulla. | Basso | Sostituire con CTA informativa o eliminare. |

### Verdict CTA
**Misaligned ✗** (Critico C1 + Medio C2-C4)

### Pass 2
Non applicabile: 1 critico + 3 medi gia trovati.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Pillar 5 C1]** CTA intent mismatch: pagina informativa su numeri emergenza Ireti con 4 CTA di attivazione offerta. Sostituire con 1 CTA soft informativa/consulenza.
2. **[Critico — Pillar 4 L-C1]** Link "Gruppo Iren" punta a `/iren-2/` (probabile pagina duplicata non canonica). Sostituire con `/iren/` canonica oppure verificare che `/iren-2/` non sia staging residuo. Impatto SEO diretto.
3. **[Critico — Pillar 2 F3]** Tabella numeri acqua EMR mostra solo `800 038 038` (area Parma) ma Ireti ha numeri distinti per Piacenza (`800 608 070`) e Reggio Emilia (`800 977 910`). Espandere la riga acqua EMR in 3 righe per area. Rischio utente: chiama numero sbagliato in emergenza.
4. **[Medio — Pillar 4]** 2 link in-body vs target 10. Aggiungere minimo 8 link (proposte P1-P10 con posizione esatta nel report). Impatto: rank signal + user journey.
5. **[Medio — Pillar 1 H-S1 + Rewrite YELLOW]** H2 #1 "Numero verde pronto intervento Ireti" kw-stuffing (densita 0.60) + duplica prefix con H2 #2. Rewrite scored: "Pronto intervento Ireti: numeri attivi 24 ore su 24" (ai=0 spam=0 GREEN). Bonus: aggiungere 2 H3 sotto H2 #2 (gerarchia) + FAQ (SEO long-tail).

### Fix aggiuntivi importanti (medi non top-5)

- **[Medio — F2, F13]** Claim fattuali sovradimensionati: "Emilia-Romagna e Piemonte" per luce (reale: Torino, Parma, Vercelli) e "Lombardia … Cremona, Mantova" per acqua (non confermato). Ridimensionare o citare fonte.
- **[Medio — F7]** Centralino 010 5586664 non verificabile su fonti ufficiali. Verificare o rimuovere (fonti alternative citano 02 82956408).
- **[Medio — C-L1, S4]** Stile "la fonte indica/riporta/cita/descrive" ripetuto 4 volte nel H2 #2 = residuo copy-from-source non editoriale. Riscrivere come affermazioni dirette con fonte unica a piè pagina.
- **[Medio — O3, C3]** Orari CTA bottom + giorni della settimana maiuscoli + "ed il" da correggere.

---

*Verdetto finale: **Fix necessari** (borderline verso **Da revisionare**). 3 critici tutti risolvibili con intervento editoriale e fact-check mirato. Gulpease in range e score italiano 4/5 supportano la base linguistica, ma il link count 2/10, l'errore fattuale acqua-EMR e il mismatch CTA richiedono fix obbligatori prima della pubblicazione.*
