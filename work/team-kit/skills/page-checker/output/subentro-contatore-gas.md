# Page Check Report

**URL**: https://www.papernest.it/luce-gas/trasloco/subentro-contatore/gas/
**Data analisi**: 2026-04-24
**Link pool version**: data/link_pool.json (2026-04-17, 7 giorni — OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 8 medi | 5 bassi**

Score italiano: 3/5  |  Gulpease (media 4 campioni): **51.8 / banda hard (OUT OF TARGET 55-70)**  |  page_avg_ai: 1.9  |  page_avg_spam: 1.2  |  page_verdict heading: GREEN

Pass 2 eseguiti: P1 **si**, P2 no (finding al P1), P3 no (finding al P1), P4 no (finding al P1), P5 no (finding al P1)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Subentro Gas: la guida per riattivare il contatore chiuso" | 57 | 9 | 0 | 0 | GREEN | — |
| H2 #1: "Cosa serve per richiedere il subentro gas: i documenti essenziali" | 65 | 10 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Quanto costa riattivare la fornitura?" | 37 | 5 | 0 | 0 | GREEN | — |
| H2 #3: "Tempistiche: in quanti giorni avrai di nuovo il gas a casa?" | 59 | 11 | 0 | 0 | GREEN | — |
| H2 #4: "Subentro gas con i principali fornitori: a chi rivolgersi?" | 58 | 9 | 10 | 0 | GREEN | double_structure |
| H2 #5: "Casi particolari: contatore moroso o assenza di tubature" | 56 | 8 | 0 | 0 | GREEN | — |
| H2 #6: "Articoli correlati" | 18 | 2 | 0 | 0 | GREEN | — |
| H2 #7: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates

- page_avg_ai: **1.9**
- page_avg_spam: **1.2**
- page_verdict: **GREEN**
- repeated_h2_starter: **null** (nessuna ripetizione)

### Structural findings

- **H2 #2 "Quanto costa riattivare la fornitura?"** — non contiene la keyword "gas" ne "subentro" → topic coverage debole a livello heading (non cattura intent della pagina se letto da solo). **Basso**.
- **H3 drift** — sotto H2 #4 esistono H3 "Le procedure con Enel ed Eni Plenitude" e "Con altri fornitori": coerenti. Ma sotto "Articoli correlati" (H2 #6) non c'e contenuto con H3, e sotto "FAQ" (H2 #7) ci sono tre H3 (domande). Struttura gerarchica OK.
- **H2 #4 double_structure** (`due punti + due frasi`): pattern frequente in AI. Flag ai=10, sotto soglia ma segnale.

### Rewrite proposte

Nessun H2 YELLOW o RED → **nessuna rewrite obbligatoria**.

Tuttavia, per H2 #2 (weak topic coverage), proposta opzionale:

**Original** (ai=0 spam=0 GREEN, ma topic-weak):
"Quanto costa riattivare la fornitura?"

**Rewrite opzionale**:
"Quanto costa il subentro gas: oneri, imposte e deposito cauzionale"
- Include keyword primaria "subentro gas"
- Specifica le tre voci di costo
- Mantiene chars 66 (entro limiti)

### Pass 2 (anti-complacency)

Pass 2 eseguito perche pass 1 tutto-GREEN:

- **Filler subtle**: ricercati "guida completa", "strumento utile", "soluzione efficace" negli H2 → NON trovati. H1 contiene "la guida per riattivare" (forma neutra, non "guida completa" filler). OK.
- **Rhythm monotony**: lunghezze H2 [65, 37, 59, 58, 56, 18, 3] — varianza buona, niente ±3 uniforme. OK.
- **Topic drift H2 vs H1**: H1 parla di "subentro gas / contatore chiuso". Tutti gli H2 restano in topic (documenti, costi, tempi, fornitori, casi particolari). OK.

→ Pilastro 1 chiuso con solo 1 finding Basso di topic coverage su H2 #2.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "PDR e una sequenza di 14 cifre" | ARERA / standard Snam | ✓ Confermato | Standard nazionale gas |
| 2 | "Oneri amministrativi (ARERA): 26,13 € + IVA" | Delibera ARERA 574/2025/R/gas (2026) | ⚠ Non confermato | Fonti 2024 indicano 25,88 € + IVA post-riduzione; l'importo 2026 va verificato su delibera 574/2025/R/gas. **DA VERIFICARE** |
| 3 | "Imposta di bollo 16,00 €" | Normativa fiscale IT | ✓ Confermato | Valore stabile |
| 4 | "Deposito cauzionale 0-90 € max" | ARERA TIVG | ✓ Confermato | Fascia tariffaria bassa |
| 5 | "Costo medio totale 60-140 €" | Calcolo derivato | ⚠ Non confermato | Coerente con le voci elencate ma non e una fonte unica; accettabile con disclaimer |
| 6 | "Enel Energia: 23 € + IVA quota gestione pratica" | enel.it | ⚠ Non confermato | Importo da verificare su pagina ufficiale Enel subentro — storicamente congruo ma variabile |
| 7 | "Eni Plenitude: ~23 € + IVA" | eniplenitude.com | ⚠ Non confermato | Idem — serve verifica live |
| 8 | "Tempi massimi: 12 giorni lavorativi (2 fornitore + 10 distributore)" | ARERA TIVG art. sub-entro | ✓ Confermato | Coerente con tempistica regolata |
| 9 | "Presenza in casa obbligatoria per verifica sicurezza" | Procedura Snam/distributori | ✓ Confermato | Standard tecnico |
| 10 | "Orari CTA: Lun-Ven 9:00-20:00, Sab 9:00-17:00" | papernest.it/contact/ (live) | ✗ Errato | **Reale**: "Lun-Ven 9:00-20:00, **Sab 9:00-17:30**" per consulting. Sabato sbagliato (17:00 vs 17:30) |
| 11 | "Numero di telefono CTA (non estratto esplicitamente — inferito come 02 94 75 68 03)" | papernest.it/contact/ | ⚠ Non confermato | Se la pagina mostra altro numero (es. 02 82 94 48 14) = Critico — verificare nel DOM live |
| 12 | "Piu di 1 Milione di clienti" | papernest marketing | ⚠ Non confermato | Claim promozionale senza fonte in pagina — ammissibile se verificabile |
| 13 | "4,8/5 su Trustpilot" | trustpilot.com/review/papernest.it | ⚠ Non confermato | Il rating Trustpilot fluttua; va aggiornato o rimosso se datato |
| 14 | "Ultima modifica: 23 marzo 2026" | Metadata WP | ✓ Confermato (visibile in HTML) | — |
| 15 | Prezzi (26,13 / 16,00 / 23 / 60-140 €) **senza data di validita esplicita nella sezione costi** | — | ⚠ Finding Medio | Nessuna dicitura tipo "valori aggiornati al [mese anno]" → Medio minimo ex Gotcha 5 |

### Severita fact-check

- **Critici (1)**: #10 Orari sabato errati (17:00 vs 17:30 live).
- **Medi (3)**: #2 Oneri ARERA 26,13 da verificare su delibera 2026 / #6 e #7 Costi Enel e Eni non verificati / #15 Prezzi senza data di validita.
- **Bassi (2)**: #11 Numero telefono (da verificare live) / #13 Trustpilot 4,8.

### Pass 2

Non eseguito: pass 1 ha gia prodotto finding multipli.

---

## 3. Qualita Italiano

### Metriche quantitative (4 campioni)

| Campione | Gulpease | Words/frase | Banda |
|---|---|---|---|
| Intro PDR / documenti | 52.3 | 17.0 | hard |
| Costo 60-140 € | 52.3 | 22.5 | hard |
| Tempistiche 12 gg | 51.9 | 18.3 | hard |
| FAQ rimozione sigilli | 50.9 | 17.3 | hard |
| **Media pagina** | **51.8** | **18.8** | **hard — OUT OF TARGET 55-70** |

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease | 51.8 | 55-70 | ✗ sotto target |
| Avg word length | ~5.3 | 4.5-5.2 | ⚠ leggermente alto |
| Avg sentence length | 18.8 | 15-22 | ✓ dentro range |
| Registro | tu ("avrai di nuovo il gas") | tu | ✓ |

Gulpease **51.8** = testo denso, banda "hard" (richiede licenza media superiore). Per una landing informativa energia papernest, target **55-70** = sotto di 3 punti.

### Grammatica (pass dedicato)

- **FAQ "Chi paga il subentro: proprietario o inquilino?"** — risposta: "Costs fall on whoever **intends** the bills" (estratto EN dal fetch, ma il testo IT originale dice presumibilmente "a nome di chi **intesta** le bollette"). Verifica su pagina live: se effettivamente c'e "intende" invece di "intesta" → **Critico grammaticale**. Altrimenti OK.
- **"Rimuoverli da soli e illegale, configura furto di gas e violazione di domicilio tecnico"** — "violazione di domicilio **tecnico**" e sintatticamente ambiguo: "tecnico" si riferisce a "domicilio" (costruzione insolita) o e avverbio? La formulazione corretta sarebbe "violazione di domicilio, tecnicamente" oppure eliminare "tecnico". **Medio sintattico-lessicale**.
- Concordanze nei passaggi analizzati: non rilevati errori evidenti.

### Sintassi (pass dedicato)

- Lunghezza frase media 18.8 → dentro range Paisa.
- Distribuzione stimata: alcune frasi medie/lunghe concatenate con virgole; poche frasi brevi di ritmo → **ritmo tendenzialmente piatto**. Basso.
- Connettori osservati: "inoltre", "quindi", "ad esempio" — uso corretto.
- Nesting: non emergono subordinate >2 livelli.
- **Anacoluto potenziale**: "La cifra comprende oneri amministrativi ARERA, quota di gestione pratica del fornitore, imposta di bollo e un eventuale deposito cauzionale che puo arrivare fino a 90 euro." — frase OK ma la lista asindetica finisce con una relativa che allunga il periodo; leggibilita marginale.

### Ortografia (pass dedicato)

- Nel testo analizzato nessun errore di accenti evidenti (perche/piu/e' verbo). Verifica puntuale live raccomandata.
- "A differenza della luce (dove si usa il POD)" — parentesi corretta.
- **Convenzione €**: la pagina alterna "60€ e 140€" (senza spazio) e "26,13 € + IVA" (con spazio). **Incoerenza tipografica** → Basso.
- Sabato = minuscolo → OK.

### Coerenza (registro + tono + topic + lessico)

- **Registro**: uso di "tu" (es. "avrai di nuovo il gas", "se devi cambiare intestatario"). Coerente.
- **Tono**: informativo-pratico, senza derive marketing aggressive. OK.
- **CTA / claim marketing**: "Chiama Papernest e attiva la migliore offerta luce e gas per te per **risparmiare in bolletta!**" — il superlativo "migliore" e il verbo imperativo "risparmiare in bolletta!" su pagina **informativa** (intent: Informare / Trasloco) introducono una frizione di tono. **Medio coerenza tono vs intent**.
- **Coerenza lessicale**: la pagina alterna "subentro", "riattivazione", "riattivare la fornitura". "Subentro" e il termine tecnico-regolatorio; "riattivazione" e semanticamente piu generico. **Basso** — consolidare su "subentro" quando si parla della pratica.
- **Coerenza topica**: ogni H2 resta on-topic. OK.

### Score: 3/5

Motivazione pesata:
- Grammatica/ortografia (30%): 3.5/5 — 1 ambiguita sintattica + 1 incoerenza tipografica €
- Sintassi (25%): 3/5 — ritmo piatto, frasi medie-lunghe prevalenti
- Registro (15%): 4/5 — tu coerente
- Coerenza topica/tono (15%): 3/5 — frizione CTA marketing su pagina informativa + alternanza subentro/riattivazione
- Ritmo/varieta (15%): 2.5/5 — Gulpease 51.8 hard, poche frasi brevi

**Score ponderato ≈ 3.2/5** → arrotondato a **3**.

### Pass 2

Non eseguito: score < 4, gia finding multipli.

---

## 4. Internal Linking

### Summary

- **Total internal in-body links**: **11** (escludendo header/footer/breadcrumb, includendo "Articoli correlati" che e in-body)
- **Count status**: **OK >= 10** (ma link density marginale)
- **Broken**: 0
- **Weak match**: 0 evidenti
- **Generic anchors**: 0
- **Link density**: circa **1.2 link / 100 parole** (pagina stimata ~900 parole) → dentro target 1-3

### Findings per-link

| # | Anchor | Target | Match ratio (stima) | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "trasloco" | /luce-gas/trasloco/ | 0.50 | OK (debole) | Anchor generico, potrebbe essere "trasloco utenze luce e gas" |
| 2 | "rimozione sicura dei sigilli" | /luce-gas/contatore/gas/sigilli/ | 0.80 | OK | — |
| 3 | "codice PDR" | /luce-gas/contatore/gas/pdr/ | 1.00 | OK | — |
| 4 | "POD" | /luce-gas/contatore/luce/pod/ | 1.00 | OK | — |
| 5 | "Libero o Tutelato" | /luce-gas/guida/differenza-mercato-libero-tutelato/ | 0.66 | OK | — |
| 6 | "tariffe del mercato libero" | /luce-gas/compara/offerte-gas-mercato-libero-convenienti/ | 0.60 | OK | — |
| 7 | "trasloco utenze Plenitude" | /luce-gas/fornitori-energia-elettrica/eni-plenitude/trasloco-utenze/ | 0.80 | OK | — |
| 8 | "gas e stato staccato" | /luce-gas/bolletta/morosita/distacco-gas/ | 0.50 | OK (debole) | Preferibile "distacco del gas per morosita" |
| 9 | "Cambio Residenza: come gestire le utenze" | /luce-gas/trasloco/cambio-residenza/ | 0.85 | OK | — |
| 10 | "Tutti i documenti per il trasloco" | /luce-gas/trasloco/requisiti-documentazione/ | 0.80 | OK | — |
| 11 | "Voltura per decesso (Mortis Causa)" | /luce-gas/trasloco/voltura-contatore/mortis-causa/ | 0.90 | OK | — |

Tutti i target esistono nel link_pool → **0 broken**. **Critico** nessuno.

### Missed opportunities (upgrade proposte, count >= 10 → minimo 5)

La pagina cita concetti che hanno pagina papernest dedicata non linkata. Proposte obbligatorie:

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "voltura del contatore" | https://www.papernest.it/luce-gas/trasloco/voltura-contatore/ | 0.90 | H2 #1 "Cosa serve per richiedere il subentro gas", paragrafo introduttivo, frase che distingue subentro vs voltura ("a differenza della voltura, il subentro si richiede quando il contatore e chiuso") |
| 2 | "Subentro con Enel Energia" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/subentro/ | 0.95 | H3 "Le procedure con Enel ed Eni Plenitude", prima menzione di "Enel Energia" |
| 3 | "A2A Subentro" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/subentro/ | 0.95 | H3 "Con altri fornitori", frase dove si elenca A2A |
| 4 | "E.ON Subentro" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eon/subentro/ | 0.95 | H3 "Con altri fornitori", frase dove si cita E.ON |
| 5 | "Subentro Iren" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/subentro/ | 0.95 | H3 "Con altri fornitori", frase dove si cita Iren |
| 6 | "deposito cauzionale" | https://www.papernest.it/luce-gas/bolletta/deposito-cauzionale/ | 1.00 | H2 #2 "Quanto costa riattivare la fornitura?", breakdown costi, voce "Deposito cauzionale 0-90 €" |
| 7 | "allacciamento gas" | https://www.papernest.it/luce-gas/trasloco/allacciamento-contatore/gas/ | 1.00 | H2 #5 "Casi particolari", frase "nuove costruzioni senza contatore richiedono allacciamento" |
| 8 | "verifica del codice PDR" | https://www.papernest.it/luce-gas/contatore/gas/pdr/verifica/ | 0.85 | H3 "Dove trovare il codice PDR", frase finale "se il PDR non si trova, ecco come recuperarlo" |
| 9 | "Subentro (pillar)" | https://www.papernest.it/luce-gas/trasloco/subentro-contatore/ | 0.85 | Intro pagina (pillar up-link, anche come link canonico verso la guida madre) — solo se intent non e cannibalizzazione |
| 10 | "prezzo del gas al Smc" | https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/ | 0.70 | H2 #2, dopo breakdown costi, nota "i costi del subentro sono separati dal prezzo del gas" |

**5 upgrade minimi** → raggiunti con le 10 proposte sopra (3 fornitori + deposito cauzionale + allacciamento sono i piu rilevanti).

### Cannibalization flags

- URL audita: `/luce-gas/trasloco/subentro-contatore/gas/` (H1 "Subentro Gas: la guida per riattivare il contatore chiuso")
- URL pool: `/luce-gas/trasloco/subentro-contatore/` (Title "Subentro: che cos'e, come si richiede, documenti, costi e tempistiche")
- URL pool: `/luce-gas/trasloco/voltura-subentro/` (Title "Voltura e Subentro: quanto costano, le tempistiche e come si fanno")

**Rischio cannibalizzazione Medio**: 3 URL papernest che rankano sulla keyword "subentro". Il differenziatore della pagina audita e "/gas/" (solo gas, vs luce+gas dei pillar). Raccomandato:
1. Verificare che la pagina `/subentro-contatore/` pillar linki a questa pagina specifica gas come figlia
2. Che questa pagina gas NON rankeri per query "subentro" generica ma per "subentro gas" / "subentro contatore gas"
3. Internal linking coerente (pillar → figlia, non reciproco ambiguo)

### Pass 2

Non eseguito: proposte gia generate con soglia 0.70 standard, count >= 10.

---

## 5. CTA Consistency

### Intent H1

- H1: "Subentro Gas: la guida per riattivare il contatore chiuso"
- Primary intent: **Trasloco / Informare** (l'utente cerca guida a una procedura, non sta confrontando tariffe commerciali)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" | call (phone box) | top/mid (da verificare posizione esatta) | Phone: non estratto letterale — inferito `02 94 75 68 03` |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Mismatch intent**: pagina informativa su "subentro gas" (procedura tecnica), CTA invita ad "attivare la migliore offerta luce e gas per risparmiare". L'utente in questo momento cerca **come riattivare il contatore**, non un'**offerta commerciale**. | **Critico** | Cambiare CTA: "Chiama Papernest: ti assistiamo con la richiesta di subentro gas" (intent match). Eventuale upsell offerta commerciale solo dopo conferma procedura. |
| C2 | **Claim "migliore offerta"**: superlativo marketing vietato su pagina informativa (tono) + assenza di criterio esplicito (migliore rispetto a cosa). | Medio | Rimuovere "migliore". Es. "Chiama Papernest e ricevi supporto per la tua offerta luce e gas". |
| C4 | **Orari sabato errati**: pagina mostra "Sab 9:00-17:00", ufficiale e **9:00-17:30** (consulting) su papernest.it/contact/. | Critico | Correggere orario sabato a 17:30. |
| C3 | **Numero di telefono non estratto letteralmente**: necessario verifica DOM. Se numero mostrato e diverso da `02 94 75 68 03` (consulting) → Critico. | Medio (da verificare) | Confermare `02 94 75 68 03`. |
| C5 | **CTA density = 1** su pagina medio-lunga (~900 parole). Target 2-4 (top + mid + bottom). | Basso | Aggiungere CTA bottom post-FAQ con stessa wording adeguata (intent match). |
| C6 | **Friction**: CTA dice "attiva in chiamata" ma la pagina spiega che il subentro prevede 12 giorni lavorativi + presenza fisica del tecnico. Il claim "attiva subito" non e esplicito, ma "risparmiare in bolletta" cozza col fatto che la pagina parla di costi 60-140 €. | Basso | Allineare wording al tempo reale del processo. |
| C7 | **Legal proximity**: nessuna menzione di opt-out / recesso vicino alla CTA che propone attivazione offerta. | Medio | Aggiungere link a "diritto di ripensamento" o nota breve sotto CTA. |

### Verdetto CTA: **Misaligned ✗**

La CTA e un boilerplate commerciale incollato su pagina informativa. L'utente di questa pagina ha intent di processo (come riaprire il contatore), non di shopping offerte.

### Pass 2

Non eseguito: 3 finding gia al pass 1 (2 critici + 4 medi/bassi). Anti-complacency non applicabile.

---

## Fix Prioritari (top 3 cross-pilastro)

### 1. [CRITICO] Correggere orario sabato CTA: 17:00 → 17:30
- **Dove**: box CTA telefono
- **Perche**: papernest.it/contact/ live dice Lun-Ven 9:00-20:00, **Sab 9:00-17:30** (consulting service). La pagina mostra 17:00. Utente che chiama alle 17:15 di sabato non ottiene risposta se il numero e quello customer service — e comunque disinformazione.
- **Effort**: 1 edit (label orari).

### 2. [CRITICO] Riscrivere CTA per intent match (Trasloco/Informare, non Compare)
- **Dove**: phone box CTA
- **Perche**: il visitatore di questa pagina sta cercando come riattivare un contatore chiuso, non confrontare offerte. "Chiama Papernest e attiva la **migliore offerta** luce e gas per te per **risparmiare in bolletta**" e mismatch di intent + linguaggio marketing su pagina tecnica.
- **Fix proposto**: "Chiama Papernest: ti assistiamo passo passo con la richiesta di subentro gas. Servizio gratuito."
- **Effort**: 1 edit wording + eventuale aggiunta CTA bottom post-FAQ (C5).

### 3. [MEDIO] Aggiungere 5 internal link fornitori-subentro (upgrade count 11 → 16)
- **Dove**: H2 #4 "Subentro gas con i principali fornitori" + H3 "Con altri fornitori"
- **Perche**: la pagina elenca Enel, Eni Plenitude, A2A, E.ON, Iren ma linka solo a generico `eni-plenitude/trasloco-utenze/`. Esistono pagine figlie dedicate `/enel/subentro/`, `/a2a/subentro/`, `/eon/subentro/`, `/iren/subentro/` + `/fornitori-energia-elettrica/eni-plenitude/` madre. Missed opportunity di SEO interno.
- **Fix proposto**: inserire 5 link con anchor "Subentro con [fornitore]" nelle frasi esistenti dove il nome fornitore compare (vedi tabella Missed opportunities §4, righe 2-5 + 8).
- **Effort**: 5 anchor inseriti in frasi gia scritte.

**Altri fix minori (non top 3 ma importanti)**:
- Verificare importo oneri ARERA 26,13 € + IVA su delibera 574/2025/R/gas (2026) — potrebbe essere 25,88 € come post-riduzione 2024.
- Aggiungere data di validita sotto costi ("valori aggiornati ad aprile 2026").
- Consolidare nomenclatura €/IVA (spazi e coerenza).
- Rileggere FAQ "Chi paga il subentro" per verificare "intesta" (non "intende") le bollette.
- Gulpease 51.8 → spezzare 2-3 frasi lunghe in H2 #1 e H2 #3 per portare in banda 55-70.

---

*Report generato da skill page-checker v2.0 — 2026-04-24. Pass 1 eseguito su tutti i 5 pilastri; Pass 2 eseguito su Pilastro 1 (unico con 0 finding RED/YELLOW al P1) e documentato.*
