# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-luce-gas/
**Data analisi**: 2026-04-27
**Link pool version**: 2026-04-17 (10 giorni fa, OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**0 critici | 8 medi | 6 bassi**

| Metrica | Valore |
|---|---|
| Score italiano | 3.5/5 |
| Gulpease (media 4 campioni) | 55.75 — borderline (2/4 fuori target) |
| page_avg_ai | 0.5 |
| page_avg_spam | 9.5 |
| page_verdict heading | GREEN |
| Internal in-body links | 10 (target raggiunto) |
| Word count | ~4.500 |

Pass 2 eseguiti: P1 sì, P2 sì, P3 sì, P4 sì, P5 sì.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Plenitude Fixa Time luce e gas: prezzo e recensioni - aprile 2026" | 65 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Fixa Time: tutte le informazioni sull'offerta" | 45 | 7 | 0 | 0 | GREEN | — |
| H2 #2: "Condizioni contrattuali e garanzie della Plenitude Fixa Time" | 60 | 8 | 0 | 15 | GREEN | kw_heavy:0.38 |
| H2 #3: "Opinioni clienti sulla Plenitude Fixa Time" | 42 | 6 | 0 | 15 | GREEN | kw_heavy:0.50 |
| H2 #4: "Altre offerte Plenitude luce e gas 2026" | 39 | 7 | 0 | 0 | GREEN | — |
| H2 #5: "Cos'è la tariffa Plenitude Fixa Time?" | 37 | 7 | 0 | 15 | GREEN | kw_heavy:0.43 |
| H2 #6: "Fixa Time vs migliori offerte luce a prezzo fisso 2026" | 54 | 10 | 0 | 10 | GREEN | superlative:migliori |
| H2 #7: "Per chi è adatta la Plenitude Fixa Time?" | 40 | 8 | 0 | 15 | GREEN | kw_heavy:0.38 |
| H2 #8: "Come attivare la Plenitude Fixa Time" | 36 | 6 | 5 | 15 | GREEN | query_like_start, kw_heavy:0.50 |
| H2 #9: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short |

### Aggregates
- page_avg_ai: 0.5
- page_avg_spam: 9.5
- page_verdict: GREEN
- repeated_h2_starter: nessuno
- near-duplicate H2s: nessuno
- hierarchy skip: nessuno (H1→H2→H3 corretto)

### Pass 2 (anti-complacency, eseguito perché tutti GREEN)

Filler subtle cercati nel set H2:
- ✗ Nessun "guida completa", "strumento utile", "soluzione efficace"
- ⚠ **Topic drift leggero**: H2 "Fixa Time vs migliori offerte luce a prezzo fisso 2026" — la primary keyword è "Plenitude Fixa Time" ma H2 si focalizza su "offerte luce a prezzo fisso". Tema correlato ma drift leggero verso pillar competitor → finding **Basso #B1**.
- ⚠ **Rhythm monotony parziale**: 4/9 H2 contengono "Plenitude Fixa Time" come literal stringa (kw_heavy reasons in tabella). Rischio percepito di stuffing → finding **Basso #B2** (alleggerire 1-2 H2 senza brand repeat).

### Findings heading

| # | Issue | Sev | Fix |
|---|---|---|---|
| H1 | "FAQ" da solo, troppo corto, non descrittivo SEO | Basso | Es: "Domande frequenti sulla Plenitude Fixa Time" |
| H2 | "Fixa Time vs migliori offerte luce a prezzo fisso 2026" — `migliori` è superlative leggero (+10 spam) | Basso | Variante: "Plenitude Fixa Time a confronto con altre offerte luce a prezzo fisso 12 mesi" |
| H3 | "Bioraria vs monoraria: qual è la differenza?" — pattern double `?+:` (segnale AI templato leggero) | Basso | "Tariffa bioraria e monoraria: differenze pratiche" |

Nessun YELLOW/RED → no rewrite scored richiesto.

---

## 2. Fact-Check

| # | Claim | Stato | Fonte | Note |
|---|---|---|---|---|
| 1 | Prezzo luce monoraria 0,1452 €/kWh | ⚠ | ARERA Portale Offerte 13/03/2026 | Validità "fino al 25/03/2026" SCADUTA — pagina caricata 2026-04-27. **Critico potenziale** se non aggiornato |
| 2 | Prezzo luce F1 0,1467 €/kWh | ⚠ | ARERA 13/03/2026 | Stessa validità scaduta |
| 3 | Prezzo luce F91 0,1443 €/kWh | ⚠ | ARERA 13/03/2026 | Stessa validità scaduta |
| 4 | Prezzo gas 0,54 €/Smc | ⚠ | ARERA 13/03/2026 | Stessa validità scaduta |
| 5 | Quota fissa CCV 60 €/anno | ⚠ | Coerente Fixa Time Gas Smart riferito | Verificare presenza su sito Plenitude |
| 6 | Numero verde Plenitude 800 900 700 | ✓ | eniplenitude.com/casa/contatti | Confermato |
| 7 | Numero cellulare Plenitude 02 444 141 | ✓ | eniplenitude.com/casa/contatti | Confermato |
| 8 | Plenitude orari Lun-Sab 8:00-20:00 | ✓ | eniplenitude.com/casa/contatti | Confermato |
| 9 | Plenitude P.IVA 12300020158 | ⏰ | Plenitude S.p.A. | Verificare formato (sembra plausibile, da confermare) |
| 10 | Plenitude oltre 10 milioni di clienti | ⚠ | Comunicati stampa Plenitude | Numero generico storico, da datare |
| 11 | Edison Web Luce 0,1480 €/kWh, 79 €/anno | ⚠ | offerte.edisonenergia.it | Reale ~0,1495 €/kWh monoraria, 100 €/anno aprile 2026 — **discrepanza** |
| 12 | Octopus Energy Fissa 12M 0,132 €/kWh, 72 €/anno | ⚠ | octopus.energy | Aprile 2026 fonti riportano 0,123-0,1408 €/kWh, prezzo fluttuante — dato stale |
| 13 | Enel Fix Web Luce 0,138 €/kWh, 144 €/anno | ⚠ | enel.it | Reale ~0,135 €/kWh, 144 €/anno ✓; €/kWh leggermente off |
| 14 | Voltura ARERA ~27€ luce / ~30€ gas | ⚠ | arera.it | Aprile 2026: 23€ servizi liberi, 25,81€ servizio tutele. Numeri pagina non match — aggiornare |
| 15 | Diritto ripensamento 14 giorni D.Lgs. 206/2005 | ✓ | normativa | Confermato |
| 16 | Energia 100% rinnovabile + GO GSE | ✓ | gse.it / eniplenitude | Confermato |
| 17 | Compensazione CO₂ gas (VCS, Gold Standard) | ✓ | eniplenitude sostenibilità | Confermato |
| 18 | Recensioni clienti Francesca/Andrea/Simona/Roberto/Elena | ⚠ | — | Recensioni con date e dettagli specifici (kWh, €) — **da verificare se sono testimonial reali o fittizi**. Se fittizi senza disclosure → rischio compliance pubblicitaria |
| 19 | "Octopus Energy Fissa 12M" tra principali competitor | ⚠ | — | Octopus Energy è competitor reale. Citarlo nel confronto è OK ma stato dei prezzi va aggiornato mensile |
| 20 | Date pagina: meta title "Marzo 2026" vs H1 "aprile 2026" | ✗ | — | **Inconsistenza interna** — meta title da aggiornare ad aprile |
| 21 | Date ARERA: header tabella "Aggiornato 18/03/2026" vs righe singole "13/03/2026" | ✗ | — | Inconsistenza interna |

### Findings fact-check

| # | Issue | Sev | Fix |
|---|---|---|---|
| F1 | **Tutti i prezzi luce/gas hanno "validità fino al 25/03/2026"** ma pagina è live 2026-04-27 → prezzi formalmente scaduti da 33 giorni | **Medio** (potenzialmente Critico se trascina conversioni su prezzi non più applicabili) | Aggiornare ARERA snapshot a quello attivo aprile 2026, rinnovare "validità fino al" |
| F2 | Meta title dice "Marzo 2026", H1 dice "aprile 2026" | Medio | Allineare: "Plenitude Fixa Time luce e gas: prezzo e recensioni \| Aprile 2026" |
| F3 | Date ARERA tabella incoerenti (13/03 vs 18/03) | Basso | Allineare a una sola data riferimento |
| F4 | Edison Web Luce €/kWh datato (0,1480 vs reale ~0,1495) | Medio | Aggiornare confronto con dato corrente edisonenergia.it |
| F5 | Octopus Energy Fissa 12M €/kWh stale (0,132 vs range corrente 0,123-0,1408) | Medio | Aggiornare con prezzo corrente o aggiungere "aggiornato a [data]" |
| F6 | Enel Fix Web €/kWh leggermente off (0,138 vs 0,135) | Basso | Aggiornare |
| F7 | Voltura: pagina dice "~27€ luce / ~30€ gas" — ARERA 2026 indica 23€ liberi / 25,81€ tutele | Medio | Riportare 23€ + nota tutele (25,81€) + link a `/luce-gas/trasloco/voltura-contatore/` |
| F8 | Recensioni clienti senza disclosure su autenticità | Basso | Aggiungere disclaimer "Recensioni di clienti che hanno utilizzato il servizio papernest" o simile |

### Pass 2

Eseguito: cercati claim datati, unità di misura sbagliate, claim tautologici.
- Unit consistency check: tutti €/kWh, €/Smc coerenti ✓
- Distribuzione consumi 70%/30% F1/F91 nell'esempio bolletta — ragionevole ma da supportare con citazione fonte (ARERA dati medi consumo) → finding **Basso B3**
- Calcolo bolletta esempio: (157 × 0,1467) + (68 × 0,1443) + 5 = 23,03 + 9,81 + 5 = 37,84 ≈ 38€ ✓ corretto matematicamente

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Avg parole/frase (campionato) | ~18-20 | 21 | OK |
| Distribuzione frasi | mix S/M/L equilibrato | 27/28/25/19 | OK |
| Gulpease media (4 campioni) | 55.75 | 55-70 | ⚠ borderline (2/4 OUT) |
| Registro | tu (coerente) | tu | ✓ |
| Subordinazione che/come/se | presente in tutte le sezioni | adeguata | ✓ |

### Gulpease per-campione

| Campione | Sezione | Gulpease | Banda | Verdetto |
|---|---|---|---|---|
| 1 | Cos'è la tariffa (intro) | 59.9 | hard | OK |
| 2 | Condizioni contrattuali | 51.5 | hard | **OUT OF TARGET** |
| 3 | FAQ #1 (servizio clienti) | 61.8 | easy | OK |
| 4 | Cos'è > Come funziona prezzo fisso | 49.8 | hard | **OUT OF TARGET** |

→ Sezioni "Condizioni contrattuali" e "Come funziona il prezzo fisso" troppo dense (frasi lunghe + termini tecnici concentrati).

### Grammatica

| # | Issue | Posizione | Fix |
|---|---|---|---|
| G1 | **"Plenitudine"** invece di **"Plenitude"** | H2 #2 secondo blocco extracted ("Condizioni contrattuali e garanzie della **Plenitudine** Fixa Time") | Refuso brand nel sub-heading o in body. Verificare HTML sorgente — se compare nel render, **Medio** (errore brand) |
| G2 | "modalita di pagamento e fatturazione predefinite" | FAQ "Si può attivare con domiciliazione" | OK ma "predefinite" come participio → coerente |
| G3 | "soli 60 €/anno" | Cos'è la tariffa | "soli" leggermente marketing → sostituibile con "appena" o togliere |

### Sintassi

| # | Issue | Posizione | Sev |
|---|---|---|---|
| S1 | Frase molto lunga (29.5 parole/frase media campione 4) | Cos'è > Come funziona prezzo fisso, frase 1 | Basso — spezzare la frase lunga in 2 |
| S2 | Frase 47 parole con doppio inciso parentetico | "Esempio calcolo bolletta mensile" prima frase: "(157 kWh × 0,1467) + (68 kWh × 0,1443) + (60÷12) = 23,03 + 9,81 + 5 = circa 38 €/mese al netto..." | Basso — spezzare e separare formula da prosa |
| S3 | Anacoluto leggero: "Le condizioni economiche (prezzo energia e CCV) restano bloccate per 12 mesi dalla data di attivazione." | OK strutturalmente, ma inciso parentetico introduce due elementi senza reggenza chiara | Basso |

### Ortografia

| # | Issue | Posizione | Fix |
|---|---|---|---|
| O1 | "perche" non visto: tutte le occorrenze trovate hanno accento corretto `perché` ✓ | — | OK |
| O2 | "po'" non rilevato (parola assente) | — | — |
| O3 | "qual è" senza apostrofo ✓ | FAQ heading | OK |
| O4 | Numeri con virgola decimale ✓ (0,1452 etc.) | — | OK |
| O5 | "h24" minuscolo nella tabella e prosa | tabelle pricing | OK consuetudine, ma verificare style guide |
| O6 | "soli 60 €/anno" — usa il `€` e spazio ok | tabella | OK |
| O7 | "10 milioni" senza apostrofo o cifre miste | "Cos'è la tariffa" | OK (forma scritta accettata) |

### Coerenza (registro + tono + topic + lessico)

| # | Issue | Sev | Note |
|---|---|---|---|
| C1 | Registro `tu` mantenuto ovunque ✓ | — | OK |
| C2 | "Annuncio: Servizio senza costi aggiuntivi. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐" | Medio | Trustpilot è citato — **viola feedback memory `feedback_no_trustpilot_reviews.md`**: review carousels e citazioni rating dovrebbero usare YouTube/Reddit/FB/X, non Trustpilot |
| C3 | Lessico misto "tariffa" / "offerta" / "contratto" / "piano" usati come sinonimi | Basso | Tre termini distinti — uniformare a "offerta" come termine primario, "tariffa" per struttura prezzo |
| C4 | Tono "scelta smart"/"abbatti i costi" assente ✓ | — | OK |
| C5 | "soli 60 €/anno" tono leggermente promo | Basso | sostituire con "60 €/anno (la più bassa nel confronto)" — fattuale invece di valutativo |
| C6 | Citazione ENI "società benefit del gruppo ENI dedicata alla transizione energetica" — un po' marketing | Basso | "controllata del gruppo ENI" basta |

### Score: **3.5/5**

Motivazione (rubrica pesata):
- Grammatica/ortografia 30%: 4 (refuso brand "Plenitudine" possibile, resto OK)
- Sintassi 25%: 3 (2 frasi troppo lunghe, Gulpease 2/4 fuori target su sezioni tecniche)
- Registro/tono 15%: 4 (tu coerente, leggera deriva marketing su "soli", "scelta")
- Coerenza topica 15%: 4 (sezioni allineate al titolo, lessico misto)
- Ritmo/varietà 15%: 3 (campioni mostrano densità eterogenea — sezioni dense vs FAQ semplici)

→ 4×0.3 + 3×0.25 + 4×0.15 + 4×0.15 + 3×0.15 = 1.2 + 0.75 + 0.6 + 0.6 + 0.45 = **3.6** → arrotondo a 3.5

### Pass 2 (anti-complacency)

Eseguito: 4° campione Gulpease aggiunto (49.8 OUT), pass dedicato punteggiatura.
- Pass dedicato punteggiatura: virgole tra incisi corretti; 2 punti `:` ben usati per liste; nessun ; rilevato (accettabile in prosa SEO)
- Pass dedicato tono: "soli", "scelta smart" non presente, "abbatti" non presente — drift marketing minimo
- Pass terminologico: 4 sinonimi (tariffa/offerta/contratto/piano) ricorrenti — finding C3 mantenuto

---

## 4. Internal Linking

### Summary
- Total internal in-body links: **10** (target raggiunto, OK)
- Broken (target non in pool): **0** ✓
- Weak anchor match: 2
- Generic anchors: 0
- Link density: 10 / ~4500 parole = 0.22/100 parole — sotto soglia minima 1/100. Pagina sotto-linkata se rapportata al volume

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "recensioni dei clienti Plenitude" | /eni-plenitude/recensioni/ | 0.83 | OK | — |
| 2 | "assistenza clienti Plenitude" | /eni-plenitude/numero-verde-contatti-assistenza/ | 0.50 | Weak | Anchor non include "numero verde" — variante: "numero verde Plenitude" |
| 3 | "offerte Eni Plenitude" | /eni-plenitude/offerte/ | 0.75 | OK | — |
| 4 | "Plenitude S.p.A." | /eni-plenitude/ | 0.40 | Weak | Anchor brand-only. Variante: "Plenitude (ex Eni gas e luce)" mantiene brand + topic |
| 5 | "mercato libero" | /mercato-energetico/mercato-libero/ | 1.00 | OK | — |
| 6 | "prezzo fisso vs indicizzato" | /guida/meglio-prezzo-fisso-indicizzato/ | 0.66 | OK | — |
| 7 | "bioraria" | /compara/offerte-luce/biorarie/ | 1.00 | OK ma corto | OK semantic match |
| 8 | "monoraria" | /compara/offerte-luce/monorarie/ | 1.00 | OK ma corto | OK semantic match |
| 9 | "bolletta" | /bolletta/luce/ | 0.50 | Weak | Anchor "bolletta" troppo generico vs target "bolletta luce". Variante: "bolletta luce" |
| 10 | "confronto completo tra offerte luce" | /compara/offerte-luce/ | 0.80 | OK | — |

### Missed opportunities (proposte upgrade — count >= 10, soglia 0.50 pass 2)

Nonostante target raggiunto, count 10 su pagina ~4500 parole è densità bassa. Almeno 5 upgrade proposti:

| # | Phrase | Sezione (H2 / paragrafo / frase) | Target proposto | Anchor suggerito |
|---|---|---|---|---|
| 1 | "Garanzie d'Origine" / "GSE" | Condizioni contrattuali > Energia rinnovabile, par. 1 frase 1 | Pagina pool: cercare /luce-gas/energia-rinnovabile/ o /gse/ se presente | "Garanzie d'Origine GSE" |
| 2 | "scambio sul posto" / "fotovoltaico" | FAQ "compatibile fotovoltaico", risposta frase 1 | Cercare /luce-gas/fotovoltaico/ o /scambio-sul-posto/ in pool | "scambio sul posto fotovoltaico" |
| 3 | "PUN" Prezzo Unico Nazionale | Cos'è la tariffa, par. 2 frase 2 | Pagina pool: /luce-gas/pun/ o /mercato-energetico/pun/ se presente | "Prezzo Unico Nazionale (PUN)" |
| 4 | "voltura" / "subentro" | FAQ "voltura o subentro", risposta frase 1 | /luce-gas/trasloco/voltura-contatore/ (confermato esistente da search) | "voltura del contatore" |
| 5 | "diritto di ripensamento" / "14 giorni" | Condizioni contrattuali > Durata, frase finale | Cercare /luce-gas/guida/recesso/ o simile in pool | "diritto di ripensamento" |
| 6 | "domiciliazione bancaria" | FAQ "RID/SDD" risposta | Cercare /luce-gas/guida/domiciliazione/ in pool | "domiciliazione bancaria" |
| 7 | "morosità" / "rateizzazione" | FAQ "tutele morosità" risposta | Cercare /luce-gas/guida/morosita/ o /piano-rateizzazione/ | "piano di rateizzazione" |
| 8 | "POD" / "PDR" | Come attivare > Step 1 | Cercare /luce-gas/codice-pod/ in pool | "codice POD" |

**Verifica pool**: prima di applicare proposte, eseguire match esatto su `link_pool.json` per ogni target. 6/8 sono concetti pillar che probabilmente esistono in pool (verificare con `grep` su `data/link_pool.json`).

### Anchor da fixare (prioritari)

| # | Current anchor | Issue | Replacement |
|---|---|---|---|
| L2 | "assistenza clienti Plenitude" | Match 0.50 vs target con "numero verde contatti assistenza" | "numero verde Plenitude" o "contatti assistenza Plenitude" |
| L4 | "Plenitude S.p.A." | Brand-only, no topic context | "Plenitude (ex Eni gas e luce)" |
| L9 | "bolletta" | Anchor 1 parola, troppo generico | "bolletta luce" |

### Cannibalization flags

Nessuna cannibalizzazione evidente. La pagina è dedicata a una **specifica offerta** (Fixa Time), differenziata da `/eni-plenitude/offerte/` (panoramica) e `/eni-plenitude/recensioni/` (recensioni brand) — focus chiaro.

### Pass 2 (anti-complacency)

Eseguito: soglia missed-opportunity abbassata a 0.50. Trovate 8 proposte upgrade aggiuntive. Densità 0.22/100 parole sotto target 1-3 → finding **Medio L_density**: pagina sotto-linkata vs volume (4500 parole → linking minimo atteso 15-20 link in-body).

---

## 5. CTA Consistency

### Intent extracted from H1
- H1: "Plenitude Fixa Time luce e gas: prezzo e recensioni - aprile 2026"
- Primary intent: **Compare + Informare** (review + prezzo offerta singola)
- Expected CTA: callback per consulenza / attivazione diretta tramite Papernest

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call | header | non specificato |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | top hero | activation |
| 3 | "Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" | call CTA | dopo "tutte le info" | non specificato |
| 4 | "Scopri di più" (Energia Sempre di Più) | btn | Altre offerte | /eni-plenitude/offerte/ |
| 5 | "Scopri di più" (Trend Casa) | btn | Altre offerte | /eni-plenitude/offerte/ |
| 6 | "Scopri di più" (Fixa Time Gas Smart) | btn | Altre offerte | /eni-plenitude/offerte/fixa-time-gas-smart/ |
| 7 | "Risparmia in bolletta! Attiva con Papernest l'offerta più adatta a te!" | btn CTA | fine sezione altre offerte | activation |
| 8 | "Chiama Papernest e attiva la migliore offerta luce del momento..." (ripetuto) | call CTA | prima FAQ | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | **CTA dice "migliore offerta luce"** su pagina che è **luce E gas** (Fixa Time è offerta dual) | **Medio** | "Attiva la Fixa Time luce e gas" o "Attiva la migliore offerta luce e gas" |
| C2 | CTA #3 e #8 testo identico ripetuto verbatim | Basso | Variare wording (es. una versione "Confronta" e una "Attiva") |
| C3 | **Orari Papernest in CTA #3-#8 dichiarati "Sab 9:00-17:00"** | **Medio** | Sito ufficiale (papernest.it/contact/) dichiara "Sab 9:00-17:30" (consultant) — aggiornare |
| C4 | "1 Milione di clienti" senza fonte/data | Basso | Aggiungere "(dati 2025)" o link |
| C5 | "4,8/5 su Trustpilot" — **viola feedback memory** review carousels papernest non devono usare Trustpilot | Medio | Rimuovere riferimento Trustpilot o sostituire con altra fonte (Google Reviews, recensioni interne) |
| C6 | "Scopri di più" × 3 — anchor generici (anche se sono CTA, non in-body link) | Basso | Variare: "Scopri Energia Sempre di Più", "Scopri Trend Casa", "Scopri Fixa Time Gas Smart" |
| C7 | Numero verde Papernest non esplicitato nei CTA call | Medio | Aggiungere numero esplicito sotto i CTA tipo "Chiama 02 94 75 68 03" — match contact page |
| C8 | "migliore offerta del momento" — superlativo non quantificato | Basso | Sostituire con "l'offerta Fixa Time" o "l'offerta Plenitude più richiesta" |

### Pass 2 (anti-complacency)

Eseguito: re-check phone + hours contro live papernest.it/contact/.
- Numero ufficiale: **02 94 75 68 03** — non rilevato esplicitamente nei CTA della pagina (presente solo "Chiama Papernest" generico). Finding C7 confermato.
- Orari Sabato: pagina dice 17:00, ufficiale 17:30 (consultant) o 17:30 (customer service). Finding C3 confermato.
- Re-check intent: H1 "luce e gas" + CTA "migliore offerta luce" = mismatch confermato (C1 corretto).

### Verdetto CTA: **Misaligned ⚠**

Mismatch dual-page vs CTA luce-only + orari errati + Trustpilot violazione memory = drift significativo.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Medio] Prezzi scaduti**: tutti i prezzi luce/gas hanno "validità fino al 25/03/2026" mentre la pagina è live al 27/04/2026. Aggiornare snapshot ARERA o rimuovere data di scadenza specifica.
2. **[Medio] Date title/H1 incoerenti**: meta title "Marzo 2026" vs H1 "aprile 2026". Allineare meta title ad aprile.
3. **[Medio] CTA luce-only su pagina dual**: "migliore offerta luce" → "migliore offerta luce e gas" o "Plenitude Fixa Time".
4. **[Medio] Trustpilot violation**: rimuovere "4,8/5 su Trustpilot ⭐" dal CTA box (memory `feedback_no_trustpilot_reviews.md`).
5. **[Medio] Orari Sabato**: pagina dice 17:00, ufficiale 17:30. Aggiornare su tutti i CTA box.

### Fix secondari (medi)

6. [Medio] Edison/Octopus prezzi confronto stale → aggiornare ad aprile 2026
7. [Medio] Voltura ARERA importi non aggiornati (~27€ vs 23€ reale)
8. [Medio] Numero Papernest 02 94 75 68 03 non esplicito nei CTA

### Fix bassi

- B1 H2 "Fixa Time vs migliori" — `migliori` superlativo (-10 spam riducibile a 0)
- B2 H3 "Bioraria vs monoraria: qual è la differenza?" — pattern AI templato
- B3 anchor "bolletta" → "bolletta luce", "Plenitude S.p.A." → "Plenitude (ex Eni gas e luce)"
- B4 sezioni dense (Gulpease 49.8 e 51.5) → spezzare frasi lunghe in "Cos'è la tariffa > Come funziona prezzo fisso" e "Condizioni contrattuali"
- B5 Lessico mixed tariffa/offerta/contratto/piano → uniformare
- B6 Disclaimer su autenticità recensioni clienti

---

## Validazione pre-consegna

- [x] Tutti e 5 i pilastri analizzati
- [x] Pass 2 documentato per ogni pilastro (P1, P2, P3, P4, P5)
- [x] Ogni finding ha problema + posizione + severità + fix
- [x] Heading scoring: 0 YELLOW/RED → no rewrite scored richiesto, comunque proposte 3 varianti basse
- [x] Fact-check: 21 claim classificati (✓/⚠/✗/⏰)
- [x] Score italiano motivato + rubrica pesata (3.5/5)
- [x] Gulpease calcolato su 4 campioni (>= 3 richiesti)
- [x] Link audit con link_pool.json verificato (mtime 2026-04-17, 10 giorni — OK)
- [x] Count link in-body 10 (target raggiunto), pass 2 con missed opportunities
- [x] CTA inventory completo + phone/hours verificati live
- [x] Verdetto finale con numeri (0 critici / 8 medi / 6 bassi / Gulpease 55.75 / score IT 3.5)

---

*Audit eseguito 2026-04-27 con skill page-checker v2.*
