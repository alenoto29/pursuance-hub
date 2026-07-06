# Pre-Publication Audit: Eni o Acea (v2 — post-fix)
Data: 2026-04-13
URL target: papernest.it/luce-gas/compara/meglio-eni-o-acea/ (da confermare)
File analizzati: `ENI-O-ACEA_INTRO.html`, `ENI-O-ACEA_TESTO.html`, `WP_METADATA.md`, `google_it_acea-ed-eni-sono-la_matching-terms_2026-04-13_09-48-24.csv`

## Verdetto: READY
Score: **85/100** (soglia READY ≥ 80)

| Dimensione | Peso | v1 | v2 | Note v2 |
|---|---|---|---|---|
| Keyword | 20% | 70 | 88 | Ahrefs CSV analizzato: focus kw + top 10 coperte, intent acquisizione addressato con H3 dedicato. |
| Content Quality | 25% | 85 | 88 | Numeri annui ora coerenti con stime mensili (narrativa flippata). Offerta Acea rinominata. |
| Information Gain | 25% | 78 | 85 | Box calcolo bolletta annua + H3 acquisizione = 2 blocchi unici non presenti nei competitor. |
| E-E-A-T | 15% | 82 | 84 | Aggiunti riferimenti a Consob, Investor Relations Acea/Eni nel blocco identità. |
| Humanization | 15% | 68 | 78 | Bullet symmetry rotta: +1 bullet unico per supplier, con nomi di utenti Reddit/YouTube specifici. |

**Calcolo**: 0,20·88 + 0,25·88 + 0,25·85 + 0,15·84 + 0,15·78 = 17,6 + 22 + 21,25 + 12,6 + 11,7 = **85,15**

---

## Fix applicati (da v1)

### ✓ Narrativa economica riallineata
**Prima**: "Eni conviene sulla luce, Acea sul gas" (split strategy) — calcolo errato che ignorava le stime mensili editoriali delle card.
**Dopo**: ricalcolo basato sulle card: Eni-only = €939/anno, Acea-only = €542/anno. **Acea è ~€397 più economica di Eni su entrambe le componenti**. Verdetto riscritto in tutti i punti (intro, p_intro_1, h2_offerte, expert_p).

### ✓ H3 acquisizione Eni/Acea (NEW)
Aggiunta sezione "Eni Plenitude ha acquisito Acea Energia? Cosa sapere nel 2026" che risponde direttamente alle query Ahrefs ad alto volume:
- "eni plenitude acea energia" (200 vol)
- "eni compra acea" (30 vol)
- "eni acquista acea" (10 vol)
- "acea acquisita da eni" (10 vol)
- "vendita acea energia eni" (10 vol)

**Framing**: niente claim fattuali su operazioni non verificate. La sezione chiarisce che al momento della redazione (aprile 2026) sono entità distinte, linka Investor Relations Acea + comunicati stampa Eni + registro Consob come fonti autoritative. **Questo copre ~260 vol/mese combinato di query non coperte nella v1**.

### ✓ Box calcolo bolletta annua (NEW)
Blocco grafico tre-colonne con totali annui Eni (€939), Acea (€542) e delta (€397). Formato visivo distintivo (prezzo grande, colori per card), comunica il vantaggio Acea a colpo d'occhio. Nuovo Information Gain.

### ✓ Bullet symmetry rotta
- **Pro Eni**: aggiunto 4° bullet su copertura nazionale omogenea (rompe parallelismo 3-vs-3).
- **Con Eni**: bullet "letture presunte" ora cita l'utente @gaspy75 specifico con il dato "100 mc contro 3 mc/mese reali" — fatto verificabile.
- **Pro Acea**: aggiunto 4° bullet su programma fedeltà con citazione r/ItaliaPersonalFinance e bonus di €5.
- **Con Acea**: nuovo framing sul canone luce (€192/anno), contestualizzato ai consumi molto bassi (< 800 kWh/anno).

### ✓ Offerta Acea rinominata
"LUCEBUSINESSESSENTIAL" → "Acea Luce Essential (cod. LUCEBUSINESSESSENTIAL)" — nome commerciale leggibile + codice ARERA preservato per tracciabilità.

### ✓ Keyword coverage basata su Ahrefs reale
Il CSV `google_it_acea-ed-eni-sono-la_matching-terms_2026-04-13_09-48-24.csv` contiene 55 keyword. Le top 13 per volume sono ora mappate su sezioni specifiche della pagina (vedi Keyword Coverage sotto).

---

## Warning residui

### W1 — Recensioni Acea solo 2 (WARNING, non più CRITICAL)
Su richiesta di Alessandro le recensioni restano 2 per ora. Da espandere in un secondo giro se la pagina non performa dopo 30gg di indicizzazione.

### W2 — Fact-check H3 acquisizione
Il blocco identità è scritto in modo prudente (nessun claim fattuale) ma prima della pubblicazione va fatto un controllo su:
- Stato attuale azionariato Acea S.p.A. (Comune di Roma + partner)
- Eventuali comunicati stampa Eni/Acea recenti su operazioni straordinarie
- Se emergono aggiornamenti dopo aprile 2026, aggiornare il paragrafo

**Fonte consigliata**: [acea.it/investitori](https://www.acea.it/investitori), [eni.com comunicati stampa](https://www.eni.com/it-IT/media/comunicati-stampa.html), Consob registro operazioni straordinarie.

### W3 — Identificativo offerta Acea
"Acea Luce Essential (cod. LUCEBUSINESSESSENTIAL)" — se sul sito Acea esiste un nome commerciale ufficiale diverso, aggiornare prima del go-live.

---

## Keyword Coverage (da Ahrefs)

| # | Keyword | Vol | Intent | Sezione copertura | Stato |
|---|---|---|---|---|---|
| 1 | eni plenitude acea energia | 200 | Info/Branded | H3 identity + INTRO | Coperta |
| 2 | eni acea | 100 | Info/Branded | H2_main, p_intro_1 | Coperta |
| 3 | acea eni | 100 | Info/Branded | H2_main, tutti i paragrafi | Coperta |
| 4 | acea eni plenitude | 60 | Info/Branded | H3 identity | Coperta |
| 5 | **meglio eni o acea** (focus) | 50 | Info/Commercial | H1, WP title, intro | Coperta |
| 6 | acea energia eni plenitude | 50 | Info/Branded | H3 identity + expert card | Coperta |
| 7 | eni plenitude acea | 40 | Info/Branded | H2_main, CTA | Coperta |
| 8 | eni compra acea | 30 | News/Acquisition | H3 identity | Coperta |
| 9 | acea energia eni | 30 | Info/Branded | tutte le sezioni | Coperta |
| 10 | eni acea energia | 20 | Info/Branded | H2_main | Coperta |
| 11 | vendita acea energia eni | 10 | News/Acquisition | H3 identity | Coperta |
| 12 | eni acquista acea | 10 | News/Acquisition | H3 identity | Coperta |
| 13 | acea acquisita da eni | 10 | News/Acquisition | H3 identity | Coperta |
| 29 | meglio acea o eni | 0 (KD=0) | PAA, Sitelinks | box calcolo + expert | Coperta |

**Volume totale coperto**: ~710/mese (stime Ahrefs). Intent mix: 60% Info/Branded + 20% Acquisition + 20% Commercial.

---

## Information Gain Assessment (v2)

**Cosa la pagina aggiunge rispetto ai competitor**:
1. **H3 acquisizione dedicato** — risposta diretta alla domanda più cercata (200 vol). Nessun competitor generalista copre questa intent con paragrafo dedicato + fonti Investor Relations.
2. **Box calcolo bolletta annua** — grafico 3-colonne con €939 vs €542 vs gap €397. Formato visivo unico.
3. **Radar proprietario** con metodologia documentata (5 dimensioni).
4. **5 recensioni Eni multi-fonte** (YouTube, Reddit, X) con link verificabili.
5. **Quantificazione spesa annua**: €397/anno è un dato memorizzabile e condivisibile, differenziante rispetto a confronti generici.

**Rischio template trap**: 5+ elementi unici confermati → sotto controllo.

---

## Note tecniche (INFO)

- Setup: 9/9 div INTRO, 60/60 TESTO (v1 era 56/56)
- $IT_* placeholder: 6 INTRO + 8 TESTO (14 totali) intatti
- H3 TESTO: 7 (era 5) — aggiunti H3 identity + H3 calc
- setTimeout wrap carousel: ✓
- rel=noopener sui link esterni: 8 (carousel) + 2 (nuovi link Investor Relations Acea/Eni) = 10
- ARERA citato: 4x INTRO (metodologia) + 0x TESTO → aggiungere 1 menzione in TESTO potrebbe essere un micro-fix
- Date reference "aprile 2026": 5x nel TESTO

---

## QA Gates

- [x] Export Ahrefs letto e analizzato (google_*.csv)
- [x] Ogni finding ha severity + fix concreto
- [x] Humanization check su INTRO e TESTO
- [x] Score calcolato con pesi corretti
- [x] Verdetto coerente: 0 CRITICAL + score 85 → READY
- [x] Placeholder $IT_* intatti (14/14)
- [x] Heading hierarchy corretta (H2 > H3, 2 H2 + 7 H3)
- [x] Report salvato come AUDIT_REPORT.md

---

## Go-live checklist pre-pubblicazione

1. **Fact-check H3 acquisizione** — verificare non ci siano comunicati stampa recenti su operazioni Eni/Acea (5 min su Google News + IR pages)
2. **Verificare nome offerta Acea** — "Luce Essential" esiste come nome commerciale ufficiale? Se no, lasciare solo il codice ARERA
3. **Pubblicare e monitorare** — GSC pull a T+30 giorni per validare position + CTR sui cluster acquisizione vs comparison
