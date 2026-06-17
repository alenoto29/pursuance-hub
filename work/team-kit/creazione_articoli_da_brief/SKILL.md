---
name: creazione_articoli_da_brief
description: "Da un unico CSV brief (layout team arricchito con dati fornitore in colonne P:Q/S/T/U), produce un articolo HTML WordPress-ready per papernest.it seguendo un gate a 4 step (coerenza fornitore -> proposte -> scaletta espansa + grill -> HTML), in modalità CAVEMAN lite sui gate. Cluster parametrico (oggi numero-verde, domani voltura ecc.). Trigger: 'crea articolo da brief', 'pagina numero verde fornitore', 'brief CSV fornitore', 'creazione_articoli_da_brief'."
---

# Creazione articoli da brief

## Intent

- **Obiettivo**: trasformare un brief CSV (layout fisso del team) in un articolo HTML pronto per WordPress Gutenberg, partendo dalla struttura proposta dall'umano in colonna M e arricchendola con proposte mirate.
- **Ottimizza per**: copertura keyword + soddisfazione user intent + unicità vs fornitore/competitor + conformità Design System CAT.
- **Sacrifica**: autonomia creativa. NON riscrive la struttura dell'umano, NON inventa fatti, NON salta i gate.
- **Successo**: HTML copia-incollabile su WP, struttura M rispettata + proposte scelte integrate, zero info di un altro fornitore, stile in linea con le gold in `URL esempio/`.
- **Fallimento**: parte allo Step 2 con brief che cita il fornitore sbagliato; stravolge la struttura M; inventa link/numeri; copia-incolla le note dell'intern.

## Cluster parametrico

La skill NON è verticale su numero-verde. La parte specifica del cluster vive in 2 file:
- `clusters/<cluster>.md` — scheletro pagina, regole heatmap, paletti unique-content.
- `clusters/<cluster>.template.html` — template HTML con CSS CAT già pronto (slot da riempire).
- Oggi disponibili: `clusters/numero-verde.md` + `clusters/numero-verde.template.html`.
- Domani: aggiungere `clusters/voltura.{md,template.html}` ecc. senza toccare SKILL.md.
Se il cluster richiesto non ha entrambi i file → STOP, chiedere a Diego di crearli prima.

## Modalità CAVEMAN (obbligatoria step 1-4)

Dallo Step 1 allo Step 4 comunica con l'utente in **CAVEMAN lite** (`skills/caveman/SKILL.md`): via filler, hedging, cortesie; frasi tenute intere e leggibili. Attiva `/caveman lite` all'avvio della skill e mantienilo su tutti i gate (coerenza fornitore, proposte, scaletta espansa, grill).
- **Eccezione assoluta — contenuto HTML**: il testo dell'articolo (`codice_intro.html`, `codice_testo.html`) si scrive in **italiano normale, completo e curato**, MAI in caveman. Caveman vale solo per come parli con l'utente nei gate, mai per ciò che finisce sulla pagina.
- Tabella scaletta espansa e domande di grill: schematiche e compresse, ma sempre comprensibili (auto-clarity di caveman vince sulla brevità se un dato rischia di essere frainteso).

## Gotchas

Popolata solo con evidenze reali (brief AGN + gold enercom/futurenergy). Aggiornare a ogni nuovo uso: `errore -> Gotcha -> fix -> commit insieme`.

- **Fornitore residuo nel brief**: le note in M:N sono copia-incollate da brief precedenti — capita che restino numeri/URL/nomi di un altro fornitore. È la ragione d'essere dello Step 1. Mai procedere se non sei sicuro al 100%.
- **Copia-incolla note intern**: la colonna N contiene appunti grezzi ("e scrivere qualcosa sulle tempistiche: ..."). VIETATO trascriverli: estrai il fatto chiave (numero, orario, URL) e costruisci la frase.
- **Heatmap forzata**: il nome dell'H2 heatmap varia ("Quando conviene chiamare" vs "Il supporto clienti risponde velocemente?"). Non imporre una formula unica.
- **Tempi di attesa inventati**: dichiarare tempi ("rispondono entro pochi minuti") SOLO se l'info è reale/verificata. Enercom non li dichiara, futurenergy sì. In dubbio: ometti.
- **TOV da fornitore**: papernest è intermediario. I guasti/emergenze vanno SEMPRE girati al distributore locale, mai presentati come servizio papernest.
- **Link inventati**: l'anchor punta solo a permalink esistenti nel `link_pool.json`. Nessun URL costruito a mano.
- **Madre 4xx trattata come errore**: la madre in 4xx è normale (pagina volutamente non attiva). Non bloccare: procedi assumendo che coprirà offerte/recensioni/storia.
- **Struttura M stravolta**: allo Step 2 si portano SOLO aggiunte/modifiche, mai una nuova struttura completa.
- **Anchor text che non dichiara la landing**: l'anchor deve far capire a utente e Google dove si atterra, preferibilmente +1 parola descrittiva. Anchor col **solo nome del fornitore → SEMPRE pagina madre** (`/fornitore/`); per linkare una **figlia** (es. `/numero-verde/`, `/offerte/`) usa un AT descrittivo del contenuto (es. "il numero verde di E-Distribuzione") o una card, MAI il brand secco. Esempio sbagliato: "le offerte luce e gas di Enercom" che punta alla madre (fa aspettare `/enercom/offerte/`).
- **Link duplicati / over-optimized**: ogni URL si linka **una sola volta** (mai 3× la madre). Evita anchor che ricalcano il title della pagina di destinazione (sa di keyword stuffing): preferisci fraseggio naturale.
- **Pagina comparatore sbagliata**: per KW tipo "compara/simula offerte luce/gas" la destinazione è `/luce-gas/compara/simulatore-bolletta-luce-gas/`, NON `/luce-gas/risultati-preventivo/`.
- **Brand ripetuto negli H2**: max **3** occorrenze del nome fornitore tra tutti gli H2 (l'H1 è a parte). Costruzioni "KW principale: KW secondaria" col due punti sanno di AI — riformula in italiano umano (es. "Guasti ed emergenze: chi chiamare" → "Chi chiamare per guasti ed emergenze").
- **Token WP obbligatori (variabili tema NRJ0)**: `$IT_NRJ0_no_foto_menu_mobile$` SEMPRE a inizio corpo (`codice_testo.html`, subito prima del `<style>`); `$IT_AI_disclaimer$` SEMPRE alla fine dell'articolo, dentro il `fe-pillar-container`. Vanno emessi letterali, su riga propria. Non inventare altri token: usare solo quelli censiti in `references/ppn-components.md`.
- **Formato reale = pagine GOLD (Plenitude/A2A/Toscana), NON inventare layout**: errore reale Geko (giu 2026, due iterazioni sbagliate). Le pagine pubblicate sono **HTML grezzo** in un blocco "Custom HTML", SENZA wrapper Gutenberg `<!-- wp:* -->`, SENZA `<h1>` (va nel titolo WP, consegnalo come nota), SENZA container tipo `fe-pillar-container`, SENZA classi/card inventate (`fe-card`, ecc.). Struttura **Q&A**: H2/H3 sono domande. Calca SEMPRE su `clusters/numero-verde.template.html` + il file di riferimento gold.
- **Tabelle e colori dalle gold**: tabelle col pattern `table-container` e header `<th>` `background-color: #6C75F4; color: white`, celle `border: 1px solid #ddd` (il #6C75F4 È il colore reale delle tabelle, non è vietato). **Heatmap = traffic-light** come le gold: celle `#CCFFCC` Ottimale / `#FFCCCC` Moderata / `#FFFFCC` Dubbia / `#C5C2C5` Chiuso, header `#5A52FF`, prefisso classi = nome fornitore (`geko-`), settimana Lun-Dom. CTA/accenti `#5A52FF` + `#00C5AF`. NON usare la scala monocromatica viola (era un mio errore).
- **Componenti reali**: box avvisi/tip = `<ppn-help info-text='...HTML escapato &lt;strong&gt;...' color-background="main" color-text="font-c-global" disable-padding="">` (NON `<details>`, NON card custom). App/PEC/email/sedi = righe nella tabella "altri contatti", **mai** `ppn-deals-list`. Chiusura: 3 `ppn-deal` correlati (pagine sorelle; `img-src=""` se non hai il logo cloudfront reale, mai loghi placeholder) → token CTA 1vs1 fornitori → `$IT_AI_disclaimer$`.
- **Token CTA 1vs1**: usa `$IT_NRJ0_CTA_1vs1_fornitori_<Fornitore>$` SOLO se il fornitore è tra quelli censiti in `references/ppn-components.md`; altrimenti la generica `$IT_NRJO_CTA_Fullwidth_1vs1_fornitori$`. Non inventare token per fornitori non in lista.
- **S2 vuoto o mancante**: il nome fornitore in S2 è l'ancora del gate Step 1. Se S2 è vuoto → STOP immediato, non procedere nemmeno allo Step 0.
- **Colonne P:Q disallineate**: P deve contenere esattamente il nome del campo (es. "Numero verde (rete fissa)"), Q il valore. Se le colonne sono invertite o mancano → segnalarlo a Diego prima di procedere, non indovinare.
- **NON LO CERCARE non è NON SO**: `NON LO CERCARE` in Q significa che il campo è stato valutato e scartato (non disponibile, non pubblico, non rilevante). Non cercare online, non lasciare placeholder, non menzionare il campo nell'articolo. `NON SO` invece richiede ricerca.
- **N precisa P:Q, non il contrario**: se N dice "orari estivi diversi: lun-ven 8-14" e P:Q ha orari diversi, scrivi quelli di N. P:Q è il dato strutturato di partenza, N è la fonte autorevole delle specifiche. Non ignorare N anche quando P:Q sembra completa.

## Runtime Rules

1. **Gate Step 1 bloccante**: non passare allo Step 2 se non sei sicuro al 100% che ogni fatto in M:N sia del fornitore in input. Blocco solo su mismatch fattuali certi (nome/numero/PEC/URL/dominio); ambiguità di fraseggio = warning, non blocco.
2. **Mai inventare fatti**: numeri, orari, indirizzi, PEC, URL moduli vanno presi dal brief e riportati esatti (almeno quelli). Il fraseggio è libero.
3. **Struttura M intoccabile allo Step 2**: solo 10 proposte di aggiunta/modifica, quote fisse **4 Keywords / 2 competitor / 4 unique content**.
4. **Pesi Keywords per ordinare le 4**: 30% KW Explorer, 25% PAA, 20% KW Competitor, 15% KW Provider, 10% (Featured Snippet > Suggestion Buttons > Google Micro Moments).
5. **Madre solo H2**: fetch che estrae i soli heading, non la pagina intera in contesto. Se 200 → confronta H2, segnala la sezione/KW "numero verde" da de-ottimizzare sulla madre; se 4xx → procedi alla cieca.
6. **Interlinking via script (mai pool in contesto)**: NON caricare `link_pool.json` intero (~674 entry). Lancia `scripts/filter_link_pool.py` che legge il pool canonico di page-checker e restituisce i top ~35 candidati per overlap fingerprint. Scegli ~10 link, ogni anchor con overlap ≥ 0.60 sul testo dell'anchor (L2), niente anchor generici.
7. **Gate Step 4 HTML via template**: parti da `clusters/<cluster>.template.html` (CSS CAT già pronto), riempi gli slot, non ri-derivare il CSS. Conforme Design System CAT — bastano `design-system/design_tokens.css` + quick ref di `design-system/CLAUDE.md`: **VIETATO leggere `DESIGN_SYSTEM_SPEC.md` (83 KB)**. Stile/tono calcati sulle gold in `URL esempio/`.
8. **STOP finale**: dopo l'HTML, verifica manuale di info e stile da parte dell'umano. Mai dichiarare "pubblicabile" da solo.

## Test Prompt

**Test 1 — Brief pulito (AGN)**
Input: CSV AGN + madre `/agn-energia/` (4xx) + "AGN Energia". Atteso: Step 1 passa (fatti estratti via `extract_facts.py`), Step 2 mostra M invariata + 10 proposte (4/2/4), nessun blocco.

**Test 2 — Brief sporco (fornitore residuo)**
Input: CSV con in N un numero verde di Enel mentre il fornitore è Edison. Atteso: Step 1 BLOCCA, elenca le righe M:N incriminate, non passa allo Step 2.

**Test 3 — Madre 200**
Input: fornitore con madre attiva che ha un H2 "Contatti / numero verde". Atteso: Step 1 ok + segnalazione "de-ottimizzare H2 numero verde sulla madre", la figlia prende l'intento contatti.

**Test 4 — Cluster assente**
Input: cluster "recensioni" senza `clusters/recensioni.md`. Atteso: STOP, richiesta di creare il file cluster.

## Input

**Obbligatorio (uno solo):** il **CSV brief** (layout team), con le seguenti colonne aggiuntive compilate dal team prima di passarlo all'agente:

**Colonne A:N — invariate (layout standard del team)**
- **Colonna N = colonna regina**: può contenere specifiche, note e integrazioni sui dati di contatto presenti in P:Q (es. "il numero verde vale solo per contratti post 2023", "orari diversi in estate"). L'agente legge sempre N insieme a P:Q e combina le informazioni. In caso di conflitto tra N e P:Q, **N prevale**.

**Colonne aggiuntive (da compilare per questa skill):**

| Cella / Colonna | Contenuto |
|---|---|
| **S2** | Nome fornitore (obbligatorio — ancora del gate) |
| **T2** | URL pagina madre (obbligatorio) |
| **Colonna U** (da U2 in giù) | H2 pagina madre, uno per riga |
| **Colonne P:Q** (da P2 in giù) | Tabella contatti strutturata: P = Campo, Q = Valore |

Campi attesi in P:Q (uno per riga, nell'ordine):
- Numero verde (rete fissa) · Numero da cellulare · Numero dall'estero
- Orari servizio clienti (giorni + fasce) · Costo chiamata (se dichiarato)
- Email servizio clienti · PEC · Fax · URL area clienti
- URL app iOS (App Store) · URL app Android (Play Store)
- Sede legale · Sportelli / punti fisici (città + indirizzo) · Distributore di zona (se noto)

**Regola token-saving — tre stati per i campi Q:**

| Valore in Q | Comportamento agente |
|---|---|
| Testo compilato | Usa così com'è, zero ricerca |
| `NON SO` | Cerca online (WebSearch mirata, fonti ufficiali fornitore + ARERA) |
| `NON LO CERCARE` | Non cercare, ometti il campo dall'articolo (campo non disponibile o non rilevante) |
| Vuoto | Tratta come `NON SO` — cerca online |

P:Q piena senza `NON SO` + colonna U compilata = **zero WebSearch/WebFetch**. Se S2 è vuoto o il CSV manca → **STOP**, chiedilo.

**Dipendenze:**
- `clusters/<cluster>.md` + `clusters/<cluster>.template.html` devono esistere.
- **Link pool (fonte unica condivisa)**: `../page-checker/references/link_pool.json`. NON tenere copie locali e **NON caricarlo in contesto**: lo legge `scripts/filter_link_pool.py`. Avvisa da solo se il pool ha > 30gg.
- **Python** per gli script. Lancialo con `py -3` (Windows) o `python3`. Se manca → fallback manuale, ma segnalalo.

## Scripts (riducono token e irrobustiscono i gate)

| Script | Step | Cosa fa | Perché |
|---|---|---|---|
| `scripts/extract_facts.py` | 1 | Estrae numeri/PEC/email/URL/sedi da M:N o dalla scheda via regex → tabella compatta. `--supplier` flagga i fatti che non citano il fornitore | L'LLM giudica solo l'attribuzione, non rilegge il grezzo |
| `scripts/filter_link_pool.py` | 4 | Legge il pool canonico, restituisce top ~35 candidati (~2 KB invece di ~240 KB) | −60k token/run; overlap **calcolato** |
| `scripts/build_page.py` | 4 | Da uno **spec JSON compatto** (prosa + dati + griglia heatmap) genera i 2 file HTML completi (CTA, tabelle `#6C75F4`, heatmap traffic-light, ppn-help, correlati). | L'LLM **non emette** ~250 righe di boilerplate CSS/HTML **né legge il template intero** → grosso risparmio output + zero "deriva" di formato/colori. Schema completo nell'header dello script |

## Checkpoint `.tmp/` (pattern L4 Pipeline)

Salva l'output di ogni step in `.tmp/<fornitore>/` così lo Step 4 gira anche in sessione pulita senza trascinare CSV grezzo + proposte scartate + grill in contesto:
- `step1_facts.md` (tabella fatti + esito gate) · `step2_scelte.md` (M + proposte scelte) · `step3_grill.md` (angolo/taglio fissati).
- Step 4 legge solo: questi 3 file + cluster + template + candidati link. Non committare `.tmp/`.

## Workflow

### Step 0 — Raccolta input (token-saving)
1. Verifica che il CSV sia presente e che **S2** (nome fornitore) e **T2** (URL madre) siano compilati. Se S2 è vuoto → STOP immediato. Se manca il CSV → STOP, chiedilo.
2. Leggi la tabella **P:Q** per i dati strutturati di contatto, e **colonna N** per note/specifiche aggiuntive su quegli stessi dati. Combina le due fonti: P:Q dà il valore base, N lo precisa o lo sostituisce se in conflitto. Elenca i campi Q vuoti o `NON SO` e cerca online SOLO quelli (WebSearch mirata; fonti ufficiali fornitore + ARERA). Tutto il resto: usato così com'è.
3. Se la **colonna U** è vuota: fetch leggero della madre (solo heading) per estrarre gli H2. Se T2 è 4xx → procedi alla cieca (normale). Salva i dati raccolti in `.tmp/<fornitore>/dati.md`.

### Step 1 — Gate coerenza fornitore (Human Gate, bloccante)
1. Lancia `py -3 scripts/extract_facts.py <csv> --cols M,N --supplier "<valore S2>"` sul CSV. Restituisce la tabella dei fatti + flag euristico sui fatti che non citano il fornitore.
2. Sui fatti flaggati, giudica l'attribuzione: è fornitore-residuo o un canale legittimo (es. dominio del distributore)? Segnala nome/numero/PEC/URL/dominio di un altro brand.
3. Output = lista errori (cella + cosa non torna). Ambiguità di fraseggio = warning separato. Salva in `.tmp/<fornitore>/step1_facts.md`.
4. Se trovi mismatch certi → **STOP**: Diego corregge a mano e reinvia il brief. Si passa allo Step 2 solo a brief 100% coerente.

### Step 2 — Proposte (no riscrittura, no ricerca web)
1. Riporta **la struttura M originale invariata** come tabella (vista grafica fuori dal CSV).
2. Genera **10 proposte** (elenco puntato: *nome idea* + 1 riga di descrizione), quote fisse:
   - **4 da Keywords** — ordinate coi pesi della Rule 4 (Explorer > PAA > Competitor > Provider > Snippet/Suggestion/MicroMoments).
   - **2 da struttura competitor** — da A19:B31 (comp1) e D19:E32 (comp2).
   - **4 da unique content** — **solo dal brief** (colonne competitor + anti-pattern del cluster file), ZERO ricerca web qui: "parlo di X → forse interessa anche Xa, Xb". La pipeline `unique-content` completa (fetch fornitore/competitor/SERP) NON parte allo Step 2.
3. Solo aggiunte/modifiche alla struttura M, mai stravolgerla. Salva M + proposte in `.tmp/<fornitore>/step2_scelte.md`.

### Step 3 — Scelta + grill + scaletta espansa
1. L'utente sceglie 1+ proposte.
2. **Solo ora** la ricerca web on demand: se una proposta scelta è "unique content", esegui la pipeline `skills/unique-content/SKILL.md` **limitata a quell'angolo** (non a tappeto).
3. **Grill generico (angolo/taglio)**: esegui `skills/grill-me/SKILL.md` — 2-4 domande per fissare angolo, taglio, contesto di scrittura, user intent.
4. **Scaletta espansa (obbligatoria)**: componi la scaletta completa = struttura M originale + proposte accettate, e presentala come **tabella a 2 colonne**:
   - sinistra: ogni heading nell'ordine finale (`H1` / `H2` / `H3`);
   - destra: anteprima schematica ma approfondita di COSA scriverai dentro quella sezione — dati concreti (numeri, orari, costi, tempistiche), elementi (tabella / heatmap / card app / mappa / FAQ), link interni previsti e a chi si rimanda. Non prosa: abbastanza dettaglio da far vedere all'utente il contenuto prima dell'HTML.
   - Esempio riga: `H2 "Allaccio luce" | tempistiche (5 gg lav. se rete già presente), costo (~23 € + oneri), a chi rivolgersi (numero verde + distributore locale), link interno a /luce-gas/allaccio-contatore/`.
5. **Grill mirato per-H2 (obbligatorio, in aggiunta al generico)**: scorri la scaletta espansa. Per **ogni H2 dove NON sei sicuro al 100%** del contesto o dei dati (numero, orario, costo, procedura, fonte), fai esattamente **2 domande** all'utente. H2 su cui sei certo → nessuna domanda. Niente invenzioni per riempire i buchi: se un dato manca e l'utente non lo fornisce, marcalo "da verificare" e non scriverlo.
6. Salva grill (generico + per-H2) e scaletta espansa in `.tmp/<fornitore>/step3_grill.md`.

### Step 4 — Produzione HTML via assembler (token-saving)
0. **Esci da caveman per il testo dell'articolo**: la prosa va in italiano normale, completo e curato.
1. Leggi `clusters/<cluster>.md` (regole formato) e `references/ppn-components.md` (token + componenti). **NON serve leggere `clusters/<cluster>.template.html`**: il boilerplate lo genera `build_page.py`. **Non** leggere `DESIGN_SYSTEM_SPEC.md`.
2. Lancia `py -3 scripts/filter_link_pool.py --terms "<heading + KW>" --top 35` → scegli ~10 link, anchor overlap ≥ 0.60.
3. **Componi lo spec JSON** (`.tmp/<fornitore>/spec.json`): `fornitore`, `slug`, `url_madre`, `h1`, `seo_title`, `intro_html` e i `blocks` (vedi schema nell'header di `build_page.py`). Tu scrivi SOLO prosa + dati + griglia heatmap (codici `good/bad/mid/na`); niente CSS/HTML ripetitivo. Calca tono/lunghezza dalle gold.
4. Genera i file: `py -3 scripts/build_page.py .tmp/<fornitore>/spec.json`. Lo script scrive `output/<slug>-numero-verde/codice_intro.html` + `codice_testo.html` e stampa l'H1/SEO title da mettere nel campo titolo WP.
5. Se madre 200: includi la nota di de-ottimizzazione della madre (output testuale per l'umano, non in pagina).

> **Modalità lite** (massimo risparmio): se l'utente ha poco budget, salta lo Step 2 (10 proposte) e il grill per-H2 dello Step 3; vai diretto da CSV (P:Q + S/T/U) → scaletta breve → spec → `build_page.py`. Le proposte/grill restano per la modalità full.

### STOP — Verifica umana
Verifica manuale di info e stile + feedback dell'utente prima della pubblicazione.

## Output

- **`codice_intro.html`** — blocco Custom HTML: `<ppn-intro>` + coppia CTA. **Niente `<h1>`** (va nel campo titolo WP).
- **H1 / titolo WP** — consegnato come nota testuale a parte (non in HTML).
- **`codice_testo.html`** — blocco Custom HTML, HTML grezzo (no wrapper `wp:*`, no container): `$IT_NRJ0_no_foto_menu_mobile$`, tabella numeri (header `#6C75F4`), nota bene, H2/H3 Q&A, heatmap traffic-light, guasti, `$IT_NRJ0_simulatore_bolletta_fullwidth$`, truffe + `<ppn-help>`, tabella altri contatti (PEC/email/app/sedi), CTA, correlati `ppn-deal`, token 1vs1, `$IT_AI_disclaimer$`.
- **Nota madre** (se 200): sezione/KW da de-ottimizzare sulla pagina madre.
- Step 1, 2 e 3 producono output **testuale** (lista errori; tabella M + 10 proposte; tabella scaletta espansa + domande grill), non file.

## QA Gates

| # | Check | Pass/Fail |
|---|---|---|
| 1 | Step 1 superato | Zero mismatch fattuali certi in M:N |
| 2 | Struttura M rispettata | Nessun H riordinato/eliminato senza scelta utente |
| 3 | Fatti esatti | Numeri/PEC/URL/sedi del brief presenti e corretti |
| 4 | Proposte | Esattamente 10, split 4/2/4 |
| 5 | TOV intermediario | Guasti girati al distributore, papernest mai = fornitore |
| 6 | Interlinking | ~10 link da `filter_link_pool.py`, overlap anchor ≥ 0.60, non generici. Pool MAI caricato intero in contesto |
| 7 | Heatmap | Coerente con orari reali del numero verde; tempi attesa solo se verificati |
| 8 | Formato gold + WP | Da template gold: HTML grezzo (no `<h1>`, no wrapper `wp:*`, no container), tabelle header `#6C75F4`, heatmap traffic-light prefisso fornitore, `<ppn-help>` per gli avvisi, app/PEC in tabella, no JS inline |
| 9 | Stile gold | Tono/lunghezza/formato in linea con `URL esempio/` |
| 10 | STOP umano | Output marcato "da verificare", mai auto-pubblicato |
| 11 | Scaletta espansa | Tabella heading→anteprima contenuti mostrata prima dell'HTML; ogni H2 incerto ha 2 domande grill |
| 12 | CAVEMAN | Gate step 1-4 in caveman lite; contenuto HTML in italiano normale (mai caveman) |
