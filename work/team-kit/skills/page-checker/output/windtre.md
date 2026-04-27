# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/windtre/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 (7 giorni, OK)
**Verdetto**: **Fix necessari**

---

## Riepilogo

**2 critici | 9 medi | 5 bassi**

- Score italiano: 3/5
- Gulpease medio pagina: **51.4** (target 55-70) — OUT OF RANGE
- page_avg_ai: 1.7 | page_avg_spam: 0.0 | page_verdict: GREEN
- Pass 2 eseguiti: P1 si | P2 no | P3 no | P4 si | P5 si

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "WindTre Luce e Gas: guida completa a offerte, tariffe e contatti" | 64 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Quali sono le offerte WindTre Luce e Gas attive a aprile 2026?" | 62 | 12 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "WindTre Luce e Gas conviene? Recensioni e opinioni sull'affidabilita" | 67 | 9 | 0 | 0 | GREEN | — |
| H2 #3: "Numero Verde WindTre e tutti i contatti utili per ricevere assistenza" | 69 | 11 | 0 | 0 | GREEN | — |
| H2 #4: "Come gestire la tua fornitura online con l'Area Clienti e l'App WindTre" | 69 | 12 | 5 | 0 | GREEN | query_like_start |
| H2 #5: "Come attivare il contratto di luce e gas con WindTre?" | 53 | 10 | 5 | 0 | GREEN | query_like_start |
| H2 #6: "Voltura, subentro e allaccio: guida pratica alle operazioni sul contatore" | 73 | 10 | 0 | 0 | GREEN | — |
| H2 #7: "Chi e WindTre Energia e l'evoluzione verso il mercato libero" | 59 | 10 | 0 | 0 | GREEN | — |
| H2 #8: "Potrebbe interessarti anche" | 27 | 3 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: 1.7
- page_avg_spam: 0.0
- page_verdict: GREEN
- repeated_h2_starter: null

### Pass 2 (subtle check)

Pass 1 tutto GREEN -> Pass 2 eseguito con soglie abbassate.

- **[Basso]** Filler subtle "*guida completa*" in H1 (pattern AI non in dizionario). Proposta rewrite: *"WindTre Luce e Gas: offerte, tariffe e contatti aggiornati"* (ai=0, spam=0, GREEN, keyword preservata).
- **[Basso]** Filler subtle "*guida pratica*" in H2 #6. Proposta: *"Voltura, subentro e allaccio: operazioni sul contatore WindTre"*.
- **[Basso]** 3 H2 con query_like_start "Come.../Quali..." — non triggera `repeated_h2_starter` (soglia 40%) ma pattern frequente. Considerare 1 variante dichiarativa su H2 #5.
- Monotony ritmica: 6 H2 su 8 nel range 59-73 char — omogeneita alta, non patologica (no flag).
- Topic drift H2 #8 "Potrebbe interessarti anche": widget-title accettabile come convenzione.

### Rewrite scored
Nessun H2 YELLOW/RED -> nessun rewrite obbligatorio. Solo proposte Pass 2 sopra (Basso).

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde WindTre **800.713.676** | windtreluceegas.it | ⚠ | WebFetch bloccato — DA VERIFICARE manualmente |
| 2 | Servizio Clienti WindTre **159** | Canale storico WindTre mobile | ✓ | Coerente |
| 3 | PEC **servizioclienti159@pec.windtre.it** | Pattern coerente WindTre | ⚠ | DA VERIFICARE su pagina PEC ufficiale |
| 4 | "Fornitore indipendente dal 1° gennaio 2026" | Sito ufficiale | ⚠ | Claim storico forte — DA VERIFICARE (press release) |
| 5 | Quota fissa **13,00 €** nuovi clienti | Sito ufficiale | ⚠ | DA VERIFICARE (WebFetch bloccato) |
| 6 | Quota fissa **7,50 €** gia clienti WindTre | Sito ufficiale | ⚠ | Come sopra |
| 7 | Sconto convergenza **5,50 €/mese**, **66 €/anno** | Sito ufficiale | ⚠ | Calcolo interno coerente (5,50 × 12 = 66; 13 − 7,5 = 5,5) ma valori ufficiali DA VERIFICARE |
| 8 | Attivazione **45-60 giorni** | Standard ARERA | ✓ | Plausibile |
| 9 | Voltura/subentro **48 € + IVA** (23 + 25) | Sito ufficiale | ⚠ | Importi oneri amministrativi variabili — DA VERIFICARE |
| 10 | Validita **aprile 2026** | Pagina stessa | ✓ | Esplicitata in H2 |
| 11 | "Piu di 1 Milione di clienti" Papernest | Claim ricorrente | ✓ | OK |
| 12 | "Trustpilot **4,8/5**" | Trustpilot | ⚠ | Cifra plausibile ma senza link + data snapshot |

### Finding fact-check

- **[Medio]** Prezzi 13 €, 7,50 €, 5,50 € **senza caption data validita** alla tabella e senza link outbound a windtreluceegas.it (Gotcha #5). Fix: aggiungere "*Prezzi aggiornati ad aprile 2026 — fonte: windtreluceegas.it*" sotto la tabella + link.
- **[Medio]** Claim indipendenza WindTre "1° gennaio 2026" non verificato in questo audit -> DA VERIFICARE prima di go-live.
- **[Basso]** Trustpilot 4,8/5 senza link al profilo Papernest e senza data snapshot.

Pass 2: non eseguito (pass 1 ha gia prodotto finding > 0).

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease intro | 47.0 | 55-70 | ✗ hard |
| Gulpease offerte | 54.0 | 55-70 | ✗ hard |
| Gulpease attivazione | 50.0 | 55-70 | ✗ hard |
| Gulpease "Chi e" | 54.5 | 55-70 | ✗ hard |
| **Gulpease media pagina** | **51.4** | **55-70** | **✗ OUT OF RANGE** |
| Avg parole/frase intro | 27.7 | 15-22 | ⚠ |
| Avg parole/frase offerte | 26.0 | 15-22 | ⚠ |
| Registro | tu | tu | ✓ |

### Grammatica (pass dedicato)

- **[OK]** Concordanze soggetto-verbo e participio passato.
- **[OK]** Congiuntivi: nessun errore ("*se trovi un'offerta migliore puoi cambiare*" = periodo ipotetico realta, OK).
- **[Basso]** "*una particolarita che la differenzia da molti altri fornitori*" — pronome "la" con antecedente lontano (frase precedente "formula"), leggera ambiguita di ripresa.

### Sintassi (pass dedicato)

- **[Medio]** Intro: 2 frasi su 3 >= 27 parole. La seconda ("*Questa formula punta sulla trasparenza dei costi di mercato e sulla comodita di poter gestire anche telefonia e internet con un unico referente, una particolarita che la differenzia da molti altri fornitori di energia elettrica*") = 28 parole, 2 subordinate + apposizione. Anacoluto soft. Fix: spezzare in due periodi -> abbassa Gulpease intro da 47 a ~60.
- **[Basso]** "*Scegliere il prezzo variabile significa pagare la materia prima esattamente quanto costa all'ingrosso, beneficiando subito dei cali di mercato*" — gerundio "beneficiando" con soggetto implicito ambiguo. Alternativa: "*cosi benefici subito dei cali di mercato*".
- **[Basso]** "*La tariffa si compone infatti di due parti*" — "infatti" in posizione post-verbale; meglio "*La tariffa, infatti, si compone di due parti*".

### Ortografia (pass dedicato)

- **[Medio]** "*ed il Sabato*" (CTA top + bottom) -> `ed` davanti a consonante = errore C4. Fix: "*e il sabato*".
- **[Medio]** "*Sabato / Lunedi / Venerdi*" maiuscoli (CTA) -> giorni della settimana **minuscoli** (C3). Fix: "*lunedi, venerdi, sabato*".
- **[Medio]** "*a aprile 2026*" (H2 #1): `ad` obbligatorio davanti a vocale identica (a/a) secondo C4. Fix: "***ad aprile 2026***".
- **[Basso]** "*1° gennaio 2026*" vs "*aprile 2026*" -> stili data misti. Uniformare.
- **[Basso]** "*13,00€*" "*7,50€*" "*48€*" "*66€*" senza spazio numero/simbolo -> coerenti internamente ma fuori standard tipografico (atteso "*13,00 €*" con spazio insecabile).
- **[OK]** Accenti "e", "gia"; "po'" e "qual e" non presenti.

### Coerenza (registro + tono + topic + lessico)

- **[OK]** Registro "tu" coerente in tutta la pagina.
- **[Medio]** Mix lessicale "*tariffa / offerta / contributo fisso / quota fissa*" usati in modo intercambiabile nello stesso paragrafo. Fix: uniformare — "quota fissa mensile" come termine primario.
- **[Basso]** "*Wind Tre*" (con spazio) in "gruppo Wind Tre" vs "*WindTre*" altrove. Uniformare a **WindTre**.
- **[Basso]** "*Papernest non e partner di Windtre*" -> "Windtre" con t minuscola. Fix: "**WindTre**".
- **[Medio]** Incoerenza recensioni: tutte e 4 le testimonianze mostrate con **5 stelle** ma 2 contengono critiche sostanziali ("*troppa attesa al telefono*" / "*non poter bloccare il prezzo*"). Rivedere assegnazione stelle per Pietro G. e Marco T. (realisticamente 3-4).

### Score: **3/5**

**Motivazione pesata**:
- Grammatica 30% × 4 = 1.20
- Sintassi 25% × 2.5 (periodi lunghi + gerundio ambiguo) = 0.63
- Registro 15% × 5 = 0.75
- Coerenza 15% × 3 (mix lessicale + brand spelling) = 0.45
- Ritmo 15% × 2 (Gulpease fuori range in tutti i 4 campioni) = 0.30
- **Totale: 3.33 -> 3/5**

### Pass 2
Score < 4 -> Pass 2 non obbligatorio (rubrica). I 4 campioni Gulpease coprono gia intro + corpo + attivazione + chiusura (anti-complacency rispettata).

---

## 4. Internal Linking

### Summary

- Total internal in-body links: **13** (target >= 10 ✓)
- Count status: **OK (13/10)**
- Broken (target non nel pool): **1** (Iren -> `/iren-2/`, corretto `/iren/`)
- Weak match: 0 | Generic anchors: 3 ("Scopri di piu" nelle card correlati)
- Link density: ~1.4 link / 100 parole (target 1-3 ✓)

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "PUN" | /mercato-energetico/pun/ | 1.00 | OK | — |
| 2 | "PSV" | /mercato-energetico/psv/ | 1.00 | OK | — |
| 3 | "numero verde WindTre" | /windtre/numero-verde-contatti-assistenza/ | 0.75 | OK | — |
| 4 | "POD" | /contatore/luce/pod/ | 1.00 | OK | — |
| 5 | "PDR" | /contatore/gas/pdr/ | 1.00 | OK | — |
| 6 | "Autolettura" | /contatore/gas/lettura/ | 0.50 | Weak-OK | Estendere a "*autolettura contatore gas*" |
| 7 | "domiciliazione bancaria" | /bolletta/domiciliazione-bollette/ | 0.75 | OK | — |
| 8 | "Voltura" | /trasloco/voltura-contatore/ | 0.60 | OK | — |
| 9 | "Subentro" | /trasloco/subentro-contatore/ | 0.60 | OK | — |
| 10 | "Allaccio" | /trasloco/allacciamento-contatore/ | 0.50 | Weak-OK | Estendere a "*allaccio contatore*" |
| 11 | "Scopri di piu" (Wekiwi) | /wekiwi/ | 0.00 | **Medio** | Anchor generico |
| 12 | "Scopri di piu" (Iren) | /iren-2/ | 0.00 | **Critico** | **Link rotto + anchor generico** — target corretto `/iren/` |
| 13 | "Scopri di piu" (Engie) | /engie/ | 0.00 | **Medio** | Anchor generico |

### Findings linking

- **[Critico] L12**: `/luce-gas/fornitori-energia-elettrica/iren-2/` **non esiste** nel link pool (674 pagine verificate). URL corretto: `/luce-gas/fornitori-energia-elettrica/iren/` (H1 pool: "Offerte Iren Luce e Gas: tariffe e recensioni"). Fix immediato.
- **[Medio] 3 anchor "Scopri di piu"** (L11, L12, L13). Fix: anchor = titolo della pagina correlata (es. "*offerte Wekiwi luce e gas*").
- **[Basso] Anchor mono-token** (Voltura/Subentro/Allaccio/Autolettura/POD/PDR/PUN/PSV): validi ma secchi. Estendere almeno 3 di essi a 2-3 token.

### Proposte link da aggiungere (upgrade, >= 5 richiesti con count >= 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "mercato libero" | /luce-gas/mercato-energetico/mercato-libero/ | 1.00 | H2 "Chi e WindTre Energia..." / par. 1 / "*e diventata un fornitore indipendente*" -> aggiungere "...del **mercato libero**" |
| 2 | "cambio fornitore luce e gas" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0.80 | H2 "Come attivare..." / par. 1 / "*sara WindTre a occuparsi di tutto il passaggio burocratico*" -> linkare "**cambio fornitore**" |
| 3 | "offerte dual luce e gas" | /luce-gas/compara/offerte-dual-convenienti/ | 0.75 | H2 "Quali sono le offerte..." / par. 1 / dopo "prezzo di costo" -> "...tra le **offerte dual luce e gas** piu convenienti" |
| 4 | "recesso del contratto luce e gas" | /luce-gas/operazioni/recesso-contratto-luce-gas/ | 1.00 | FAQ "Cosa succede se vado via da WindTre?" / risposta / "cambiare fornitore in qualsiasi momento" -> linkare "**recesso**" |
| 5 | "prezzo fisso o indicizzato" | /luce-gas/guida/meglio-prezzo-fisso-indicizzato/ | 0.80 | H2 "WindTre Luce e Gas conviene?" / sezione Weaknesses / dopo "*mancano opzioni a prezzo fisso*" -> "Per capire se conviene, leggi **prezzo fisso o indicizzato**" |
| 6 | "recensioni Iren Luce e Gas" | /luce-gas/fornitori-energia-elettrica/iren/recensioni/ | 0.75 | H2 "Potrebbe interessarti anche" / card Iren / anchor al posto di "Scopri di piu" |

### Cannibalization flags

- **[Medio]** Rischio con sister page **/windtre/numero-verde-contatti-assistenza/**:
  - Token condivisi H1: *windtre, luce, gas, contatti* (>= 3) -> flag.
  - H2 #3 pagina audita ("Numero Verde WindTre e tutti i contatti utili...") **duplica** l'intent della sister page (che ha H2 dedicati a orari, PEC, migliori orari per chiamare).
  - **Raccomandazione**: ridurre H2 #3 a tabella sintetica (numero + PEC) + link forte alla sister page. Orari/PEC/numero verde dettagliati esclusivi della sister.

### Pass 2
Count >= 10, 0 broken su anchor-relevance ma 1 target 404 rilevato -> Pass 2 eseguito con soglia missed-opportunity 0.50: 6 proposte selezionate sopra.

---

## 5. CTA Consistency

### Intent H1
- H1: "WindTre Luce e Gas: guida completa a offerte, tariffe e contatti"
- Primary intent: **Informare** (guida) + **Compare** secondaria.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Attiva gratis un'offerta in 5 minuti" | btn | header (sticky) | — |
| 2 | "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" | call box | top | — (phone non visibile) |
| 3 | Idem a #2 (verbatim) | call box | bottom | — (phone non visibile) |
| 4 | "Scopri di piu" (Wekiwi) | btn | card correlati | /wekiwi/ |
| 5 | "Scopri di piu" (Iren) | btn | card correlati | /iren-2/ (ROTTO) |
| 6 | "Scopri di piu" (Engie) | btn | card correlati | /engie/ |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | Orari CTA errati: pagina dice "Sab **9:00-17:00**" — ufficiale (papernest.it/contact live 2026-04-24) e "Sab 9:00-**17:30**" | **Critico** | Aggiornare sabato a 17:30 (2 blocchi CTA identici, top + bottom) |
| C2 | **Numero di telefono non visibile** nei box "Chiama Papernest" (pulsante senza numero esposto) | **Critico** | Esporre **02 94 75 68 03** (numero consulenze da contact page live) |
| C3 | CTA "Attiva gratis un'offerta **in 5 minuti**" vs body "*passaggio effettivo in **45-60 giorni***" -> mixed message (C6) | Medio | Chiarire: "richiesta in 5 minuti, fornitura operativa in 45-60 giorni" |
| C4 | 3 CTA "Scopri di piu" con anchor generico (contato in P4) | Medio | Anchor = titolo correlato |
| C5 | CTA top e bottom **identici verbatim** | Basso | Variare tono (top acquisitivo / bottom consulenziale) |
| C6 | "*Chiama Papernest...attiva la **migliore** offerta*" — superlativo su pagina brand-specific WindTre (intent Informare, non Compare) | Basso | "Richiedi una consulenza gratuita per confrontare WindTre" |
| C7 | Nessuna menzione recesso/validita prezzi vicino al CTA | Basso | Micro-copy "*senza vincoli, recesso gratuito*" |
| C8 | "Windtre" minuscola in disclaimer | Basso | "WindTre" (brand) |

### Pass 2 (phone + hours recheck)

Eseguito. Conferma contro papernest.it/contact live (2026-04-24):
- Fascia **consulenze**: Lun-Ven 9:00-20:00, Sab 9:00-**17:30** -> pagina audita ha sabato 17:00 (sbagliato).
- Fascia **clienti esistenti**: Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30 — non usata qui (OK, landing lead-gen usa fascia consulenze).
- Phone primario contact page: **02 94 75 68 03** -> non esposto sul box CTA della landing.

### Verdict CTA: **Misaligned** (2 critici + 2 medi + 4 bassi)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — P4]** Correggere link Iren rotto: `/luce-gas/fornitori-energia-elettrica/iren-2/` -> `/luce-gas/fornitori-energia-elettrica/iren/` (card "Potrebbe interessarti anche"). Target corretto esiste nel pool.
2. **[Critico — P5]** Aggiornare orari CTA sabato da **17:00 -> 17:30** (2 blocchi identici) + esporre numero **02 94 75 68 03** nei box "Chiama Papernest". Fonte: papernest.it/contact live (2026-04-24).
3. **[Medio — P2]** Aggiungere sotto tabella prezzi: "*Prezzi aggiornati ad aprile 2026 — fonte: windtreluceegas.it*" con link outbound. Verificare manualmente prima del go-live: 13 €, 7,50 €, 5,50 € + data indipendenza 1° gennaio 2026 (oggi flag DA VERIFICARE).
4. **[Medio — P3]** Riscrivere 2 periodi lunghi dell'intro (27.7 parole/frase, Gulpease 47) per portare media pagina da 51.4 in range 55-70. Correggere ortografia CTA: "*ed il Sabato*" -> "*e il sabato*"; H2 "*a aprile*" -> "*ad aprile*"; giorni settimana minuscoli.
5. **[Medio — P4]** Sostituire 3 anchor "Scopri di piu" (Wekiwi/Iren/Engie) con titolo pagine correlate. Uniformare brand "WindTre" (mai "Windtre" o "Wind Tre"). Uniformare lessico "tariffa/offerta/contributo/quota fissa".

---

## Note di verifica

- **Link pool**: `data/link_pool.json` datato 17 apr 2026 (7 gg, entro soglia 30 gg). 13/13 target verificati contro pool (12 OK + 1 MISS `/iren-2/`).
- **WebFetch su windtreluceegas.it**: permesso negato -> fact-check prezzi/date etichettati "DA VERIFICARE" (onesta > invenzione).
- **WebFetch su papernest.it/contact**: OK — orari e telefono ufficiali confermati.
- **Script eseguiti**: `score_headings.py` (page_verdict GREEN, avg_ai 1.7, avg_spam 0.0), `compute_gulpease.py` (4 campioni, media 51.4 fuori range).
- **Cannibalization check**: flag leggera con /windtre/numero-verde-contatti-assistenza/ (4 token condivisi in H1). Raccomandata riduzione H2 #3 sulla pagina audita.
