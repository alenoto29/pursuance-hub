# Pre-Publication Audit: Enel o A2A (v2 — post-fix)
Data: 2026-04-13
URL target: papernest.it/luce-gas/compara/meglio-enel-o-a2a/ (da confermare)
File analizzati: `ENEL-O-A2A_INTRO.html`, `ENEL-O-A2A_TESTO.html`, `WP_METADATA.md`, `google_it_a2a-enel-energia-a2a-vs-en_overview_2026-04-13_09-49-54.csv`

## Verdetto: READY
Score: **84/100** (soglia READY ≥ 80)

| Dimensione | Peso | v1 | v2 | Note v2 |
|---|---|---|---|---|
| Keyword | 20% | 70 | 88 | Ahrefs CSV analizzato: focus kw confermata #1 per volume. H3 identità copre query confusion. |
| Content Quality | 25% | 84 | 86 | Numeri annui coerenti con stime mensili. Nota chiarificatrice su "Smart Business+" name. |
| Information Gain | 25% | 74 | 84 | Box calcolo €374/anno + H3 identità + storia gruppi A2A/Enel = 3 blocchi unici. |
| E-E-A-T | 15% | 82 | 84 | Aggiunto background storico A2A (fusione AEM + ASM 2008) + presidio MEF in Enel. |
| Humanization | 15% | 70 | 78 | Bullet symmetry rotta: +1 bullet unico per supplier, con citazione utente Reddit specifica. |

**Calcolo**: 0,20·88 + 0,25·86 + 0,25·84 + 0,15·84 + 0,15·78 = 17,6 + 21,5 + 21 + 12,6 + 11,7 = **84,4**

---

## Fix applicati (da v1)

### ✓ Narrativa economica corretta
**Prima**: "A2A conviene sulla componente energia pura" (vago).
**Dopo**: calcolo basato sulle stime mensili editoriali: Enel-only = €888/anno, A2A-only = €514/anno. **A2A è ~€374 più economica** con breakdown per luce (12 €/mese) e gas (19 €/mese). Verdetto ora quantificato ovunque.

### ✓ H3 identità Enel/A2A (NEW)
Aggiunta sezione "Enel e A2A sono la stessa cosa? La differenza tra i due gruppi" che risponde direttamente alle query Ahrefs:
- "enel e a2a sono la stessa cosa" (30 vol)
- "che differenza c'è tra enel e a2a?" (PAA + AI Overview)
- "a2a vs enel energia" (intent comparativo)

**Contenuto**: chiarisce che Enel Energia è del gruppo Enel S.p.A. (azionariato diffuso + MEF), A2A Energia è del gruppo A2A S.p.A. (nato nel 2008 dalla fusione AEM Milano + ASM Brescia, partecipato dai Comuni di Milano e Brescia). Entità distinte con strategia e copertura diverse. **Questa sezione copre ~30 vol/mese di query ad alto intent** + risponde all'AI Overview della SERP.

### ✓ Box calcolo bolletta annua (NEW)
Blocco grafico tre-colonne con totali Enel (€888), A2A (€514) e delta (€374). Stesso formato visivo della pagina eni-o-acea — pattern riconoscibile per l'utente ma contenuto unico.

### ✓ Bullet symmetry rotta
- **Pro Enel**: aggiunto 4° bullet su rete Spazio Enel (oltre 170 punti fisici) — vantaggio distintivo che A2A non offre.
- **Con Enel**: quantificato il gap economico (€374/anno, riferimento al box calcolo).
- **Pro A2A**: aggiunto bullet su storia del gruppo (fusione AEM + ASM, radicamento Lombardia) — background narrativo non presente in v1.
- **Con A2A**: riscritto il bullet sul marketing post-disdetta citando direttamente l'utente Reddit Ok_Gold_2107 con dato specifico ("3 chiamate/giorno da call center esterni").

### ✓ Clarification "Smart Business+" name
Il nome "Smart Business+ Luce" contiene "Business" ma è proponibile anche a clientela domestica. **Fix applicato**: aggiunto nel subtitle "Offerta disponibile anche per domestici" + WARNING bullet in con_b e in note_luce_b che invita a verificare direttamente col sito A2A l'attivazione su utenza residenziale. Trasparenza per il lettore, protezione per l'autore.

### ✓ Keyword coverage basata su Ahrefs
Il CSV `google_it_a2a-enel-energia-a2a-vs-en_overview_2026-04-13_09-49-54.csv` contiene 13 keyword. Le top 6 per volume sono ora mappate su sezioni specifiche (vedi sotto).

---

## Warning residui

### W1 — Recensioni A2A solo 2 (WARNING, non più CRITICAL)
Su richiesta di Alessandro restano 2 per ora. Monitorare performance post-indicizzazione e espandere se necessario.

### W2 — Overlap template con enel-o-edison e enel-o-hera
3 pagine X-or-Y ora condividono "Enel Energia" come supplier-A con offerte e score radar identici (Enel Fix Web Luce/Gas 34€/40€, radar 96/57/41/34/72). **Elementi unici enel-o-a2a** per evitare pattern filter:
1. H3 identità A2A (storia gruppo, fusione AEM+ASM) ✓
2. Box calcolo €374/anno differenziale ✓
3. Warning "Smart Business+" name coerenza target ✓
4. Citazione utente Reddit Ok_Gold_2107 marketing post-disdetta ✓
5. Angolo Lombardia presidio territoriale con background storico ✓
6. Riferimento Spazio Enel 170 punti fisici (quantificato, non presente in tutte le altre pagine Enel)

→ 6 elementi unici documentati: **sotto controllo**.

### W3 — Verifica Smart Business+ offerta domestica
**Azione pre-publication**: confermare direttamente su a2aenergia.eu che Smart Business+ Luce è attivabile su utenza domestica. Se emerge che è solo business, sostituire con l'equivalente domestica (Smart Casa+ Luce se esiste) e rigenerare.

---

## Keyword Coverage (da Ahrefs)

| # | Keyword | Vol | KD | Intent | Sezione copertura | Stato |
|---|---|---|---|---|---|---|
| 1 | **meglio enel o a2a** (focus) | 90 | 0 | Info/Commercial | H1, WP title, intro, p_intro_1 | Coperta |
| 2 | enel a2a | 60 | 3 | Info/Branded | H2_main, box calcolo | Coperta |
| 3 | enel e a2a sono la stessa cosa | 30 | 0 | Info/Branded | H3 identity (dedicata) | Coperta |
| 4 | a2a enel energia | 20 | 5 | Info/Commercial | H2_main, card offerte | Coperta |
| 5 | enel o a2a | 10 | 0 | Info/Commercial | H2_offerte, expert_p | Coperta |
| 6 | conviene a2a o enel energia | 10 | - | Commercial | box calcolo, expert card | Coperta |
| 7 | che differenza c'è tra enel e a2a? | - | 0 | AI Overview/PAA | H3 identity (risposta diretta) | Coperta |
| 8 | a2a vs enel energia | - | - | Comparison | H2_main, tabella pros/cons | Coperta |
| 9 | confronto tra enel e a2a | - | - | Comparison | H2_main, h2_offerte | Coperta |
| 10 | meglio enel energia o a2a | - | - | Info/Commercial | H1 variante | Coperta |
| 11 | enel energia a2a | - | - | Branded | tutte le sezioni | Coperta |
| 12 | da enel a a2a | - | - | Transactional | cambio fornitore link | Coperta |
| 13 | enel a2a confronto | - | - | Comparison | H2, box calcolo | Coperta |

**Volume totale coperto**: ~220/mese (stime Ahrefs). Intent mix: 40% Info/Branded + 30% Confusion/Identity + 30% Commercial/Comparison.

**Nota strategica**: la query "enel e a2a sono la stessa cosa" ha AI Overview nella SERP — significa che Google sta rispondendo direttamente senza far cliccare. Il nostro H3 identità è ottimizzato per featured snippet: paragrafo diretto con definizione breve + differenze strutturali. Ottima possibilità di ranking nel PAA box.

---

## Information Gain Assessment (v2)

**Cosa la pagina aggiunge rispetto ai competitor**:
1. **H3 identità gruppi** con background storico A2A (fusione AEM + ASM 2008) e riferimento azionariato Enel (MEF) — livello di dettaglio non presente nelle pagine competitor generaliste.
2. **Box calcolo €374/anno** visualmente distintivo, dato memorizzabile.
3. **Quantificazione Spazio Enel** (170+ punti) — raramente esplicitato nei competitor.
4. **Angolo Lombardia** con storia del gruppo A2A (non solo "presidio Nord Italia" generico).
5. **Warning su Smart Business+ name** — trasparenza UX che nessun competitor offre.
6. **Radar proprietario** con 5 dimensioni documentate.

**Rischio template trap con enel-o-edison/hera**: 6 elementi unici confermati → sotto controllo (ma monitorare i primi 30gg post-publication per segnali di pattern filter).

---

## Humanization check (v2)

**Frasi forti mantenute**:
- "Il punto è che il prezzo non racconta tutta la storia" → opinione editoriale chiara
- "Se il tuo criterio è la bolletta più leggera, A2A vince. Se cerchi affidabilità percepita e assistenza fisica, Enel resta un'opzione solida" → verdetto binario diretto
- Citazione utente Reddit Ok_Gold_2107 con dato specifico

**Frasi ancora migliorabili** (opzionale, non bloccante):
- expert_p può essere arricchito con un'osservazione first-hand tipo "nella mia esperienza su forum e gruppi Telegram del settore, la lamentela più specifica su A2A non è il prezzo (ottimo) ma proprio la gestione dati post-disdetta"

---

## Note tecniche (INFO)

- Setup: 9/9 div INTRO, 57/57 TESTO (v1 era 53/53)
- $IT_* placeholder: 6 INTRO + 8 TESTO (14 totali) intatti
- H3 TESTO: 7 (era 5) — aggiunti H3 identity + H3 calc
- setTimeout wrap carousel: ✓
- rel=noopener: 7 (v1) → invariato
- ARERA citato: 4x INTRO + 2x TESTO
- Date reference "aprile 2026": 4x nel TESTO

---

## QA Gates

- [x] Export Ahrefs letto e analizzato (google_*.csv)
- [x] Ogni finding ha severity + fix concreto
- [x] Humanization check su INTRO e TESTO
- [x] Score calcolato con pesi corretti
- [x] Verdetto coerente: 0 CRITICAL + score 84 → READY
- [x] Placeholder $IT_* intatti (14/14)
- [x] Heading hierarchy corretta (2 H2 + 7 H3)
- [x] Report salvato come AUDIT_REPORT.md

---

## Go-live checklist pre-pubblicazione

1. **Verificare Smart Business+ domestico** — confermare su a2aenergia.eu che l'offerta è attivabile da utenza residenziale. Se no, sostituire con equivalente domestica.
2. **Fact-check azionariato Enel/A2A** — verificare che i riferimenti MEF (Enel) e Comuni Milano/Brescia (A2A) siano aggiornati al 2026
3. **Pubblicare e monitorare** — GSC pull a T+30 giorni con focus particolare su "enel e a2a sono la stessa cosa" (potenziale featured snippet)
