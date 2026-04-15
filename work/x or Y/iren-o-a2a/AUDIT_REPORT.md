# Pre-Publication Audit: Iren o A2A Energia

Data: 2026-04-15
URL target: papernest.it/luce-gas/compara/iren-o-a2a/
Focus keyword: "iren o a2a"

## Verdetto: READY
Score: 86/100

- Keyword: 17/20
- Content Quality: 22/25
- Information Gain: 22/25
- E-E-A-T: 12/15
- Humanization: 13/15

Nessun finding CRITICAL. La pagina e' pubblicabile. 3 WARNING e 3 INFO elencati sotto sono miglioramenti non bloccanti.

---

## Fix bloccanti (CRITICAL)

Nessuno.

---

## Miglioramenti consigliati (WARNING)

### W1 — Diversita' fonti recensioni Iren troppo bassa
**Dove**: carousel recensioni Iren (3 slide, tutte da `youtube.com/watch?v=wLlsRizd03M`).
**Problema**: tutte e 3 le recensioni Iren provengono dallo stesso video YouTube. Questo riduce il segnale di freshness e la percezione di diversita' di fonti, che e' uno dei criteri Information Gain post-core-update marzo 2026. Per contrasto, A2A ha 2 recensioni da 2 fonti diverse (Reddit + YouTube).
**Fix**: sostituire almeno 1 delle 3 recensioni Iren con una da Reddit o Facebook. Cercare in `data/reviews.json` se esiste gia' una review Iren da fonte diversa; se no, e' accettabile anche 2 recensioni (invece di 3) purche' da fonti diverse. Alternativa: verificare che il video YouTube sia recente (< 12 mesi) per mantenere il segnale freshness.

### W2 — Classi CSS residue dal template (`--enel` / `--eni`)
**Dove**: INTRO `ppn-radar-compare__card--enel`, `ppn-radar-compare__name--enel`, `ppn-radar-compare__card--eni`; TESTO `ppn-offer-note--enel`, `ppn-offer-note--eni`, `expert-item--enel`, `expert-item--eni`.
**Problema**: i nomi classe contengono `--enel` e `--eni`, residui di copy-paste dalle pagine precedenti. Non rompe nulla (sono solo modifier BEM), ma e' code smell che:
1. confonde manutenzione futura
2. se Google ispeziona HTML rendered, potrebbe essere uno (debole) fingerprint di template riuso
**Fix**: rinomina in `--iren` / `--a2a` con find-replace locale sui due file HTML. Operazione meccanica, nessun rischio di rottura.

### W3 — Densita' keyword al limite (2.3% per termine)
**Dove**: TESTO, conteggio "iren" ~20 e "a2a" ~20 occorrenze su ~850 parole body.
**Problema**: densita' ~2.3% per ogni brand, borderline rispetto alla soglia 2.5% della Gotcha #5. Molte occorrenze sono dentro `<strong>`, che amplifica il segnale.
**Fix**: rimuovere 2-3 bold ridondanti su "Iren" e "A2A Energia" nel body text (non nelle intestazioni o nelle card offerta). Preferenza: rimuovere bold nei paragrafi dove i nomi ricorrono piu' volte nella stessa frase.

---

## Note (INFO)

### I1 — Divergenza prezzo gas Iren vs eni-o-iren (accettabile)
In `eni-o-iren` l'offerta gas Iren usata e' **Iren Revolution Spese Protette Gas** a 0,626 €/Smc.
In questa pagina l'offerta gas Iren e' **Iren Web Self Gas** a 0,53 €/Smc.
**Non e' un errore**: sono due offerte Iren diverse, quindi prezzi diversi. La variazione e' editorialmente giustificata (angolo digital-first vs multiutility) e aiuta ANCHE a differenziare il template trap tra le due pagine. Verificare che entrambe le offerte esistano realmente nel catalogo Iren ad aprile 2026.

### I2 — No exports GSC/Ahrefs dedicati
Pagina nuova: nessun `exports/` disponibile. Fallback GSC su `spec_offerte_ready/data/new gsc/.../Queries.csv` mostra che:
- nessuna query "iren o a2a" / "meglio iren o a2a" in impressions (target completamente nuovo)
- ecosystem keyword forte: "iren recensioni" (2443 imp), "iren luce" (4664 imp), "iren luce e gas" (6767 imp), "a2a servizio clienti" (4908 imp), "a2a numero verde" (24585 imp)
- questo giustifica il dual focus luce+gas e la sezione recensioni; monitorare dopo 30 giorni per verificare che la pagina intercetti long-tail decisionali.

### I3 — H1 non presente nel file HTML
L'HTML non contiene `<h1>`: l'H1 viene iniettato da WordPress dal campo title del post (vedi `WP_METADATA.md` — `Iren o A2A? Confronto offerte, prezzi e recensioni 2026`). Comportamento corretto per il template x-or-Y, segnalato solo per trasparenza.

---

## Keyword Coverage

| Keyword | Volume/Imp (GSC) | Sezione | Stato |
|---------|------------------|---------|-------|
| iren o a2a | 0 (nuova) | H1 + H2 principale + intro + expert verdict | coperta |
| meglio iren o a2a | 0 | H2 "Meglio Iren o A2A Energia?" | coperta |
| iren recensioni | 2443 | H3 "Iren e A2A Energia: recensioni..." + carousel | coperta |
| iren luce | 4664 | H3 "Offerte luce: Iren Revolution Salute Luce vs A2A Click Luce" | coperta |
| iren luce e gas | 6767 | Intro + H2 principale + sezioni luce+gas separate | coperta |
| a2a servizio clienti | 4908 | radar (metrica "Servizio clienti") + metodologia | parziale (no sezione testuale dedicata, solo segnale radar) |
| iren e conveniente | 158 | H2 "Conviene di piu' Iren o A2A?" + expert verdict | coperta |
| a2a prezzo bloccato | n/d | pros A2A + offer note + review "prezzo bloccato per un anno" | coperta |
| iren revolution salute | n/d | esplicita in title offerta + pros + expert grid | coperta |
| a2a click | n/d | esplicita in title offerta + verdict | coperta |

**Nessuna keyword critica scoperta.** La copertura "servizio clienti A2A" e' parziale: solo segnale radar, nessun paragrafo dedicato. Accettabile per il template X-or-Y (le guide di servizio clienti vivono su pagine dedicate) ma e' un gap di information gain da tenere d'occhio.

---

## Information Gain Assessment

**Elementi unici dichiarati dal generator (verificati)**:

1. **Angolo "multiutility Nord Italia con modelli di presidio territoriale"** → VERIFICATO DISTINTIVO.
   - Presente in H2 principale ("Il confronto tra due multiutility del Nord Italia")
   - Espanso nell'intro con dati industriali specifici: Iren nasce da servizi pubblici di Torino/Genova/Reggio Emilia/Parma (ciclo idrico + non-commodity); A2A e' lombarda, nata nel 2008 dalla fusione AEM Milano + ASM Brescia, digital-first.
   - Ripreso nel verdict expert ("modello di presidio territoriale").
   - Distintivo vs le altre 2 pagine parallele (eni-o-a2a, eni-o-iren) che avrebbero il focus sull'incumbent nazionale vs multiutility — questo e' l'unico confronto multiutility vs multiutility del batch.

2. **Pros Iren su Revolution Salute polizza sanitaria + lock-in 2028** → VERIFICATO DISTINTIVO.
   - Presente in pros/cons table, offer note luce, expert grid item.
   - Dettagli first-hand specifici: "teleconsulti medici", "servizi veterinari e rete convenzionata", "prezzo bloccato fino al 2028" (vs 12 mesi competitor).
   - Non derivabile da eni-o-iren che usa un'offerta Iren DIVERSA (Revolution Spese Protette Gas, angolo protezione volatilita' gas invece che bundle sanitario).
   - Information gain solido: dato di prodotto raro (polizza sanitaria + energia + lock-in 2 anni e mezzo) non replicato dai competitor SERP tipici.

3. **Expert box Daniele Pjetri tarato su dilemma territoriale vs digital** → VERIFICATO DISTINTIVO.
   - 4 expert-item: "Se vivi nei bacini Iren" / "Se vuoi bolletta leggera A2A" / "Se vuoi prezzo bloccato lunga durata Iren" / "Se vuoi 100% green A2A".
   - Framework decisionale scenario-based, non "dati affiancati". Distintivo vs template generico.
   - Link autore /redazione/daniele-pjetri/ funzionante (nome reale, coerente con altre pagine x-or-y).

**Verdetto information gain**: 3/3 elementi unici dichiarati sono effettivamente distintivi rispetto alle altre 2 pagine generate in parallelo oggi (eni-o-a2a, eni-o-iren). Template trap NON in allarme — il differenziale editoriale regge.

**Cosa aggiunge vs competitor SERP tipici** (blog comparativi genereici):
- Radar proprietario con scoring documentato (metodologia accordion aperto)
- Stime mensili editoriali con canoni e €/kWh + €/Smc separati
- Verdict decisionale multi-scenario (4 scenari utente)
- Recensioni reali con link verificabili
- Contesto industriale (fusione 2008, bacini Iren) che supera la logica "tabella pro/contro"

**Cosa manca** (gap residuo, non bloccante):
- Nessun dato quantitativo sul servizio clienti A2A (solo segnale radar 62/100); un competitor con un caso d'uso specifico potrebbe sorpassarci qui
- Nessun riferimento alle tempistiche reali dello switch (switching time) — gap comune a tutta la famiglia x-or-y, non specifico di questa pagina

---

## E-E-A-T Check

| Criterio | Stato | Note |
|----------|-------|------|
| Expert card nome reale + foto + link autore | OK | Daniele Pjetri, foto jpeg, link `/redazione/daniele-pjetri/` |
| Metodologia documentata | OK | accordion `ppn-methodology` con 4 item (offerte, notorieta', servizio clienti, ranking fornitore) |
| Fonti citate | OK | ARERA Portale Offerte (link diretto open-data), Altroconsumo, Trustpilot |
| Disclaimer prezzi "stima editoriale" | OK | presente sia nella metodologia che nell'intro delle card deal |
| CTA compliance non-partnership | OK | `info-text` dichiara "Papernest non e' partner di Iren ne' di A2A Energia" |
| Placeholder `$IT_*$` intatti | OK | 6 placeholder presenti e non modificati (`$IT_CTA_Testo$`, `$IT_today_date$`, `$IT_NRJ_BOX_Orari_Apertura$`, `$IT_CTA_Info_Hover_Text$`, `$IT_NRJ0_MLluce_fullwidth_convenienti$`) |
| Link recensioni ben formati | OK | URL YouTube/Reddit validi, tutti con `rel="noopener noreferrer"` |
| Data ultimo aggiornamento | OK | `$IT_today_date$` nel block autore |

Penalita' -3 su E-E-A-T: diversita' fonti recensioni Iren (tutte da stesso video YouTube → W1).

---

## Humanization Check

**Segnali human positivi (presenti)**:
- Opinione editoriale chiara: "A2A Click risulta piu' leggera di Iren Revolution Salute sia sulla luce che sul gas" (presa di posizione, non neutro)
- Riferimento temporale specifico: "ad aprile 2026", "sulla base delle stime mensili editoriali"
- Dettaglio settore specifico: fusione AEM Milano + ASM Brescia 2008, bacini Iren (Torino, Genova, Reggio Emilia, Parma) — dettagli che solo chi conosce la storia industriale italiana include
- Framework scenario-based nel verdict (4 profili utente)
- Varazione lunghezza paragrafi (intro lungo, secondi paragrafi brevi con link interni)

**Red flag AI (assenti)**:
- Nessuna simmetria meccanica pro/contro (3+3 pro, 3+3 contro con testi di lunghezze diverse, non cloni)
- Hedging controllato (non ripetuto "potrebbe/tendenzialmente")
- Connettivi colloquiali italiani: "cosi'", "sotto trovi", "gioca la sua partita su un altro terreno" (non "pertanto/inoltre")

**Red flag AI deboli (osservati)**:
- Il verdict expert ha struttura molto simile alla pagina eni-o-iren (pattern "Per un profilo domestico standard... Ma il confronto tra queste due [...] si gioca soprattutto sul modello di..."). Non bloccante — e' la voce editoriale Pjetri consistente tra pagine — ma tenere d'occhio se si espande il template.

Nessun intervento Humanization necessario. Score 13/15 (no full 15 perche' il verdict expert beneficerebbe di 1-2 frasi first-hand ancora piu' specifiche, es: "nei forum r/italyinformatica negli ultimi 6 mesi..." o "ho confrontato le 2 bollette tipo").

---

## Technical Micro-Audit

| Check | Stato |
|-------|-------|
| Heading hierarchy (H2 > H3, no salti) | OK (2 H2 + 2 H3 + 1 H3 carousel) |
| Alt text / aria-label su SVG | OK (`aria-label="Grafico radar Iren"` / `A2A Energia`) |
| `<script>` wrap `setTimeout` + `try/catch` | OK (linee 147-171 TESTO) |
| Placeholder `$IT_*$` intatti | OK |
| Media query `@768px` presenti | OK (radar compare + body content + carousel) |
| `rel="noopener noreferrer"` su link esterni | OK su link recensioni e Portale Offerte |
| Inline style su elemento radice | OK (< 200 char) |
| Classi BEM coerenti | WARNING (vedi W2: residui `--enel` / `--eni`) |

---

## QA Gates

- [x] Input letti: INTRO + TESTO + WP_METADATA (+ GSC fallback)
- [x] Ogni finding ha severity + fix concreto
- [x] Information Gain valutato contro i 3 elementi unici dichiarati
- [x] Humanization check su INTRO e TESTO
- [x] Score calcolato con pesi corretti (17+22+22+12+13=86)
- [x] Verdetto coerente: 0 CRITICAL → READY anche sopra soglia 80
- [x] Nessun placeholder `$IT_*$` toccato
- [x] Report salvato come `AUDIT_REPORT.md` nella cartella pagina
