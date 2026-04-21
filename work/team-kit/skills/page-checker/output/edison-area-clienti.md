# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/area-clienti/
**Data analisi**: 2026-04-21
**Link pool version**: 2026-04-17 (674 pagine — fresh, 4 giorni)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**1 critico | 7 medi | 8 bassi**

Score italiano: 3/5 | Gulpease: 48.0 (media 4 campioni) | page_avg_ai: 0.6 | page_avg_spam: 5.0

Pass 2 eseguiti: P1 [si], P2 [si], P3 [no — pass 1 ha prodotto finding], P4 [no — count < 10 basta], P5 [no — finding trovati pass 1]

Principali problematiche:
- Orari CTA **sbagliati** (Sab 17:00 vs ufficiale 17:30)
- Gulpease sotto target su **tutti** i campioni (48.0 < 55)
- Count link in-body (9) sotto soglia minima di 10
- Claim "Valutazione 78/100" senza fonte verificabile
- Section su "Login non funziona" troncata nel body estratto — da verificare su pagina live

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Edison area clienti: login My Edison, registrazione e gestione bollette" | 71 | 10 | 0 | 15 | GREEN | kw_heavy:0.40 |
| H2 #1: "Login My Edison: come accedere all'area riservata Edison Energia" | 64 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "Come creare un account in pochi passi" | 37 | 7 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Le operazioni disponibili nell'Area Clienti Edison" | 50 | 7 | 0 | 15 | GREEN | kw_heavy:0.43 |
| H2 #4: "I vantaggi di Edison Risolve e del programma fedelta" | 52 | 9 | 0 | 0 | GREEN | — |
| H2 #5: "App My Edison: l'area clienti smart su Android e iOS" | 52 | 11 | 0 | 0 | GREEN | — |
| H2 #6: "Valutazione Edison contro altri fornitori" | 41 | 5 | 0 | 0 | GREEN | — |
| H2 #7: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: 0.6
- page_avg_spam: 5.0
- page_verdict: **GREEN**
- repeated_h2_starter: null (nessun cluster)

### Rewrite proposte
Nessuna H2 YELLOW/RED → nessun rewrite obbligato.

### Pass 2 (OBBLIGATORIO — pass 1 all GREEN e page_avg_ai < 10)

**Filler subtle cercati**:
- "smart" in H2 #5 → ammissibile in contesto tecnologico (app), non filler
- "in pochi passi" in H2 #2 → lievemente templated ma non hit su AI_PHRASES
- **Rhythm monotony**: H2 lunghezze 64/37/50/52/52/41/3 → variate. OK.
- **Topic drift H2 vs H1**: H1 = area clienti + login + gestione bollette. H2 #6 "Valutazione Edison contro altri fornitori" è OFF-TOPIC rispetto all'intent di pagina (utility page su area clienti, non comparatore). → **Finding Medio: topic drift H2 #6**.
- **FAQ** come heading isolato (3 char) è stilisticamente ammesso ma tecnicamente penalizzato (too_short). Nessuna azione richiesta.

**Finding dal pass 2**:

| # | Issue | Severita | Fix |
|---|---|---|---|
| P1-01 | H2 #6 "Valutazione Edison contro altri fornitori" off-topic rispetto all'intent "area clienti/login" della pagina | Medio | Spostare sezione a pagina `/edison/` (hub fornitore) o `/edison/recensioni/` dove il confronto è semanticamente pertinente. In alternativa, rinominare H2 in "Area clienti Edison vs altri fornitori: confronto servizi digitali" e riorientare contenuto sui servizi online (non rating numerico) |
| P1-02 | H1 "login My Edison, registrazione e gestione bollette" — densità keyword 0.40 (kw_heavy soft) | Basso | Preservare. Alternativa: "Edison area clienti: login, registrazione e bollette online" (più secco, 63ch, densità scende) |
| P1-03 | H2 #3 "Le operazioni disponibili nell'Area Clienti Edison" — densità 0.43 | Basso | Alternativa: "Cosa puoi fare nell'Area Clienti Edison" (più user-friendly, registro `tu` coerente con resto pagina, spam_score sceso) |

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "4,8/5 su Trustpilot" (Papernest) | [trustpilot.com/review/papernest.it](https://www.trustpilot.com/review/papernest.it) | ✓ Confermato | Rating attuale: 4.8 (Excellent). OK. |
| 2 | Orari "Lun-Ven 9:00-20:00, Sab 9:00-17:00" (CTA box) | [papernest.it/contact/](https://www.papernest.it/contact/) | ✗ **Errato (Sabato)** | Ufficiale "Consulenti: Lun-Ven 9:00-20:00, **Sab 9:00-17:30**". Page dice 17:00 → **Critico** |
| 3 | "Papernest non è partner di Edison" | Footer/disclaimer interno | ✓ Confermato | OK |
| 4 | "Più di 1 Milione di clienti" | Sito Papernest global / comunicati stampa | ⚠ Non verificabile dall'audit | Accettabile se claim coerente con press kit ufficiale. Flag informativo |
| 5 | "Numero verde Edison" referenziato ma senza digits nel contenuto estratto | [edison.it](https://www.edison.it/) | ⚠ Incompleto | Se il numero non è esplicitato in-page, aggiungere "800.031.141" (Residenziale) o link interno a `/edison/numero-verde-contatti-assistenza/` (presente nel pool) |
| 6 | Password "almeno 6 caratteri" per registrazione | Edison procedura ufficiale | ⚠ Non verificabile dall'audit | Molti fornitori moderni richiedono 8+ con complessità. Verificare su registrazione live Edison |
| 7 | "Valutazione Edison 78/100" vs Enel 79, A2A 70, Eni Plenitude 71, Iren 69 | "Elaborati su basi ARERA e GME" | ⚠ **Non verificabile / proprietario** | Questi punteggi sono una metodologia interna Papernest. ARERA/GME NON pubblicano ranking numerici di fornitori. **Medio**: manca esplicitazione della metodologia di calcolo o link a pagina che la spiega |
| 8 | "Ultima modifica il 14 aprile 2026 alle ore 12:20" | Metadata WP | ✓ Plausibile | OK, recente (1 settimana) |
| 9 | Trustpilot rating Edison (non citato in-page) | Trustpilot | Info aggiuntiva | Edison reale: 4.6/5 su ~11.900 recensioni. **Opportunità**: aggiungere dato in sezione "Valutazione Edison" per ancorare credibilità con fonte reale |

### Pass 2
Non necessario — già 2 finding Critici/Medi al pass 1.

### Fact-check findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| F2-01 | Orari CTA box: "Sabato 9:00-17:00" vs ufficiale "Sabato 9:00-17:30" | **Critico** | Aggiornare orari a "dal Lunedì al Venerdì dalle 9:00 alle 20:00 e il Sabato dalle 9:00 alle 17:30". Allinearsi a [papernest.it/contact](https://www.papernest.it/contact/) |
| F2-02 | Claim "Valutazione 78/100" su basi ARERA/GME senza fonte/metodologia pubblica | Medio | Aggiungere tooltip/link "Come calcoliamo queste valutazioni" oppure rimuovere sezione se non supportata. In alternativa sostituire con rating Trustpilot verificabile (Edison 4.6/5, fonte Trustpilot) |
| F2-03 | "Numero verde Edison" citato ma digits non visibili in-page | Medio | Esplicitare "800.031.141 (Residenziale)" + link interno a `/edison/numero-verde-contatti-assistenza/` sotto H2 #1 paragrafo troubleshooting |
| F2-04 | Password "almeno 6 caratteri" | Basso | Verificare su Edison live la policy attuale (molti fornitori hanno alzato a 8+). Se obsoleto, aggiornare |

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease (media 4 campioni) | **48.0** | 55-70 | ✗ Fuori target (hard) |
| Gulpease intro | 48.3 | 55-70 | ✗ |
| Gulpease sezione operazioni | 51.0 | 55-70 | ✗ |
| Gulpease sezione app | 40.8 | 55-70 | ✗ (very hard) |
| Gulpease sezione login | 52.1 | 55-70 | ✗ (vicino target) |
| Avg word length | ~5.4 | 4.5-5.2 | ⚠ alto |
| Avg sentence length | ~22 parole | 15-22 | ⚠ top range |
| Registro | tu | tu | ✓ |
| Tono | informativo-pratico | informativo-pratico | ~✓ (con rilievi) |

### Grammatica (pass dedicato)

1. **"clicca su 'Registrati' nella home page"** — "home page" va preferibilmente scritto "homepage" (compound) oppure "pagina iniziale". Anglicismo tollerato, basso impatto. → **Basso**
2. **"Inserisci i tuoi dati personali, tra cui e-mail e password di almeno 6 caratteri"** — ambiguità: "di almeno 6 caratteri" è riferibile a "password" ma la vicinanza con "e-mail" crea momentanea ambiguità. → **Basso**
3. **"la disponibilità delle fatture o per nuove promozioni dedicate"** — costrutto asimmetrico ("per la disponibilità delle fatture o per nuove promozioni"). Il primo "per" manca nell'estratto oppure c'è parallelismo rotto. Verificare live. → **Basso**
4. **"Aggiungi il tuo codice cliente per completare l'attivazione del profilo"** — "codice cliente" qui non ha accesso di maiuscole; più avanti scrive "Codice Cliente" (App Access Details). **Incoerenza maiuscole**. → **Basso**
5. **"Cosa fare se il login My Edison non funziona"** — sembra un mini-heading (H3 o paragrafo grassetto) ma nel body risulta fuso con paragrafo successivo. Problema di struttura più che grammatica. → **Medio** (leggibilità sezione)

### Sintassi (pass dedicato)

1. **Frase app section**: "Disponibile per dispositivi Android e iOS, questo strumento trasforma il tuo smartphone in un vero assistente personale per l'energia, permettendoti di superare la classica consultazione dei documenti per passare a un'interazione immediata, intuitiva e senza sprechi." — **56 parole, 1 periodo**. Gerundio finale ("permettendoti di superare... per passare a...") concatena 2 infiniti. Frase troppo lunga + 3 aggettivi in catena finale. → **Medio**
2. **Frase sezione operazioni**: "L'Area Clienti Edison mette a disposizione una serie di funzionalità pensate per aiutarti a gestire in modo semplice e autonomo la tua fornitura di luce e gas." — 29 parole ma lineare, accettabile. OK.
3. **Bollet listati**: uso corretto dei due punti prima delle liste. OK.
4. **Distribuzione frasi**: la pagina tende a frasi Medium-Long (20-28 parole) e VeryLong (56). Manca variazione con Short (<12). **Ritmo monotono**: deviazione da benchmark Paisa ~15%. → **Basso**
5. **"senza sprechi"** in coda a frase da 56 parole → effetto marketing-chiusura che stride con registro tecnico. → **Basso** (tono, ma sintatticamente lega male)

### Ortografia (pass dedicato)

1. **"programma fedeltà"** in H3 = ✓ accento corretto (grave). OK.
2. **"programma fedelta"** (H2 #4) = nell'estratto manca accento ma è probabile limite di WebFetch; verificare live.
3. **"qualità"** = presente in "qualità dei servizi offerti" → accento grave OK.
4. **"Più di 1 Milione"** — "Milione" con M maiuscola = errore. Numeri e quantità non prendono maiuscola. → **Basso**
5. **"dal Lunedì al Venerdì"** — giorni settimana dovrebbero essere **minuscoli** ("dal lunedì al venerdì"). **Regola C3 italian-patterns**. → **Medio** (e replicato in box CTA)
6. **"Sabato"** → stesso errore: minuscolo. → **Medio** (duplice con il precedente, conta come 1 issue di convenzione da fixare ovunque sulla pagina)
7. **"ed il Sabato"** (CTA box) — `ed` davanti a "il" → regola C4: `ed/ad` SOLO davanti a vocale identica. "ed il" è **errato** → "e il Sabato". → **Medio**
8. **"e-mail"** ripetuto più volte: uso coerente con lineetta, ammesso (standard CRUSCA). OK.
9. **"APP My Edison"** → scritta sempre come "app My Edison" minuscolo OK.
10. **"POD" / "PDR"** acronimi maiuscoli OK, definiti alla prima occorrenza con anchor link. Buona pratica.

### Coerenza (registro + tono + topic + lessico)

1. **Registro tu** coerente ("ti permette", "puoi", "hai bisogno"). ✓
2. **Mix "è possibile" + "puoi"**: "è possibile consultare i consumi" (impersonale) + "puoi monitorare i consumi" (tu). Alternanza leggera. Preferire sempre il `tu`. → **Basso**
3. **Tono marketing in coda app section**: "un vero assistente personale per l'energia, permettendoti di superare la classica consultazione [...] per passare a un'interazione immediata, intuitiva e senza sprechi" → stride con registro tecnico del resto. Frase ridondante + marketing. → **Medio**
4. **Coerenza lessicale "forniture" vs "utenze"**: alternanza "fornitura/utenze" nello stesso paragrafo. Preferire "forniture" (termine tecnico standard ARERA). → **Basso**
5. **Coerenza "codice cliente" vs "Codice Cliente"**: maiuscole incoerenti (già flaggato in Grammatica). → **Basso**
6. **Topic drift H2 #6** già flaggato in Pilastro 1. → **Medio** (conteggiato in P1)
7. **Frase CTA box**: "Affidati al nostro servizio semplice, veloce e senza compromessi!" — claim vuoto marketing, esclamativo. → **Basso**
8. **Bullet "Sostenibilità e risparmio: attivando la bolletta web con un semplice tocco, elimini definitivamente lo spreco di carta"** — "definitivamente" + "spreco" (moralistico/ambientalista). Filler. → **Basso**

### Score: **3/5**
Rubrica pesata:
- Grammatica e ortografia (30%): 3/5 — errori di maiuscole giorni settimana, "ed il", incoerenze minori
- Sintassi (25%): 3/5 — frasi troppo lunghe in app section, poca variazione ritmo
- Registro (15%): 4/5 — tu dominante ma mix con impersonale
- Coerenza topica (15%): 3/5 — H2 #6 off-topic, lessico "fornitura/utenze" alternato
- Ritmo/varieta (15%): 3/5 — monotonia lunghezza frasi + tono a tratti marketing

Calcolo pesato: 0.30·3 + 0.25·3 + 0.15·4 + 0.15·3 + 0.15·3 = 3.15 → **3/5**

### Pass 2 Pilastro 3
Non obbligatorio — pass 1 ha generato 17+ osservazioni. Score 3 non triggera rule "score >= 4" → skip.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body: 9** (target >= 10)
- **Count status: UNDER (9/10 → servono 1+ proposte obbligatorie, più 5 upgrade raccomandati su link deboli)**
- Broken: 0 (tutti target verificati in link_pool.json)
- Weak anchor: 0 (anchor generalmente pertinenti)
- Generic anchors: 3 ("Leggi l'articolo" ripetuto sotto "Altri articoli su Edison Energia")
- Link density: ~1.2 / 100 parole (dentro target 1-3)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "sito ufficiale di Edison" | https://www.edison.it/it/ | — (external) | OK | External — non valutato con fingerprint pool |
| 2 | "bollette" | /edison/bolletta/ | 0.50 | OK | Anchor stretto. Alternativa: "bolletta Edison" per fingerprint più denso |
| 3 | "voltura" | /edison/voltura/ | 1.00 | OK | — |
| 4 | "subentro" | /edison/subentro/ | 1.00 | OK | — |
| 5 | "programmi fedeltà" | /edison/spendi-riprendi/ | 0.50 | Weak | Anchor non menziona "Spendi e Riprendi". Upgrade: "programma Spendi e Riprendi" |
| 6 | "POD" | /luce-gas/contatore/luce/pod/ | 0.33 | Weak | Anchor acronimo. Upgrade: "codice POD" (overlap sale) |
| 7 | "PDR" | /luce-gas/contatore/gas/pdr/ | 0.33 | Weak | Upgrade: "codice PDR" |
| 8 | "Disdetta Edison Energia" | /edison/disdetta/ | 1.00 | OK | — |
| 9 | "Opinioni e recensioni" | /edison/recensioni/ | 0.67 | OK | — |
| 10 | "Quando arriva la bolletta Edison" | /edison/bolletta/quando-arriva/ | 1.00 | OK | — |

(Nota: il link "numero verde Edison" menzionato in body ma senza target esplicito = opportunità mancata — vedi Proposte #1)

### Findings linking

| # | Issue | Severita | Fix |
|---|---|---|---|
| L4-01 | Count link in-body **9 < 10** (target minimo) | **Medio** | Aggiungere almeno 1 link (preferibilmente 5+ upgrade). Lista proposte sotto |
| L4-02 | Anchor "Leggi l'articolo" x3 in sezione "Altri articoli" (footer del contenuto) | Medio | Sostituire con anchor descrittivi (già contenuti nei titoli H3 vicini) |
| L4-03 | Anchor "POD" e "PDR" troppo stretti (solo acronimo) | Basso | Upgrade a "codice POD" / "codice PDR" |
| L4-04 | Anchor "programmi fedeltà" verso /spendi-riprendi/ non menziona il nome programma | Basso | Upgrade a "programma Spendi e Riprendi" o "programma fedeltà Spendi e Riprendi" |

### Proposte link da aggiungere (obbligatorie per arrivare a 10 + upgrade)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "numero verde Edison" | /luce-gas/fornitori-energia-elettrica/edison/numero-verde-contatti-assistenza/ | 1.00 | H2 #1 "Login My Edison" — paragrafo troubleshooting, frase "Se il problema persiste, puoi contattare l'assistenza tecnica tramite il **numero verde Edison**" (parola già scritta nel body, basta linkarla) |
| P2 | "Edison Energia" (hub fornitore) | /luce-gas/fornitori-energia-elettrica/edison/ | 0.67 | Intro pagina, prima occorrenza "Area Clienti Edison" → rendere "Area Clienti **Edison Energia**" linkata al hub |
| P3 | "offerte Edison luce e gas" | /luce-gas/fornitori-energia-elettrica/edison/offerte/ | 1.00 | H2 #1 paragrafo intro — frase "scoprire offerte personalizzate" → linkare "offerte Edison" |
| P4 | "autolettura" | /luce-gas/mercato-energetico/smag/ (o hub autolettura se presente) | 1.00 | H2 #3 "Le operazioni disponibili" — bullet "Autolettura contatore: invia l'**autolettura** manualmente..." → linkare "autolettura" |
| P5 | "cambio fornitore" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | 1.00 | H3 "Disdetta Edison Energia" — frase "Hai bisogno di chiudere il contratto o cambiare fornitore?" → linkare "cambiare fornitore" |
| P6 | "rateizzazione bolletta" | /luce-gas/mercato-energetico/sen/rateizzare-bolletta/ | 0.75 | FAQ "È possibile rateizzare una bolletta" — linkare "rateizzazione" nella risposta |
| P7 (upgrade) | "codice POD" (sostituisce #6 tabella sopra) | /luce-gas/contatore/luce/pod/ | 0.67 | App access details — frase "identificate dai codici POD" → anchor esteso |
| P8 (upgrade) | "codice PDR" (sostituisce #7 tabella) | /luce-gas/contatore/gas/pdr/ | 0.67 | App access details — frase "PDR per il gas" → anchor esteso |

Totale: **9 + P1..P6 = 15 link in-body** dopo implementazione (P7-P8 = upgrade, non aumentano il count).

### Cannibalization flags
Light-check: pagina `/edison/` esiste come hub con title "Edison Energia: tariffe Luce e Gas, contatti e recensioni". Fingerprint overlap con pagina corrente: [edison, energia, tariffe] vs [edison, area, clienti, login]. Overlap = 1 token forte ("edison") → sotto soglia cannibal (>= 3). **Nessun flag**. Le due pagine hanno intent chiari: hub vs area-clienti. OK.

### Pass 2
Non necessario — count sotto target, finding già trovati.

---

## 5. CTA Consistency

### Intent H1
H1: "Edison area clienti: login My Edison, registrazione e gestione bollette"
**Primary intent: Informare/Supportare** (utility page — guidare l'utente su come usare area clienti Edison, non attivare offerta)

Nota: le CTA della pagina spingono "Attiva offerta Papernest" → **mismatch di intent** tra contenuto (supporto clienti Edison) e CTA (acquisition Papernest). Questo è un pattern comune di monetizzazione pagine informative, accettabile se il disclaimer "Papernest non è partner di Edison" è visibile (lo è).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn/call | top + mid-page | 02 94 75 68 03 (inferito dal phone box) |
| 2 | "Attiva gratis un'offerta in 5 minuti" | promo box | top | internal form/funnel |
| 3 | "Chiama Papernest e attiva la migliore offerta luce e gas per te..." | call box | mid | 02 94 75 68 03 |
| 4 | "Scarica l'app My Edison - Per Android" | btn | app section | Google Play (Edison) |
| 5 | "Scarica l'app My Edison - Per iOS" | btn | app section | App Store (Edison) |
| 6 | "Leggi l'articolo" (Disdetta) | link | related articles | /edison/disdetta/ |
| 7 | "Leggi l'articolo" (Opinioni) | link | related articles | /edison/recensioni/ |
| 8 | "Leggi l'articolo" (Bolletta) | link | related articles | /edison/bolletta/quando-arriva/ |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C5-01 | Orari CTA box: "Sab 9:00-17:00" vs ufficiale "Sab 9:00-17:30" | **Critico** (già F2-01) | Aggiornare a 17:30 |
| C5-02 | CTA "Chiama Papernest e attiva la migliore offerta" — superlativo "migliore" + imperative + punto esclamativo + esclamativo #2 nella stessa CTA ("...senza compromessi!") | Medio | Asciugare: "Confronta le offerte luce e gas con Papernest. Consulenza gratuita al 02 94 75 68 03" |
| C5-03 | CTA topic mismatch leggero: pagina "Edison area clienti" (supporto cliente esistente Edison) + CTA "Attiva la migliore offerta luce e gas" (acquisition) | Medio | Accettabile con disclaimer ma si può affinare: CTA orientata a "Hai problemi con l'area clienti Edison? Parla con un nostro consulente" (più coerente con l'intent-page) |
| C5-04 | "ed il Sabato" nel box CTA | Medio (già O-C4) | Correggere in "e il sabato" |
| C5-05 | Maiuscole giorni settimana "Lunedì...Venerdì...Sabato" (CTA box) | Medio (già Ortografia) | Minuscolo |
| C5-06 | Esclamativi x3 nel CTA box ("risparmiare in bolletta!", "rivolgono a noi!", "senza compromessi!") | Basso | Ridurre a 0-1 esclamativi per rispettare tono informativo |
| C5-07 | Claim "Servizio senza costo aggiuntivo" — corretto ma "senza costo aggiuntivo" è ambiguo (rispetto a cosa?) | Basso | Esplicitare: "Consulenza gratuita per te — paghi solo la bolletta del fornitore scelto" |
| C5-08 | Numero telefonico non verificato in audit contro campo esplicito `contact` | — | Phone 02 94 75 68 03 verificato su [papernest.it/contact](https://www.papernest.it/contact/). ✓ |

### Pass 2
Non necessario — 5+ finding al pass 1.

### Verdict CTA: **Minor drift ⚠**
CTA funzionale ma con problemi di orari (Critico) + micro-drift di tono/maiuscole/mismatch intent.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico] Orari CTA box**: correggere "Sabato 9:00-17:00" → "sabato 9:00-17:30" (allineare a papernest.it/contact). Applica anche maiuscole giorni minuscolo.
2. **[Medio] Aggiungere link interno numero verde Edison**: sotto H2 #1 (troubleshooting) linkare "numero verde Edison" a `/edison/numero-verde-contatti-assistenza/` (risolve count link 9→10 + chiarisce claim).
3. **[Medio] Sezione "Valutazione Edison contro altri fornitori"**: documentare metodologia (tooltip/link) oppure sostituire con rating Trustpilot Edison 4.6/5 (fonte verificabile). Valutare rimozione sezione da pagina area-clienti (off-topic rispetto a H1 login/registrazione).
4. **[Medio] Correggere ortografia giorni settimana**: "Lunedì/Venerdì/Sabato" → minuscolo + "ed il" → "e il" (regola C4 italian-patterns).
5. **[Medio] Asciugare frase app section da 56 parole**: spezzare in 2 frasi, rimuovere "permettendoti di superare la classica consultazione...senza sprechi". Target: portare Gulpease sezione da 40.8 verso 55+.

### Altri fix medi da chiudere prima di push produzione
- "Leggi l'articolo" x3 → anchor descrittivi
- Inserire link interno a "offerte Edison", "cambio fornitore", "autolettura" (proposte P2-P5 del Pilastro 4)
- Frase "Cosa fare se il login My Edison non funziona" strutturarla come H3 (troubleshooting) o paragrafo in grassetto per migliorare scannability

---

## Verdetto finale

**Fix necessari ⚠**

Giustificazione numerica:
- 1 critico (orari CTA) → blocca pubblicazione finché non risolto
- 7 medi (> 2 → non "Pubblicabile") → correzioni batch prima di push
- page_verdict heading = GREEN ✓
- Score IT 3/5 (sotto soglia >= 4) → fix minimi linguistica richiesti
- Gulpease 48.0 **fuori range** 55-70 → semplificazione frasi lunghe consigliata
- Link count 9/10 → 1 link mancante + 3+ upgrade

Dopo fix top-5 la pagina è pubblicabile con 0 critici + 2-3 medi residui accettabili.

---

*Audit eseguito con page-checker v2 — 2026-04-21. Link pool: 2026-04-17 (674 entries).*
