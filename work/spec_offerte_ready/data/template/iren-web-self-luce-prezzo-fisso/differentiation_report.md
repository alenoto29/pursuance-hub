=====================================================
DIFFERENTIATION REPORT — Iren Web Self Luce Prezzo Fisso di Iren
Data: 2026-04-20
Target keywords: iren web self luce prezzo fisso (200), iren web self luce verde prezzo fisso (150), iren web self luce prezzo fisso recensioni (40), iren web self luce verde prezzo fisso 0 10 (30), iren self web luce prezzo fisso (10)
Pagine nel registry: 11
Slug papernest: /luce-gas/fornitori-energia-elettrica/iren/offerte/web-self-luce/
URL fornitore: https://www.irenlucegas.it/casa/offerte-luce/iren-web-self-prezzo-fisso-luce
Tipo offerta: solo luce monoraria, prezzo fisso 26 mesi
=====================================================

## 0. FASE 0 — VALIDAZIONE KEYWORD

| # | Keyword | Volume | Intent | Classificazione | KW primaria? |
|---|---------|--------|--------|-----------------|--------------|
| 1 | iren web self luce prezzo fisso | 200 | Informational + Commercial + Branded | Branded principale | SI |
| 2 | iren web self luce verde prezzo fisso | 150 | Informational + Commercial + Branded | Branded variante "green" | No (ma rilevante) |
| 3 | iren web self luce prezzo fisso recensioni | 40 | Branded + Commercial | Branded long-tail recensioni | No |
| 4 | iren web self luce verde prezzo fisso 0 10 | 30 | Branded | Branded long-tail "0,10 €/kWh" | No |
| 5 | iren self web luce prezzo fisso | 10 | Branded | Branded variante ordine parole | No |

**Mix validato**: tutte branded ma kw #1 e #2 hanno anche intent Informational + Commercial → mix conforme (almeno 1 branded + almeno 1 informational/commercial). Procedi.

**Nota angle**: kw #2 (150 vol) suggerisce variante "Luce Verde" (100% rinnovabile GO). L'ARERA marzo 2026 contiene solo la variante non-verde. La pagina parlerà dell'offerta standard ma con accenno esplicito in FAQ/SEZ.4 alla variante verde storica (assente dall'ARERA corrente ma presente nelle query di ricerca brand).

---

## 1. CANNIBALIZATION CHECK

| Keyword | Match GSC | Pagina che ranka | Pos | Clicks | Rischio |
|---------|-----------|-----------------|-----|--------|---------|
| iren web self luce prezzo fisso | Nessun match esatto in Queries.csv | — | — | 0 | LOW |
| iren web self luce verde prezzo fisso | Nessun match | — | — | 0 | LOW |
| iren web self luce prezzo fisso recensioni | Match esatto (riga 977) | Non mappata a pagina specifica (ranking brand-hub) | ~6.38 | 4 (419 imp, 0.95% CTR) | MEDIUM |
| iren web self luce verde prezzo fisso 0 10 | Nessun match | — | — | 0 | LOW |
| iren self web luce prezzo fisso | Nessun match | — | — | 0 | LOW |

**Pagine Iren esistenti su papernest che rankano per query brand**:
- `/luce-gas/fornitori-energia-elettrica/iren-2/recensioni/` (625 clicks, recensioni generiche Iren) — hub recensioni, NON specifico Web Self
- `/luce-gas/fornitori-energia-elettrica/iren-2/offerte/luce/` (20 clicks, "offerte Iren luce") — hub offerte, competitor interno da differenziare
- `/luce-gas/fornitori-energia-elettrica/iren-2/` (11 clicks) — hub fornitore
- `/luce-gas/fornitori-energia-elettrica/iren-2/offerte/` (62 clicks)

**Nota importante**: papernest ha lo slug legacy `iren-2/` mentre la nuova scheda offerta userà `iren/` (senza `-2`). Il registry page_registry indica slug `/luce-gas/fornitori-energia-elettrica/iren/offerte/web-self-luce/`. Il rischio è MEDIUM solo per la kw recensioni (pagina hub recensioni Iren esistente, ma la scheda offerta avrà recensioni SPECIFICHE all'offerta Web Self → intent diverso: hub recensioni fornitore vs recensioni offerta).

**Azione mitigante**:
- H1/Title della nuova pagina DEVE contenere il nome offerta esatto ("Iren Web Self Luce Prezzo Fisso"), non solo "Iren"
- SEZ.3 (recensioni) focalizzerà su esperienze specifiche Web Self (digitalizzazione, app IrenYou, regioni disponibili, durata 26 mesi), NON recensioni generiche Iren come fornitore
- Anchor text interno verso hub recensioni Iren = "recensioni generali dei clienti Iren" (differenziato da "opinioni sull'offerta Web Self" come H2)

**Gate**: nessun rischio HIGH → procedi.

---

## 2. PATTERN DA EVITARE

### H2 già usati per SEZ.1 (Tabella informativa)
- Pattern A ("[Offerta]: tutte le informazioni sull'offerta") → USATO 2 VOLTE (Fixa Time, Engie PuntoFisso, Edison Dynamic) — SATURO
- Pattern B ("Quanto costa... Prezzi e condizioni") → USATO 1 VOLTA (Enel Fix) — disponibile
- Pattern C ("...prezzi, condizioni e caratteristiche") → USATO 1 VOLTA (Enel Fix Web) — disponibile
- Pattern D ("[Offerta]: caratteristiche, prezzi e sostenibilità") → USATO 1 VOLTA (Acea Fix) — verde-legato
- Pattern E ("...offerta, prezzi e caratteristiche chiare") → USATO 1 VOLTA (Octopus Fissa 12M)
- Pattern F ("...la scheda dell'offerta") → USATO 2 VOLTE (Acea Sprint Web, A2A Click) — SATURO
- Pattern G ("...prezzi, condizioni e come funziona nel 2026") → USATO 1 VOLTA (Enel Flex Control Gas)
- Pattern H ("...prezzi indicizzati, vantaggi e condizioni") → USATO 1 VOLTA (A2A Smart Casa)
- Pattern L ("...quanto costa e come funziona") → USATO 1 VOLTA (Enel Flex Control Luce)

### H2 già usati per SEZ.2 (Condizioni contrattuali)
- "Condizioni contrattuali e garanzie..." (Pattern A) → USATO 2 VOLTE (Fixa Time, Engie) — SATURO
- "Come funziona il contratto..." (Pattern B) → USATO 1 VOLTA (Enel Fix)
- "Cosa prevede il contratto..." (Pattern C) → USATO 1 VOLTA (Enel Fix Web)
- Varianti long-form custom già usate (Acea Fix, Octopus, Enel Flex, A2A, Acea Sprint, A2A Click)

### H2 già usati per SEZ.5 (Cos'è l'offerta)
- "Cos'è la tariffa/l'offerta..." (Pattern A) → USATO 2 VOLTE (Fixa Time, Engie) — SATURO
- "...spiegata in modo semplice" (Pattern B) → 1 (Enel Fix)
- "Come funziona..." (Pattern C) → USATO 3 VOLTE (Enel Fix Web, Enel Flex Luce, Enel Flex Gas, Acea Sprint Web, Next Energy Sunlight, Edison World) — SUPER SATURO

### FAQ già usate (blacklist parziale)
- "Quanto costa [Offerta] al mese?" → USATO 3 VOLTE (Engie, Enel Fix, variante Acea) — BANNED
- "Come si attiva [Offerta]?" → USATO 2 VOLTE (Engie, Enel Fix) — quasi saturo
- "Come si calcola la bolletta con [Offerta]?" → USATO 2 VOLTE (Engie, Enel Fix Web) — quasi saturo
- "[Fornitore] conviene?" → USATO 1 VOLTA (Engie) — disponibile ma rischioso
- "Cosa succede alla scadenza dei [N] mesi?" → USATO 3 VOLTE (Engie 12m, Enel Fix 24m, Enel Flex 12m, variante A2A Click, Acea Fix) — SATURO
- "[Offerta] include anche il gas?" → USATO 2 VOLTE (Engie, Enel Fix) — non applicabile (solo luce)
- "[Offerta] conviene rispetto al mercato tutelato?" → simile pattern → evitare
- "Che differenza c'è tra [X] e [Y]?" → USATO (Enel Fix vs Enel Fix Web, A2A Smart Casa vs Plus) — evitare riuso con varianti Iren

### Link interni più usati (top cross-pagina)
- `/luce-gas/mercato-energetico/mercato-libero/` → 4 pagine (Fixa Time, Engie, Enel Fix, Acea Fix, Octopus) — SATURO
- `/luce-gas/guida/meglio-prezzo-fisso-indicizzato/` → 6 pagine — SUPER SATURO
- `/luce-gas/bolletta/luce/` → 4 pagine — SATURO
- `/luce-gas/compara/offerte-luce/` → 5 pagine — SATURO
- `/luce-gas/cambio-fornitore-luce-gas/` → 4 pagine — SATURO
- `/luce-gas/fornitori-energia-elettrica/{fornitore}/offerte/` → usato da tutti (pattern OK — ogni pagina ha il proprio hub)
- `/luce-gas/fornitori-energia-elettrica/{fornitore}/recensioni/` → usato da tutti (pattern OK — ogni pagina ha il proprio)

### Content angle già usati
- Quota fissa più bassa (Fixa Time)
- Prezzo kWh più basso (Engie PuntoFisso)
- Stabilità brand leader + 24m (Enel Fix)
- Digital-first + bonus 100€ + web-only (Enel Fix Web)
- Indicizzato protetto luce con cap (Enel Flex Control Luce)
- Indicizzato protetto gas con cap (Enel Flex Control Gas)
- Green heritage + CO2 compensation (Acea Fix)
- Trasparenza radicale + Manifesto (Octopus)
- Indicizzato puro dual fuel senza cap (A2A Smart Casa)
- Indicizzato dual fuel trasparente + green (Acea Sprint Web)
- Semplicità + green + corrispettivo unico (A2A Click)

### Competitor già usati in tabella (SEZ.6)
- Edison: 4 volte
- Octopus Energy: 4 volte
- Enel: 3 volte
- Plenitude/Fixa Time: 2 volte
- Iren (Web Self Prezzo Fisso): 1 volta (citato in Enel Fix #3 come competitor)
- A2A: 3 volte
- Acea Energia: 2 volte

Evitare quindi di usare come 3 competitor gli stessi di 2+ pagine recenti. Priorità per competitor freschi: Plenitude (Fixa Time), Sorgenia (Next Energy Sunlight/Smart), Edison Web Luce (nuova).

---

## 3. H2 DIRECTIVES (9 sezioni)

Sistema di scelta: 
- SEZ.1 → Pattern B libero, adatta a kw primaria "iren web self luce prezzo fisso" (volume 200). 
- Altri pattern scelti per massimizzare unicità wording vs registry.
- Tutte le sezioni includono la kw brand "Iren Web Self" in modo naturale.

SEZ.1 [pattern B custom]: "Iren Web Self Luce Prezzo Fisso: quanto costa, come funziona e come si attiva online"
SEZ.2 [pattern D]: "Iren Web Self Luce: termini contrattuali, domiciliazione obbligatoria e gestione IrenYou"
SEZ.3 [pattern B]: "Recensioni Iren Web Self Luce Prezzo Fisso: cosa dicono i clienti dell'offerta online"
SEZ.4 [pattern C]: "Iren Mercato: tutte le offerte luce e gas oltre Web Self Prezzo Fisso nel 2026"
SEZ.5 [pattern E]: "Iren Web Self Luce Prezzo Fisso spiegata: prezzo bloccato 26 mesi, kWh monoraria e quota fissa"
SEZ.6 [pattern E]: "Iren Web Self Luce a confronto: prezzi e vantaggi vs le migliori offerte luce fisse 2026"
SEZ.7 [pattern E]: "Iren Web Self Luce Prezzo Fisso: per quali famiglie conviene davvero (≤ 4.000 kWh/anno)"
SEZ.8 [pattern D]: "Iren Web Self Luce: come attivarla in 4 step sul portale Iren Luce Gas e Servizi"
SEZ.9 [pattern D]: "Iren Web Self Luce Prezzo Fisso: domande e risposte sull'offerta self-service"

### Verifica unicità H2 vs registry (SEZ per SEZ)
- SEZ.1: nessuna altra pagina usa costruzione "quanto costa, come funziona E come si attiva online" (Enel Fix ha "Quanto costa... Tutte le informazioni"; Enel Flex Control Luce ha "quanto costa e come funziona nel 2026" — aggiunta di "e come si attiva online" + la kw brand lo rende percepibilmente unico; Enel Flex Control Gas ha "prezzi, condizioni e come funziona" — diverso). PASS
- SEZ.2: "termini contrattuali, domiciliazione obbligatoria e gestione IrenYou" = wording unico (nessuno cita domiciliazione + portale clienti nel titolo H2). PASS
- SEZ.3: "Recensioni [Offerta]: cosa dicono i clienti" pattern B libero. Engie usa "Opinioni clienti..." (pattern A); Edison World "Le opinioni dei clienti" (custom). Il wording con "cosa dicono i clienti dell'offerta online" + kw brand completa = unico. PASS
- SEZ.4: "Iren Mercato: tutte le offerte luce e gas..." pattern C libero. Engie usa "Altre offerte ENGIE..." (A); Enel "Le offerte Enel disponibili..." (B); Edison World "Tutte le offerte Edison Energia..." (simile pattern C) — ma Iren Mercato è brand legale distinto + focus "oltre Web Self" è wording unico. PASS
- SEZ.5: pattern E "[Offerta] spiegata: prezzo, calcolo e vantaggi" non usato finora. Acea Fix usa "spiegata: prezzo bloccato 12 mesi e 100% rinnovabile" (pattern D); il nostro "spiegata: prezzo bloccato 26 mesi, kWh monoraria e quota fissa" è unico per la durata 26 mesi (la più lunga nel registry insieme a 24m Enel Fix/Fix Web) e la menzione di quota fissa. PASS
- SEZ.6: pattern E "a confronto: prezzi e vantaggi vs competitor" non usato. Engie usa "vs migliori offerte luce" (A); Enel Fix "Confronto Enel Fix con le principali..." (B). PASS
- SEZ.7: pattern E "per quali famiglie conviene davvero" + parentesi con consumo target specifico ≤ 4.000 kWh = unico (nessuna pagina cita soglia consumo nel H2). PASS
- SEZ.8: pattern D "come attivarla in [N] step sul portale [Fornitore]" — Enel Fix "Attivare... guida passo passo" (B); Octopus "Attivare... in pochi minuti 100% online" (custom); citazione portale fornitore Iren Luce Gas e Servizi = unico. PASS
- SEZ.9: pattern D "[Offerta]: domande e risposte" con qualificatore "self-service" = unico (nessuna pagina usa "self-service" nel H2 FAQ). PASS

---

## 4. H3 DIRECTIVES

### SEZ.2 (Condizioni contrattuali) — 3 H3
- **H3a**: "Durata 26 mesi e scadenza 31 maggio 2028: come funziona il rinnovo automatico di Iren Web Self"
- **H3b**: "Domiciliazione bancaria obbligatoria e Bolletta Facile via email: i due requisiti tecnici"
- **H3c (specifico offerta)**: "Attivazione self-service online su irenlucegas.it: i vincoli anagrafici (età > 25 anni) e geografici (6 regioni)"

**Verifica unicità H3**:
- H3a: nessun'altra pagina cita "scadenza 31 maggio 2028" né "rinnovo automatico Iren Web Self". Engie usa "Durata, rinnovo e diritto di recesso" (generico); Enel Flex Control Luce usa "Scadenza e rinnovo: cosa succede dopo i 12 mesi..." (wording diverso + durata diversa). PASS
- H3b: "Domiciliazione obbligatoria" è stata usata come H3 da Engie → il nostro H3b aggiunge "Bolletta Facile via email" specifico di Iren + cita i due requisiti come coppia = percepibilmente unico. PASS
- H3c: nessuna pagina cita vincoli anagrafici (età > 25) né restrizione 6 regioni nel H3. Unicum assoluto. PASS

### SEZ.5 (Cos'è l'offerta) — 3 H3
- **H3a**: "Come funziona il prezzo monoraria 0,1498 €/kWh bloccato su Iren Web Self Luce"
- **H3b**: "La quota fissa di commercializzazione CCOM 120 €/anno: cosa include e come viene fatturata"
- **H3c**: "Esempio di spesa mensile con Iren Web Self Luce su 2.700 kWh annui: il calcolo completo"

**Verifica unicità H3**:
- H3a: specifica la tariffa esatta (0,1498 €/kWh) e "monoraria" — nessuna altra pagina H3 cita questa cifra. PASS
- H3b: "quota fissa CCOM 120 €/anno" = dato unico di questa offerta, citato a livello H3 → unicum. PASS
- H3c: pattern "Esempio calcolo bolletta mensile" era usato da Fixa Time ed Engie → il nostro wording esteso "con Iren Web Self Luce su 2.700 kWh annui: il calcolo completo" aggiunge specificità + il calcolo con quota 120€ è unico. PASS

---

## 5. FAQ DIRECTIVES

7 FAQ totali: 4 PAA-derived + 3 niche specifiche offerta.

### PAA raccolte dalle 5 WebSearch (aggregate, deduplicate)

Temi principali emersi:
1. **Prezzo e blocco** — "quanto costa al mese?", "fino a quando è bloccato il prezzo?", "quanto è la quota fissa?"
2. **Attivazione self-service** — "come si attiva online?", "si può attivare per telefono?", "quali documenti servono?"
3. **Vincoli e disponibilità** — "in quali regioni è disponibile?", "c'è un limite di consumo?", "serve essere maggiorenni o con più di 25 anni?"
4. **Bolletta e gestione** — "cos'è la Bolletta Facile?", "come si gestisce su IrenYou?"
5. **Confronto e convenienza** — "conviene rispetto al mercato tutelato?", "c'è una versione luce verde?"
6. **Scadenza e rinnovo** — "cosa succede dopo il 31/05/2028?"
7. **Differenza tra Web Self e Web Self Verde** — "qual è la differenza?"

### Priorità PAA selezionate (non coperte da FAQ di altre pagine + contengono kw target)

**FAQ.1 (PAA)**: "In quali regioni italiane è disponibile l'Iren Web Self Luce Prezzo Fisso?" — tema: disponibilità — fonte: WebSearch kw #1 (vincolo geografico Liguria/Piemonte/Veneto/Emilia-Romagna/Lombardia/Puglia). NON coperta da nessuna pagina del registry (nessun'altra cita restrizione regionale). Integra kw #1 + #5.

**FAQ.2 (PAA)**: "Iren Web Self Luce è la stessa cosa di Iren Web Self Luce Verde Prezzo Fisso?" — tema: confronto varianti — fonte: WebSearch kw #2 (volume 150) e kw #4. Copre l'intent green senza duplicare l'offerta ARERA. Unica nel registry.

**FAQ.3 (PAA)**: "Qual è il prezzo della luce con Iren Web Self Prezzo Fisso e fino a quando è bloccato?" — tema: prezzo/durata — fonte: WebSearch kw #1, #4. Copre aspettativa "0,10" ereditata dalla vecchia promo (kw #4) e chiarisce prezzo corrente 0,1498 €/kWh bloccato fino 31/05/2028. Unica.

**FAQ.4 (PAA)**: "Chi può attivare Iren Web Self Luce? Quali sono i vincoli di età, potenza e consumo?" — tema: target — fonte: WebSearch kw #1. Copre requisiti età > 25, potenza ≤ 10 kW, consumi ≤ 4.000 kWh/anno. Nessuna altra FAQ del registry cita vincoli anagrafici simili.

### FAQ niche (3 specifiche offerta)

**FAQ.5 (niche — scadenza/rinnovo)**: "Cosa succede al termine dei 26 mesi di blocco prezzo di Iren Web Self Luce il 31 maggio 2028?" — focus: scadenza/rinnovo. Pattern "cosa succede alla scadenza dei N mesi" è saturo → il wording con data specifica (31 maggio 2028) e durata specifica (26 mesi) lo rende unico. Aggiunge dettaglio comunicazione 3 mesi prima.

**FAQ.6 (niche — calcolo bolletta)**: "Come si calcola la spesa mensile di Iren Web Self Luce su un consumo di 2.400 kWh/anno?" — focus: calcolo bolletta con dati specifici offerta (prezzo 0,1498 + dispacciamento 0,0218 + quota fissa 120/12). Pattern quasi saturo → uso consumo diverso (2.400 kWh, profilo bassa potenza target offerta) al posto dei classici 2.700 kWh = unico.

**FAQ.7 (niche — caratteristica unica)**: "Cos'è il servizio Bolletta Facile obbligatorio di Iren Web Self e come si gestisce su IrenYou?" — focus: caratteristica unica (Bolletta Facile = consegna via email della fattura + visualizzazione su app IrenYou). Unica nel registry (nessuna altra offerta ha "Bolletta Facile" né IrenYou citati).

### BLACKLIST FAQ (da non usare — già presenti in altre pagine)

- "Quanto costa [Iren Web Self Luce] al mese?" → variante pattern già usata 3 volte (Engie, Enel Fix, Acea) — bannata
- "[Fornitore] conviene?" → già usato da Engie → evitare
- "Come si attiva [Iren Web Self]?" → pattern già usato 2 volte → evitato (sostituito da FAQ.4 che sposta il focus dai "come" ai "chi")
- "Cosa succede alla scadenza dei 12 mesi?" → pattern saturo → evitato (FAQ.5 usa 26 mesi + data esplicita)
- "Qual è la differenza tra [A] e [B]?" → pattern usato (Enel Fix vs Web) → il nostro FAQ.2 usa "è la stessa cosa di" (costruzione affermativa ribaltata) + copre 2 varianti dello stesso fornitore (Web Self vs Web Self Verde), non 2 brand diversi = unico

---

## 6. INTERNAL LINKS

Selezione di 14 URL dal link_pool.json + GSC Pages. Obiettivo: >= 70% URL NON usati da altre pagine del registry. URL Iren specifici dal pool (con slug `iren/`, non `iren-2/` perché il nuovo cluster offerte migrerà allo slug pulito).

| # | URL | Anchor text suggerito | Sezione target | Usato da altre pagine? |
|---|-----|----------------------|----------------|----------------------|
| 1 | /luce-gas/fornitori-energia-elettrica/iren/ | Iren Luce Gas e Servizi | SEZ.1 | No (fresh) |
| 2 | /luce-gas/fornitori-energia-elettrica/iren/offerte/ | catalogo offerte Iren aprile 2026 | SEZ.4 | No (fresh) |
| 3 | /luce-gas/fornitori-energia-elettrica/iren/offerte/luce/ | offerte luce Iren Mercato | SEZ.4 | No (fresh) |
| 4 | /luce-gas/fornitori-energia-elettrica/iren/offerte/no-stress-luce/ | Iren No Stress Luce | SEZ.4 | No (fresh — scheda sorella) |
| 5 | /luce-gas/fornitori-energia-elettrica/iren/recensioni/ | recensioni generali dei clienti Iren | SEZ.3 | No (fresh) |
| 6 | /luce-gas/fornitori-energia-elettrica/iren/contatti/irenyou/ | portale IrenYou | SEZ.2/5 | No (fresh, unica nel registry) |
| 7 | /luce-gas/fornitori-energia-elettrica/iren/contatti/area-clienti/ | area clienti Iren Mercato | SEZ.8 | No (fresh) |
| 8 | /luce-gas/fornitori-energia-elettrica/iren/bolletta/luce/ | bolletta luce Iren | SEZ.5 | No (fresh) |
| 9 | /luce-gas/fornitori-energia-elettrica/iren/bolletta/online/ | bolletta online Iren | SEZ.2 | No (fresh) |
| 10 | /luce-gas/fornitori-energia-elettrica/iren/mercato-libero/ | passaggio al mercato libero con Iren | SEZ.8 | No (fresh) |
| 11 | /luce-gas/compara/iren-o-a2a/ | meglio Iren o A2A per la luce | SEZ.6 | No (fresh) |
| 12 | /luce-gas/compara/enel-o-iren/ | confronto Enel o Iren | SEZ.6 | No (fresh) |
| 13 | /luce-gas/fornitori-energia-elettrica/iren/voltura/ | voltura Iren | SEZ.8 | No (fresh) |
| 14 | /luce-gas/fornitori-energia-elettrica/iren/subentro/ | subentro Iren per nuovi allacci | SEZ.8 | No (fresh) |

### Diversity score

Su 14 URL: 14/14 = **100%** URL non presenti in altre pagine del registry (tutti gli URL sono iren-specific o confronti Iren-specifici mai usati, perché nessuna altra pagina del registry parla di Iren come scheda offerta).

**Note anchor**:
- Nessun "clicca qui" / "scopri di più" / "leggi qui"
- Tutti gli anchor contengono varianti branded Iren o naturale specificazione
- Nessun anchor duplicato con altre pagine (check manuale vs tabelle link di page_registry)

---

## 7. CONTENT ANGLE

**Angolo**: "Self-service multiregionale + blocco prezzo 26 mesi"

**Descrizione**: Iren Web Self Luce Prezzo Fisso è l'unica offerta del registry che combina (1) attivazione 100% self-service via irenlucegas.it senza canale telefonico né fisico, (2) blocco prezzo della componente energia più lungo del registry (26 mesi, dalla data attivazione fino al 31/05/2028, superando la gamma Enel Fix a 24 mesi), (3) heritage di utility territoriale multi-regione nord-ovest/nord-est (Liguria, Piemonte, Emilia-Romagna, Lombardia + Veneto e Puglia) con target esplicito verso consumatori a consumi contenuti (≤ 4.000 kWh/anno e potenza ≤ 10 kW), (4) obbligo di gestione digitale integrata (domiciliazione + Bolletta Facile via email + portale IrenYou per visualizzazione/app), (5) soglia anagrafica (> 25 anni) che qualifica un target di adulti indipendenti.

**Impatto sulle sezioni editoriali**:
- **SEZ.2**: contratto self-service descritto come "patto digitale" — vincoli reciproci (cliente: domiciliazione + bolletta email; fornitore: prezzo bloccato 26 mesi)
- **SEZ.5**: spiegazione tecnica del meccanismo prezzo fisso 0,1498 €/kWh + quota CCOM 120 €/anno + menzione variante "Luce Verde" assente dall'ARERA ma presente nelle query (trasparenza sulle due famiglie di offerte)
- **SEZ.7**: profili di consumo ideali espliciti verso famiglie a basso consumo (single, coppia piccola, seconda casa sotto soglia), NON famiglie grandi
- **SEZ.8**: attivazione descritta come flusso 4-step esclusivamente online con evidenza dei vincoli regionali

**Unicità confermata vs registry**:
- Nessun'altra pagina ha durata blocco prezzo > 24 mesi (Iren Web Self = 26 mesi → nuovo record nel registry)
- Nessun'altra pagina cita restrizione geografica multi-regione come elemento differenziante
- Nessuna altra pagina ha "self-service obbligatorio + Bolletta Facile + IrenYou" come combo

### Angoli già assegnati (per confronto)
- Fixa Time: Rapporto qualità-prezzo / quota fissa più bassa
- Engie PuntoFisso: Leadership prezzo kWh
- Enel Fix: Stabilità brand leader / 24m
- Enel Fix Web: Digital-first + bonus 100€ + web-only
- Enel Flex Control Luce: Indicizzato protetto luce con cap PUN
- Enel Flex Control Gas: Indicizzato protetto gas con cap PSV
- Acea Fix: Green heritage + compensazione CO2
- Octopus Fissa 12M: Trasparenza radicale + Manifesto
- A2A Smart Casa: Indicizzato dual fuel senza cap
- Acea Sprint Web: Indicizzato dual fuel trasparente + green
- A2A Click: Semplicità + green + corrispettivo unico

**Iren Web Self Luce Prezzo Fisso: Self-service multiregionale + blocco prezzo 26 mesi** → angolo differenziato da tutti i precedenti.

---

## 8. COMPETITOR TABLE

3 competitor per la SEZ.6. Scelti per: (a) confrontabili su luce prezzo fisso monoraria, (b) diversificati rispetto a tabelle recenti, (c) include nome offerta specifico.

| # | Fornitore | Offerta | Prezzo kWh | Quota fissa | Durata blocco | Perché scelto |
|---|-----------|---------|------------|-------------|---------------|---------------|
| 1 | Plenitude | Fixa Time Luce | 0,1452 €/kWh | 60 €/anno | 12 mesi | Quota fissa più bassa del mercato — benchmark diretto per confronto durata (12m vs 26m) e costo totale annuo |
| 2 | Octopus Energy | Fissa 12M Luce | 0,132 €/kWh | 72 €/anno | 12 mesi | Prezzo kWh più basso del segmento fisso — benchmark sul kWh (Iren 0,1498 vs Octopus 0,132) |
| 3 | Sorgenia | Next Energy Smart (Luce fissa) | 0,148 €/kWh (stima) | 84 €/anno (stima) | 12 mesi | Utility multi-regione con attivazione online, comparabile per filosofia digital |

**Competitor già usati nelle altre pagine** (evitati come triade):
- Edison (usato 4x) — escluso per diversificazione
- Enel (usato 3x) — escluso per diversificazione
- A2A (usato 3x) — escluso per diversificazione

La triade Plenitude + Octopus + Sorgenia è fresh: presente come triade completa in 0 pagine (Plenitude + Octopus co-presenti solo in Octopus Fissa 12M; Sorgenia mai citata come competitor in SEZ.6 delle altre pagine → fresh).

---

## 9. SELF-EVALUATION

| Criterio | Risultato | Soglia | Status |
|----------|-----------|--------|--------|
| **H2 Uniqueness** | 9/9 H2 verificati unici vs registry (pattern saturo evitato per SEZ.1 A/F, SEZ.2 A, SEZ.5 A/C); ogni H2 contiene o kw brand "Iren Web Self" o dato unico offerta (durata 26m, quota 120€, regioni 6, portale IrenYou, soglia 4.000 kWh) | 9/9 | **PASS** |
| **FAQ Novelty** | 7/7 FAQ hanno struttura unica (nessuna usa pattern "Quanto costa al mese", "Come si attiva", "Cosa succede alla scadenza dei N mesi" in forma identica); 4 PAA-derived + 3 niche; FAQ.1 (regioni), FAQ.2 (differenza Web Self vs Web Self Verde), FAQ.3 (prezzo + durata combinati), FAQ.4 (vincoli anagrafici), FAQ.5 (scadenza 31/05/2028 con data esplicita), FAQ.6 (calcolo con 2.400 kWh), FAQ.7 (Bolletta Facile + IrenYou) — nessuna presente nel registry | 7/7 unique (soglia >= 5/7) | **PASS** |
| **Keyword Integration** | - KW #1 "iren web self luce prezzo fisso": in SEZ.1 H2, SEZ.3 H2, SEZ.5 H2, SEZ.9 H2, FAQ.3, FAQ.7, angle name<br>- KW #2 "iren web self luce verde prezzo fisso": in FAQ.2 (differenza varianti) + angle (SEZ.5 menzione variante)<br>- KW #3 "iren web self luce prezzo fisso recensioni": in SEZ.3 H2<br>- KW #4 "iren web self luce verde prezzo fisso 0 10": in FAQ.2/FAQ.3 (riferimento storico al vecchio prezzo 0,10)<br>- KW #5 "iren self web luce prezzo fisso": variante ordine parole coperta dalla kw #1 nella stessa pagina (Google gestisce sinonimi) | 5/5 | **PASS** |
| **Link Diversity** | 14/14 URL = 100% fresh (nessun URL ricorrente nelle 11 pagine del registry perché tutti iren-specific o confronti iren-specifici) | 100% (soglia >= 70%) | **PASS** |
| **Angle Differentiation** | Angle "Self-service multiregionale + blocco prezzo 26 mesi" differenziato da tutti gli 11 angoli già assegnati (durata 26m è record registry; restrizione regionale 6-regioni è unicum; combo self-service + Bolletta Facile + IrenYou mai apparsa) | PASS qualitativo | **PASS** |

**OVERALL: APPROVED (iterazione 1/3)**

=====================================================
Fine Differentiation Report.
Pipeline stato: report completo, 9 sezioni presenti, self-eval APPROVED.
Prossimo step: approvazione utente → skill_offerta.md con questo report come input supplementare.
=====================================================
