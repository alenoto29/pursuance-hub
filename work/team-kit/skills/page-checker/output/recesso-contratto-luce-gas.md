# Page Check Report — Recesso contratto luce e gas

**URL**: https://www.papernest.it/luce-gas/operazioni/recesso-contratto-luce-gas/
**Data analisi**: 2026-04-17
**Link pool version**: 2026-04-17 13:21 (oggi, fresh)
**Verdetto**: **Fix necessari ⚠**

---

## Riepilogo

**1 critico | 10 medi | 6 bassi**

| Metrica | Valore | Stato |
|---|---|---|
| Score italiano | 2.3/5 | ✗ sotto soglia 4 |
| Gulpease (pagina intera) | 49.1 | ✗ "hard" — fuori target 55-70 |
| page_avg_ai | 5.0 | ✓ |
| page_avg_spam | 5.0 | ✓ |
| Internal links in-body | 8/10 | ✗ sotto target |
| Word count | 1149 | — |

Pass 2 eseguiti: P1 **sì**, P2 n/a, P3 n/a, P4 n/a, P5 **sì**

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| # | Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|---|
| H1 | Recesso del contratto luce e gas: diritto, costi e tempistiche | 62 | 10 | 0 | 15 | GREEN | kw_heavy 0.40 |
| H2.1 | Cosa significa esattamente "diritto di recedere"? | 49 | 6 | 5 | 0 | GREEN | query_like_start |
| H2.2 | Recesso utenza luce e gas: quali  sono le tempistiche? | 54 | 9 | 10 | 0 | GREEN | double_structure |
| H2.3 | Recedere dal contratto luce e gas: quanto costa? | 48 | 8 | 10 | 15 | GREEN | double_structure, kw_heavy 0.38 |
| H2.4 | Quali documenti sono necessari per concludere il contratto? | 59 | 8 | 5 | 0 | GREEN | query_like_start |
| H2.5 | Il fornitore ha diritto di recesso dal contratto? | 49 | 8 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **5.0**
- page_avg_spam: **5.0**
- page_verdict: **GREEN**
- repeated_h2_starter: null
- hierarchy: H1 → 5 H2 → 1 H3 ("Articoli correlati", fuori body) → nessuno skip

### Pass 2 (tutti GREEN al pass 1)

- **Filler subtle**: nessun "strumento utile"/"guida completa"/"soluzione efficace" trovato ✓
- **Monotony rhythm**: lunghezze H2 {49, 54, 48, 59, 49} char → range 48-59 (±6), passabile ma **monotonia moderata**. Finding Basso.
- **Topic drift H2 vs H1**: H1 promette "diritto, costi, tempistiche". H2.4 ("documenti") e H2.5 ("fornitore ha diritto") **non sono promessi dall'H1** → scope drift lieve. Finding Basso.
- **Ortografia H2.2**: `"quali  sono"` doppio spazio → errore micro-ortografico. Medio (ripreso in pilastro 3).
- **Ortografia H2.1**: virgolette curve `"..."` vs dritte — verificato: curve usate coerentemente nel body, OK.

### Findings heading

| # | Issue | Severita | Fix |
|---|---|---|---|
| H-1 | H2.2 doppio spazio "quali  sono" | Medio | Normalizzare: "Recesso utenza luce e gas: quali sono le tempistiche?" |
| H-2 | Monotony lunghezza H2 (48-59 char, bassa varianza) | Basso | Accorciare H2.4 o variare H2.5 (es. "Anche il fornitore può recedere?") |
| H-3 | Scope drift: H1 non promette "documenti" e "recesso del fornitore" | Basso | Ampliare H1: "...diritto, costi, tempistiche e documenti" OPPURE accettare drift come valore aggiunto |

### Rewrite (nessun YELLOW/RED → non obbligatorio, ma proposta anti-monotony)

**H2.2 Original** (ai=10 spam=0 GREEN):
"Recesso utenza luce e gas: quali  sono le tempistiche?"
reasons: double_structure + doppio spazio

**H2.2 Rewrite** (ai=5 spam=0 GREEN):
"Tempistiche per il recesso del contratto luce e gas"
changes: rimosso double-structure `:`+`?`, rimosso doppio spazio, più diretto, keyword preservata

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F1 | Delibera ARERA **302/2016/COM** disciplina recesso luce e gas | arera.it | ⚠ | Non confermato: delibera 302/2016/R/COM esiste ma riguarda qualità servizi telefonici venditori. La disciplina del recesso è nel **TIVG / Codice di Condotta Commerciale**. Da verificare |
| F2 | Aggiornamento "del 1 gennaio 2017" | arera.it | ⚠ | Data generica — manca riferimento preciso alla delibera di aggiornamento |
| F3 | Switch: comunicazione **"entro il decimo giorno del precedente mese"** (art. 7.3) | arera.it | ⏰ | Regola storica (pre-SII riforme). Dal 2024 ARERA ha introdotto lo **switching veloce** tramite SII con tempistiche rolling. Contenuto potenzialmente **obsoleto** — verificare se art. 7.3 delibera citata è ancora vigente |
| F4 | Recesso senza cambio fornitore: preavviso **"non può superare un mese"** | arera.it (Cod. Condotta) | ✓ | Corretto: 1 mese è il tetto ARERA |
| F5 | Recesso del fornitore (mercato libero): preavviso **"almeno un semestre" (6 mesi)** | arera.it | ✓ | Corretto secondo Codice di Condotta Commerciale |
| F6 | "AEEG" citata come autorità vigente (due occorrenze) | arera.it | ✗ | **Obsoleto**: AEEG rinominata **ARERA** dal **1 gennaio 2018** (L. 205/2017). Uso di AEEG in contenuti 2026 è scorretto |
| F7 | Numero papernest **02 94 75 68 03** (2 tel: link) | papernest.it/contact | ✓ | Confermato live |
| F8 | Orari CTA: **"Lunedì-Venerdì 9:00-20:00, Sabato 9:00-17:00"** | papernest.it/contact | ✗ | **Orario sabato errato**: live dice **"9:00-17:30"**. Finding CRITICO (info operativa sbagliata) |
| F9 | "Più di 1 Milione di clienti" | papernest PR | ✓ | Claim ricorrente dei materiali papernest |
| F10 | "Trustpilot 4,8/5 ⭐⭐⭐⭐⭐" (callout footer × 2) | trustpilot.it | ⚠ | Rating da verificare live + **conflitto con policy interna**: review carousels papernest = YouTube/Reddit/Facebook/X, **mai Trustpilot** (preferenza team). Badge ribadito 2× → duplicazione |
| F11 | Riferimento alla sostituzione del fornitore come unica via senza raccomandata | arera.it | ✓ | Corretto: switching via SII non richiede raccomandata dal cliente |

### Pass 2 — non eseguito (2 ✗ + 3 ⚠ + 1 ⏰ al pass 1 → non serve)

### Findings fact-check

| # | Issue | Severita | Fix |
|---|---|---|---|
| FC-1 | Orario sabato errato (17:00 vs live 17:30) | **Critico** | Aggiornare CTA footer: "Sabato dalle 9:00 alle 17:30". Verificare se esiste template condiviso da sincronizzare |
| FC-2 | "AEEG" usata in testi 2026 (2 occorrenze, righe 46, 104) | Medio | Sostituire tutte le occorrenze con **ARERA** (e opzionalmente "AEEG, oggi ARERA" alla prima menzione storica). Aggiungere glossa: "Autorità di Regolazione per Energia Reti e Ambiente (ARERA, ex AEEG)" |
| FC-3 | Delibera 302/2016/COM — riferimento potenzialmente sbagliato | Medio | Verificare su arera.it che sia effettivamente la delibera sul recesso. Se errata, sostituire con riferimento corretto (es. TIQV, Codice di Condotta Commerciale, delibera 366/2018) |
| FC-4 | "Decimo giorno del precedente mese" per switch — regola obsoleta | Medio | Aggiornare con normativa SII switching veloce post-2024. Citare tempistica aggiornata in giorni lavorativi |
| FC-5 | Prezzi/penali — claim "Niente!" senza data validità | Basso | Aggiungere "valido ad oggi secondo delibera X — ultimo aggiornamento ARERA YYYY-MM" |
| FC-6 | Trustpilot 4,8/5 duplicato footer | Medio | Se policy team vieta Trustpilot → rimuovere. Altrimenti mantenere 1 sola occorrenza + verificare rating live |

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Word count body | 1149 | — | — |
| Frasi (full body) | 52 | — | — |
| Avg parole/frase | **21.7** | 18-22 | ✓ |
| Gulpease media pagina | **49.1** | 55-70 | ✗ **OUT OF TARGET** (hard) |
| Gulpease campione 1 | 51.5 | | ✗ |
| Gulpease campione 2 | 48.8 | | ✗ |
| Gulpease campione 3 | 44.7 | | ✗ |
| Registro | tu (coerente) | tu | ✓ |
| Word len media | 5.37 | ~5.0 | ⚠ leggermente alto |

### Grammatica (pass dedicato)

| # | Errore | Posizione | Correzione |
|---|---|---|---|
| G-1 | `sottroscritto` | riga 18 body ("clausola presente nel contratto sottroscritto") | **sottoscritto** (typo: t di troppo) |
| G-2 | `pari a almeno un semestre` | riga 114 ("trasmessa con un periodo di preavviso pari a almeno un semestre") | **pari ad almeno un semestre** (d eufonica obbligatoria davanti a vocale) |
| G-3 | `gli consenta al gestore` | riga 115 ("mediante un sistema mediante il quale gli consenta al gestore di controllare") | **che consenta al gestore** (pronome `gli` pleonastico + ripetizione `mediante`) |
| G-4 | `mediante un sistema mediante il quale` | riga 115 | Riscrivere: **"tramite un sistema che consenta al gestore di verificare…"** (ripetizione) |
| G-5 | `il cliente desidera interrompere` | riga 51-52 | Congiuntivo: **"il cliente desideri interrompere"** (principale `Nel caso in cui` regge congiuntivo) |

### Sintassi (pass dedicato)

| # | Anomalia | Posizione | Fix |
|---|---|---|---|
| S-1 | **Anacoluto / sintassi rotta**: "inoltrerà la domanda di recesso non più tardi del decimo giorno del precedente mese **in data di modifica del gestore**" | riga 61 | Riscrivere: "inoltrerà la domanda entro il decimo giorno del mese precedente alla data di switch" |
| S-2 | **Frase telegrafica rotta**: "Scopri le offerte più convenienti **gas** del mercato libero" | riga 75 (CTA interna) | Aggiungere preposizione: "offerte più convenienti **di gas**" oppure "offerte gas più convenienti **del** mercato libero" |
| S-3 | **Pleonasmo**: "ricezione dell'avvenuto recesso del cliente" | riga 117 | "ricezione del recesso del cliente" (taglia `avvenuto`) |
| S-4 | **Ambiguita referente**: "La nuova azienda di vendita inoltrerà la domanda di recesso non più tardi del decimo giorno del precedente mese **in data di modifica del gestore**" | riga 61 | Chiarire: "alla data di cambio fornitore" |
| S-5 | **Ridondanza**: "Nell'ipotesi di recesso con sostituzione di fornitore,  non sarà necessario inviare una raccomandata in quanto il fornitore nuovo selezionato si occuperà" | riga 42 (doppio spazio dopo virgola + "nuovo selezionato" ridondante) | Normalizzare spazi + "il nuovo fornitore si occupera" |

### Ortografia (pass dedicato)

| # | Errore | Posizione | Fix |
|---|---|---|---|
| O-1 | Doppio spazio `quali  sono` | H2.2 + body riga 49 | Spazio singolo |
| O-2 | Doppio spazio dopo virgola `fornitore,  non sarà` | riga 42 | Spazio singolo |
| O-3 | Doppio spazio `4,8/5  su Trustpilot` | 2× | Spazio singolo |
| O-4 | `Lunedì`, `Venerdì`, `Sabato` con maiuscola | CTA (2×) | Giorni settimana in italiano sono **minuscoli**: "lunedì", "venerdì", "sabato" |
| O-5 | `ed il Sabato` | CTA | Niente d eufonica davanti a consonante: **"e il sabato"** |
| O-6 | `e fondamentale` attesi — **non presente** | — | (check negativo ok) |

### Coerenza lessicale/terminologica

| # | Issue | Severita | Fix |
|---|---|---|---|
| C-1 | Alternanza **AEEG** vs **ARERA** incoerente | Medio | Uniformare a ARERA (vedi FC-2) |
| C-2 | Alternanza **"gestore"**, **"fornitore"**, **"azienda di vendita"** senza logica | Basso | Scegliere uno standard ("fornitore" preferito ARERA) |
| C-3 | Alternanza **"utenza"**, **"fornitura"**, **"contratto"** | Basso | Usare `contratto` per vincolo, `fornitura` per servizio, `utenza` per punto fisico |
| C-4 | **"cliente ultimo"** (calco lessicale) vs "cliente finale" | Basso | Preferire **"cliente finale"** (termine ARERA standard). 2 occorrenze da uniformare |
| C-5 | **"mercato deregolamentato (libero)"** vs altrove solo "mercato libero" | Basso | `mercato libero` è lo standard; `deregolamentato` è tecnicismo ridondante |
| C-6 | **"AEEG ha definito"** + nelle stesse righe autorità chiamata "Autorità" (senza nome) | Basso | Uniformare |

### Score complessivo Italiano: **2.3/5**

Rubrica pesata:
- Grammatica (30%): **2/5** (5 errori rilevati, di cui 2 gravi: congiuntivo mancato, d eufonica)
- Sintassi (25%): **1/5** (anacoluto grave S-1, frase rotta S-2, ridondanze)
- Registro (15%): **4/5** (tu coerente, tono informativo)
- Coerenza (15%): **2/5** (AEEG/ARERA + 4 altre alternanze)
- Ritmo/leggibilita (15%): **2/5** (Gulpease 49.1 fuori target su tutti i 3 campioni)

→ (2×0.3) + (1×0.25) + (4×0.15) + (2×0.15) + (2×0.15) = 0.6 + 0.25 + 0.6 + 0.3 + 0.3 = **2.05 ≈ 2/5**

### Pass 2 — non eseguito (score < 4 → pass 2 per complacency non necessario)

---

## 4. Internal Linking

### Summary
- Total internal links in-body: **8** (target ≥ 10) — **UNDER**
- Count status: **UNDER (8/10, servono 2+ proposte nuove minime, raccomandato 10)**
- Broken: 0 | Weak match: 0 | Generic anchors: 0
- Link density: ~0.7/100 parole (pagina 1149 parole) → sotto target 1-3

### Findings per-link esistenti

| # | Anchor | Target | Pertinenza | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "attivazione della fornitura luce e gas" | /luce-gas/operazioni/attivazione-fornitura-luce-gas/ | alta | OK | — |
| L2 | "cambiare fornitore" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | alta | OK | — |
| L3 | "distacco del gas senza preavviso" | /luce-gas/operazioni/distacco-gas-senza-preavviso/ | media | OK (tangenziale al topic recesso) | — |
| L4 | "interruzione dell'energia elettrica senza preavviso" | /luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/ | media | OK tangenziale | — |
| L5 | "disdetta luce e gas" | /luce-gas/operazioni/disdetta-luce-gas/ | **molto alta** | OK — cannibalization risk | Verificare differenziazione (vedi flag sotto) |
| L6 | "ARERA" | /luce-gas/mercato-energetico/arera/ | alta | OK | — |
| L7 | "POD per l'energia elettrica" | /luce-gas/contatore/luce/pod/ | alta | OK | — |
| L8 | "PDR per il gas" | /luce-gas/contatore/gas/pdr/ | alta | OK | — |

### Cannibalization flag

- **Recesso vs Disdetta**: le due pagine coprono concetti molto vicini (entrambe = chiusura contratto). L5 link è corretto, ma **serve controllo intento SEO** per evitare duplicazione. Pagina recesso dovrebbe focalizzarsi su **diritto di legge + switching**, disdetta su **cessazione definitiva/trasloco**. ✓ la pagina lo fa al riga 77-78 ("Se invece vuoi chiudere la fornitura senza passare a un nuovo gestore...").

### Proposte link da aggiungere (2 minime obbligatorie, 5 raccomandate)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "mercato libero" (prima occorrenza, riga 33) | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | alta | Sotto H2.1, paragrafo riga 30-34, prima occorrenza di "mercato deregolamentato (libero)" |
| P2 | "servizio regolamentato" / "mercato tutelato" (riga 31) | https://www.papernest.it/luce-gas/mercato-energetico/mercato-tutelato/ | alta | Sotto H2.1, stessa frase di P1 |
| P3 | "voltura e subentro" | https://www.papernest.it/luce-gas/trasloco/voltura-subentro/ | alta | Sotto H2.1, riga 27 dopo "avvio di un contratto" — chi recede spesso trasloca |
| P4 | "bolletta luce e gas" | https://www.papernest.it/luce-gas/bolletta/ | media | Sotto H2.3 ("quanto costa") — discutendo costi zero del recesso, collegare a struttura bolletta |
| P5 | "offerte luce e gas" | https://www.papernest.it/luce-gas/compara/offerte-luce-gas/ | alta | CTA commerciale: sostituire link corrente CTA sulla riga 75 "Scopri le offerte..." con link esplicito alla comparator page |
| P6 | "trasloco utenze luce e gas" | https://www.papernest.it/luce-gas/trasloco/ | media | Sotto H2.5 o nuovo paragrafo finale, caso "recesso per trasloco" |
| P7 | "differenza mercato libero vs tutelato" | https://www.papernest.it/luce-gas/guida/differenza-mercato-libero-tutelato/ | alta | Sotto H2.5, riga 109 ("mercato deregolamentato (libero), ma non in quello tutelato") — link utente curioso |

Target post-fix: **8 + 5 = 13 link in-body**, sopra soglia 10, senza over-linking (1.1/100 parole).

### Pass 2 — non eseguito (finding già presenti: count UNDER + missed opportunities)

---

## 5. CTA Consistency

### Intent H1
Primary intent: **Informare** (guida informativa sul diritto di recesso)
Intento secondario: **Attivare** (utente che recede spesso = utente che vuole attivare altrove)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA-1 | "Attiva la tariffa luce e gas più conveniente per te in soli 5 minuti, con Papernest!" | callout+phone | Dopo H1 intro (riga 11-15) | 02 94 75 68 03 |
| CTA-2 | "Scopri le offerte più convenienti gas del mercato libero per te. Guarda che prezzi: la tua nuova bolletta ti aspetta!" | info-callout | Tra H2.2 e H2.3 (riga 75-76) | nessun link esplicito rilevato → **info-only, orfana** |
| CTA-3 | "Attiva la tariffa luce e gas più conveniente..." (duplicato di CTA-1) | callout+phone | Fine pagina (riga 119-123) | 02 94 75 68 03 |

### C1-C7 checks

| Check | Stato | Note |
|---|---|---|
| C1 topic match (CTA vs H1 intent) | ⚠ | CTA "Attiva" è semanticamente collegata (recesso spesso = passaggio altrove) ma **non allineata direttamente a intent informativo**. Accettabile per pagina transazionale; non ottimale come CTA primaria di guida legale |
| C2 consistency tra CTA | ✓ | CTA-1 = CTA-3 identiche |
| C3 phone validity | ✓ | 02 94 75 68 03 confermato live |
| C4 hours accuracy | ✗ | **CRITICO — "sabato 9:00-17:00" vs live "sabato 9:00-17:30"** |
| C5 density | ⚠ | 3 CTA su 1149 parole + 2 badge Trustpilot = 5 elementi push commerciali. Pagina informativa — **leggermente over-CTA** |
| C6 friction | ⚠ | CTA-2 ("Scopri le offerte...") è puro testo senza bottone/link rilevabile = **CTA orfana**. Friction alta (non sa dove andare) |
| C7 legal proximity | ✓ | CTA non vicine a claim rischiosi; info su diritto di recesso ARERA separate dalle CTA commerciali |
| C8 semantic coherence CTA vs body | ⚠ | "tariffa luce e gas più conveniente" = generico. Pagina su recesso → CTA più specifica: "Cambia fornitore in 5 minuti senza penali" |
| Trustpilot policy | ⚠ | Badge "4,8/5 su Trustpilot" × 2 — **conflitto con policy team "no Trustpilot nei review carousels"** (vedi memory). Da rivedere |

### Findings CTA

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA-F1 | Orario sabato sbagliato | **Critico** | Aggiornare a "9:00-17:30" in entrambi i callout |
| CTA-F2 | CTA-2 orfana (nessun link/bottone) | Medio | Aggiungere link a `/luce-gas/compara/offerte-gas/` o bottone "Confronta offerte" |
| CTA-F3 | Giorni settimana capitalizzati in italiano | Basso | Minuscole: "da lunedì a venerdì…" |
| CTA-F4 | "ed il Sabato" — d eufonica davanti a consonante | Basso | "e il sabato" |
| CTA-F5 | CTA duplicate identiche (top+bottom) | Basso | Variare copy o A/B: top può enfatizzare rapidità (5 min), bottom prova sociale (1M clienti) |
| CTA-F6 | Badge Trustpilot × 2 consecutive | Basso | Rimuovere duplicato + verificare compatibilità policy team |
| CTA-F7 | CTA-1 non specifica al topic recesso | Basso | Riscrivere: "Recedi dal contratto attuale e attiva una tariffa più conveniente con Papernest" |

### Pass 2 — eseguito (livello CTA)

Re-check phone + hours live su contact page: **phone confermato**, **hours: discrepanza sabato** (rilevato a pass 1 — confermato a pass 2). Nessun altro finding emerso a pass 2.

---

## Fix Prioritari (top 7 cross-pilastro)

1. **[Critico]** Orario sabato CTA: **17:00 → 17:30** (2 occorrenze). Sincronizzare con contact page.
2. **[Medio]** Sostituire **"AEEG"** con **ARERA** ovunque (2 occorrenze: riga 46, 104) + opzionale glossa storica.
3. **[Medio]** Riscrivere anacoluto riga 61: "inoltrerà la domanda di recesso entro il decimo giorno del mese precedente alla data di switch".
4. **[Medio]** Fix `pari ad almeno un semestre` (d eufonica) + rimuovere `gli` pleonastico + deduplicare `mediante` riga 114-115.
5. **[Medio]** Verificare vigenza **delibera 302/2016/COM** come base normativa del recesso; se errata, sostituire con riferimento corretto.
6. **[Medio]** Aggiornare switch tempistiche post-SII switching veloce 2024.
7. **[Medio]** Aggiungere **≥ 5 link interni** (mercato libero, mercato tutelato, voltura-subentro, offerte-luce-gas comparator, differenza ml-mt) per raggiungere 13 link in-body e density 1-3/100 parole.

### Fix Medi aggiuntivi

8. Correggere typo `sottroscritto` → `sottoscritto` (riga 18).
9. Normalizzare doppi spazi (`quali  sono`, `fornitore,  non`, `4,8/5  su`).
10. Minuscolare giorni settimana in CTA + correggere `ed il Sabato` → `e il sabato`.

### Fix Bassi aggiuntivi

11. Congiuntivo: `desidera` → `desideri` riga 51.
12. Pleonasmo `avvenuto recesso` → `recesso` riga 117.
13. CTA-2 orfana → aggiungere link.
14. Rimuovere badge Trustpilot duplicato + check policy team.
15. Uniformare terminologia: `cliente ultimo` → `cliente finale`, `gestore/fornitore` → `fornitore`.
16. Migliorare Gulpease: spezzare 3-4 frasi lunghe >25 parole (campioni 2-3) per portare indice sopra 55.

---

## Verdetto finale

**⚠ Fix necessari** — la pagina non è pubblicabile come-è.

Criteri mancati:
- 1 critico (orario sabato errato)
- > 2 medi (10)
- Score IT 2/5 < 4
- Gulpease 49.1 fuori range 55-70
- Count link 8 < 10

Dopo fix dei 7 prioritari, rieseguire il check: se residuano solo bassi → **Pubblicabile**.

---

*Generato da page-checker v2 — 2026-04-17. Scoring: score_headings.py + compute_gulpease.py + link_pool.json (674 pagine, fresh oggi).*
