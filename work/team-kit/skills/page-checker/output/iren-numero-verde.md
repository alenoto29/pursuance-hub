# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/contatti/numero-verde/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni — OK, non stale)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**1 critico | 5 medi | 5 bassi**
Score italiano: 3.5/5  |  Gulpease medio (campioni clean): 52.2  |  page_avg_ai: 1.2  |  page_avg_spam: 0.0

Pass 2 eseguiti: P1 si, P2 no (finding pass 1 trovati), P3 no, P4 no, P5 no

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Iren numero verde: tutti i contatti per ricevere assistenza" | 59 | 9 | 0 | 0 | GREEN | — |
| H2 #1: "I numeri verde di Iren per assistenza sulla fornitura" | 53 | 9 | 0 | 0 | GREEN | — |
| H2 #2: "Quando conviene chiamare il centralino per trovare un operatore disponibile?" | 76 | 10 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Iren gestione rifiuti: i contatti per Ambiente e TARI" | 53 | 9 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 1.2
- page_avg_spam: 0.0
- page_verdict: GREEN
- repeated_h2_starter: null

### Pass 2 (anti-complacency — pass 1 all-GREEN)

- **Filler subtle**: nessuna phrase da shortlist ("strumento utile", "guida completa", "soluzione efficace") negli H2. OK.
- **Rhythm monotony**: H2 lengths 53/76/53 — H2 #2 outlier per 23 char. Varieta adeguata.
- **Topic drift H2 vs H1**: H1 parla di "numero verde Iren" / "contatti". H2 #3 "gestione rifiuti: Ambiente e TARI" — **drift parziale**: la TARI/rifiuti e concettualmente distante dal core "numero verde luce/gas". Finding **Basso** (H1-1): valutare se scorporare la sezione rifiuti su pagina dedicata o rinominare H1 piu ampio ("contatti Iren").

### Grammatica heading

- H2 #1: "I numeri **verde** di Iren" — **Basso** (H2-1): concordanza numero. Corretto "i numeri **verdi** di Iren". Singolare "verde" invariato e tollerato in brand-speak, ma italiano standard richiede accordo.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde 800.969.696 (rete fissa) | irenlucegas.it/assistenza/contatti | ✓ | Confermato |
| 2 | 011.022.033 (cellulare/estero) | irenlucegas.it | ✓ | Confermato |
| 3 | Orari servizio clienti Lun-Ven 8-20, Sab 8-13 | irenlucegas.it | ✓ | Confermato |
| 4 | 800.255.533 guasti teleriscaldamento h24 | irenlucegas.it | ✓ | Confermato |
| 5 | 800.909.668 "per la connettivita internet" | irenlucegas.it | ⚠ | **Claim incompleto**: ufficiale separa supporto tecnico (Lun-Sab 8-20) da amministrativo (Lun-Ven 8-20). Pagina semplifica e riporta orari misti. Finding **Medio** (F-1) |
| 6 | 800.608.060 autolettura 24/7 unificato | irenlucegas.it (confermato anche da comparatori) | ✓ | Confermato |
| 7 | Numeri regionali 800.012.305 (Emilia), 800.085.335 (Piemonte) "obsoleti" | fonti multiple | ⚠ | Da verificare data di dismissione — non datata in pagina. Finding **Basso** (F-2): aggiungere "dal [anno]" |
| 8 | 800.979.797 Maggior Tutela Parma/Sanremo/Torino | fonti comparatori + Iren | ⚠ | Confermato il numero; perimetro geografico esatto da ri-verificare su fonte primaria (la pagina cita solo 3 citta) — **Basso** (F-3) |
| 9 | Partner diretto Iren + "4,8/5 su Trustpilot" (CTA box) | papernest trustpilot | ⚠ | Score Trustpilot dinamico senza data → **Medio** (F-4): aggiungere data snapshot o rimuovere numero specifico |
| 10 | "Piu di 1 Milione di clienti" (CTA box) | no fonte citata | ⚠ | Claim non datato/sourced → **Basso** (F-5) |
| 11 | Partner "diretto" di Iren | no fonte | ⚠ | Claim commerciale forte, serve link/disclaimer → **Medio** (F-6) |

---

## 3. Qualita Italiano

### Metriche quantitative (campioni puliti, esclusi frammenti con numeri .punteggiati che spezzano le frasi)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease intro (con numeri) | 99.2 | 55-70 | artefatto (numeri spezzati come frasi) |
| Gulpease sez. 1 body | 51.6 | 55-70 | ⚠ hard |
| Gulpease centralino | 47.0 | 55-70 | ⚠ hard |
| Gulpease rifiuti | 46.9 | 55-70 | ⚠ hard |
| Gulpease maggior tutela | 63.1 | 55-70 | ✓ OK |
| **Media clean (4 campioni reali)** | **52.2** | 55-70 | ⚠ sotto target |
| Registro | tu | tu | ✓ |

### Grammatica (pass dedicato)

- **I-1 Medio**: H2 #1 "I numeri **verde**" — concordanza singolare/plurale (vedi H2-1). Applicare anche a "I numeri verde di Iren" nel testo sotto H2 #1 se ripetuto.
- **I-2 Basso**: sotto H2 #1 elenco "Modifica dell'offerta: ricevi consulenza e **cambiare** la tariffa" — infinito incoerente dopo "ricevi". Correggere in "ricevi consulenza **per cambiare** la tariffa" o "consulenza per cambiare".
- **I-3 Basso**: "domandare il duplicato" — dopo "richiedere informazioni" il parallelismo infinito stona (la voce precedente e "richiedi": mantenere imperativo 2° persona: "**richiedi** il duplicato").

### Sintassi (pass dedicato)

- **Nesting ok**: non rilevati periodi > 2 livelli subordinazione.
- **I-4 Basso**: bullet list sotto H2 #1 — 6 punti con struttura identica "termine: imperativo...". Ritmo monotono (AI signal strutturale minore). Variare 1-2 item con frase piu discorsiva.

### Ortografia (pass dedicato)

- **I-5 Basso**: "priorita d'attesa" — termine inusuale; piu naturale "la priorita nella coda di attesa" o "la tua posizione in coda".
- Accenti: `più`, `così`, `è` corretti (sample checked).
- `po'` non presente.
- Nessun `un'altro` / `un'` maschile rilevato.

### Coerenza (registro + tono + topic + lessico)

- **Registro tu**: coerente nell'intera pagina. OK.
- **I-6 Basso**: lessico "numero verde" vs "numero" vs "linea" alternati senza sistema. Preferire "numero verde" quando e effettivamente 800, "numero" generico negli altri casi.
- **Topic drift**: vedi H1-1 sopra (sezione TARI/rifiuti non centrale al numero verde luce/gas).

### Score: 3.5/5

Motivazione (rubrica pesata): grammatica 3/5 (30% → 0.9), sintassi 4/5 (25% → 1.0), registro 5/5 (15% → 0.75), coerenza 3/5 (15% → 0.45), ritmo 3/5 (15% → 0.45) = **3.55/5**.

Pass 2 non eseguito: score < 4, non richiesto dall'anti-complacency.

---

## 4. Internal Linking

### Summary
- **Total internal in-body links rilevati: 1** (href `/iren/contatti/` anchor "Contatti")
- **Count status: UNDER (1/10 — servono almeno 9 proposte con posizione esatta)**
- Broken: 0 | Weak match: 0 | Generic anchors: 0
- Link density: ~0.15/100 parole (sotto target 1-3)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Contatti" | /iren/contatti/ | 1.00 | OK | Mantenere — ma anchor generico: considerare "Iren contatti e numero verde" |

### Finding L-1 Critico: severamente sotto target 10 link in-body

Solo 1 link contestuale nel body. Target papernest = 10 minimo. Obbligo di aggiungere 9+ link.

### Proposte link da aggiungere (9 obbligatorie + 1 upgrade anchor)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "richiedere un subentro" | /luce-gas/fornitori-energia-elettrica/iren/subentro/ | 0.90 | Sotto H2 #1, bullet "Subentro: richiedi la riattivazione…", linkare "Subentro" iniziale |
| P2 | "fare una voltura Iren" | /luce-gas/fornitori-energia-elettrica/iren/voltura/ | 0.90 | Sotto H2 #1, bullet "Voltura: effettua il cambio di intestatario", linkare "Voltura" |
| P3 | "nuova attivazione del contatore" | /luce-gas/fornitori-energia-elettrica/iren/allaccio-luce/ | 0.85 | Sotto H2 #1, bullet "Nuove attivazioni e traslochi", linkare "attivazione di un nuovo contatore" |
| P4 | "aumento potenza del contatore" | /luce-gas/fornitori-energia-elettrica/iren/aumento-potenza/ | 0.90 | Sotto H2 #1, bullet "Variazione della potenza", linkare "Variazione della potenza" |
| P5 | "bolletta Iren" | /luce-gas/fornitori-energia-elettrica/iren/bolletta/ | 0.95 | Sotto H2 #1, bullet "Gestione della bolletta", linkare "bolletta" |
| P6 | "rateizzazione della bolletta" | /luce-gas/fornitori-energia-elettrica/iren/modulistica/ | 0.65 | Sotto H3 "rateizzazione", 1° paragrafo, linkare "pagare la bolletta a rate" |
| P7 | "segnalazione guasti Iren" | /luce-gas/fornitori-energia-elettrica/iren/contatti/segnalazione-guasti/ | 0.95 | Sotto H3 "comunicare un guasto", paragrafo 2, linkare "guasto alla luce o al gas" |
| P8 | "mercato tutelato Iren" | /luce-gas/fornitori-energia-elettrica/iren/mercato-tutelato/ | 0.90 | Sotto H3 "Maggior Tutela", 1° paragrafo, linkare "mercato tutelato" |
| P9 | "autolettura Iren" | /luce-gas/fornitori-energia-elettrica/iren/autolettura/ | 1.00 | Sotto H3 "autolettura", 1° paragrafo frase 1, linkare "autolettura" |
| P10 | "offerte Iren luce e gas" | /luce-gas/fornitori-energia-elettrica/iren/offerte/ | 0.85 | Sotto H2 #1, bullet "Modifica dell'offerta", linkare "tariffa luce e gas" |

### Cannibalization flags

Verifica richiesta dall'utente: l'utente ha menzionato pagina `/iren-2/disdetta-contratto` con slug `/iren-2/` in conflitto con canonico `/iren/`. **Nel link pool corrente (674 entries) non esiste alcuna voce con prefisso `/iren-2/`** — nessun conflitto rilevabile da qui. Se esiste in WP ma non e nel CSV export del 2026-04-17, segnalare al team per decidere canonicalizzazione (redirect 301 `/iren-2/*` → `/iren/*`). **Non trattato come finding di questa pagina**; va gestito a livello di registry.

Rilevata invece entry `/iren/test/` (title "test") — page leak da cleanup.

### Pass 2

Non richiesto: count < 10 ha gia prodotto finding Medio fisso (trasformato qui in Critico dato il gap 1 vs 10 e la pagina lunga).

---

## 5. CTA Consistency

### Intent H1
H1: "Iren numero verde: tutti i contatti per ricevere assistenza"
Primary intent: **Informare** (contatti/assistenza), con sotto-intent Attivare nei box CTA papernest.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call box | top | numero papernest (box Papernest partner) |
| 2 | "Hai bisogno di assistenza per le tue operazioni? Chiama subito un esperto di Papernest!" | call box | mid | papernest + orari dichiarati |
| 3 | Box idem ripetuto | call box | lower mid | stesso testo |
| 4 | "Attiva gratis un'offerta in 5 minuti" / "Simula la tua bolletta luce e gas" | form/quiz | bottom | URL simulatore |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C-1 | **Orari CTA sbagliati**: box dichiara "Sab 9:00-17:00". Live contact page papernest.it/contact/ riporta linea consulenti "Sab 9:00-**17:30**". | **Medio** | Aggiornare a "Sab 9:00-17:30" (match § C4 + gotcha #7) |
| C-2 | CTA 2 e 3 sono testualmente identiche (copy-paste dup). | **Basso** | Differenziare CTA2 e CTA3: es. CTA2 "Parla con un esperto" + CTA3 "Richiedi callback gratuito" |
| C-3 | CTA claim "4,8/5 su Trustpilot" senza data snapshot | **Medio** (C7 legal/freschness) | Aggiungere "(aggiornato al [mese anno])" oppure rimuovere valore numerico |
| C-4 | "Servizio senza costo aggiuntivo" ma nessun opt-out/recesso visibile near CTA activation | **Basso** | Aggiungere link a "come funziona papernest" o disclaimer gratuita-niente-impegno esplicito |
| C-5 | Pagina Informare, ma 3 box CTA push-activation (density ok ma tono piu forte del necessario su pagina di servizio contatti) | **Basso** | Ridurre a 2 CTA (top + bottom) o alternare con CTA soft "Confronta offerte Iren" → /iren/offerte/ |

### Pass 2

Non richiesto: 5 finding gia trovati al pass 1 (C-1/C-2/C-3/C-4/C-5).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico L-1]** Aggiungere **9 link interni in-body** contestuali (solo 1 presente vs target 10). Lista con posizione esatta in § 4 proposte P1-P10.
2. **[Medio C-1]** Correggere orari CTA papernest: **"Sab 9:00-17:30"** (non 17:00) per match con live contact page.
3. **[Medio F-1]** Chiarire claim 800.909.668: non solo "connettivita internet" — il sito ufficiale distingue supporto tecnico (Lun-Sab 8-20) e amministrativo (Lun-Ven 8-20). Riscrivere frase.
4. **[Medio F-4/F-6 + C-3]** Aggiungere data snapshot al "4,8/5 Trustpilot" + rendere verificabile il claim "partner diretto Iren" (link o disclaimer).
5. **[Medio I-1]** Grammatica: "I numeri **verde**" → "I numeri **verdi**" nel H2 #1 e nel body se ripetuto.

### Info aggiuntive (non finding)

- **Cannibalization `/iren-2/`**: non rilevata nel pool attuale (17-apr). Se esiste in WP, risolvere a livello registry (fuori scope pagina).
- Pool contiene entry orfana `/iren/test/` (title letterale "test") — segnalare cleanup al team.
- Gulpease risulta artificialmente alto su paragrafi con numeri `.punteggiati` (lo script split sentences su `.`). Media "clean" realistica = **52.2** (sotto 55-70): leggere snellimento periodi H2 #2 + sezione rifiuti.
