# Mini-audit — cannibalizzazione `/offerte-luce/` esistente vs `/offerte-luce-prezzo-fisso/` nuova

**Scope**: verificare quanto contenuto "prezzo fisso" c'è nella pagina esistente `/luce-gas/compara/offerte-luce/` e come ridurlo per evitare cannibalizzazione con la nuova pagina `/luce-gas/compara/offerte-luce-prezzo-fisso/`.

**Pagina analizzata**: `https://www.papernest.it/luce-gas/compara/offerte-luce/`
**Data fetch**: 2026-04-15
**Metodo**: curl + extraction Python (WebFetch ha restituito solo CSS, fallback curl)
**Output**: questo file — **nessuna modifica applicata alla pagina** (Alessandro ha chiesto solo analisi).

---

## 1. Dati GSC della pagina esistente (da `INPUT/.../Pages.csv`)

| Metrica | Valore |
|---|---|
| Impressions / mese | **17.371** |
| Click / mese | 74 |
| CTR | 0.43% |
| Posizione media | **13.51** (pagina 2) |

**Query principali che già intercetta** (da `Queries.csv`):
- `offerte luce` → 5.559 impr pos 9.97 (il target naturale di questa pagina)
- `migliori offerte luce` → 3.075 impr pos 8.80
- `offerte luce casa` → 1.828 impr pos 15.54
- `offerte luce prezzo fisso` → **886 impr pos 9.72** ← **CANNIBALIZZAZIONE**
- `offerte luce seconda casa` → 1.060 impr
- vari branded (poste, eni, enel, ecc.)

La pagina esistente sta **già intercettando la target kw della nuova pagina** con una buona posizione (9.72).

---

## 2. Identità attuale della pagina esistente

### Title + meta
- **Title**: `Le offerte luce di Aprile 2026: le migliori tariffe per l'energia di oggi - Papernest.it`
- **Meta description**: *"Migliori Offerte Luce: scopri le tariffe luce più convenienti del momento, confrontale tra di loro e scopri come scegliere la migliore!"*
- **H1**: `Le offerte luce di Aprile 2026: le migliori tariffe per l'energia di oggi`

**Osservazione**: il title/H1 sono **già generici** ("le migliori tariffe per l'energia di oggi"), non focalizzati su "prezzo fisso". Questo è positivo: il brand editoriale della pagina è "tutte le offerte luce", non "prezzo fisso". Problema: il **body** è sbilanciato su prezzo fisso nel top fold.

### Schema markup esistente
- **1 blocco JSON-LD** già presente con `@graph` e `Organization` (buono, coerente con quello che abbiamo progettato per la nuova pagina). **Non distruggere**.

---

## 3. Heading tree completo (22 headings)

| # | Tag | Testo | Cannibalizzazione |
|---:|---|---|---|
| 1 | H1 | Le offerte luce di Aprile 2026: le migliori tariffe per l'energia di oggi | — |
| 2 | H3 | Energia PuntoFisso - 24 mesi | 🔴 prodotto prezzo fisso |
| 3 | H3 | Octopus Fissa 12M | 🔴 prodotto prezzo fisso |
| 4 | H3 | Energia Lunga Luce | 🔴 prodotto prezzo fisso (Illumia) |
| 5 | **H2** | **Top 3 migliori offerte luce a prezzo fisso** | 🔴🔴🔴 **CANNIBALE** |
| 6 | H3 | 🥇 Engie Energia PuntoFisso MONO 24 mesi | 🔴 card podio fisso |
| 7 | H3 | 🥈 Octopus Fissa 12M | 🔴 card podio fisso |
| 8 | H3 | 🥉 Illumia Energia Lunga Luce | 🔴 card podio fisso |
| 9 | **H2** | **Altre 10 migliori offerte luce a prezzo fisso da confrontare** | 🔴🔴🔴 **CANNIBALE** |
| 10 | H2 | Top 3 migliori offerte luce a prezzo variabile | ✅ OK (target diverso) |
| 11-13 | H3 | PowerX Plus / Octopus Flex Mono / Energia VedoChiaro | ✅ OK (prezzo variabile) |
| 14-16 | H3 | 🥇 PowerX Plus / 🥈 Octopus Flex Mono / 🥉 Engie Energia VedoChiaro | ✅ OK (prezzo variabile) |
| 17 | H2 | Come funzionano le offerte luce variabili e perché il PUN è decisivo | ✅ OK |
| 18 | H2 | 10 migliori offerte luce a prezzo variabile da confrontare | ✅ OK |
| 19 | H2 | Le offerte luce più convenienti nel mercato libero | ✅ OK |
| 20 | **H3** | **Prezzo Fisso** | 🟡 menzione comparativa |
| 21 | H3 | Prezzo Variabile | ✅ OK |
| 22 | H2 | Come confrontare le migliori offerte luce e scegliere quella giusta? | ✅ OK |

**Legenda**: 🔴 = da rimuovere/ridurre, 🟡 = da ridurre ma tenere, ✅ = lasciare com'è.

---

## 4. Conteggio menzioni body

| Termine | Occorrenze | Nota |
|---|---:|---|
| `prezzo fisso` | **21** | Top fold + 2 H2 dedicati + descrizione offerte |
| `prezzo variabile` | 18 | Coerente con focus bilanciato |
| `pun` | **34** | Copertura entity fortissima — **non toccare** |
| `arera` | 2 | Minimo — **non toccare** (eventualmente rafforzare) |

**Parole totali body**: ~2.571 (stima post-strip)

**Ratio prezzo fisso / body**: stimo **40-50% del body è dedicato al prezzo fisso** (contando: 2 H2 dedicati + 3 H3 prodotto + 3 H3 podio + paragrafi descrittivi + H3 comparativo). **Questa è la parte che cannibalizza**.

---

## 5. Sezioni da toccare — dettaglio + piano

### 🔴 Sezione 1 — "Top 3 migliori offerte luce a prezzo fisso" (H2 #5)

**Contiene**: 3 card podio con Engie, Octopus, Illumia + descrizioni + CTA (stimato 400-600 parole).

**Problema**: è **esattamente il podio top 3** che sta anche nella nuova pagina `/offerte-luce-prezzo-fisso/`. Cannibalizzazione diretta sul modificatore.

**Azione**: **rimuovere interamente** e sostituire con 1 paragrafo breve + link interno.

Testo sostitutivo proposto (da validare con Alessandro):
> *"Cerchi le offerte luce a prezzo bloccato per proteggerti dai rincari? Abbiamo dedicato una guida completa al prezzo fisso, con la classifica mensile e il confronto dettagliato delle tariffe bloccate disponibili oggi sul mercato libero. **→ [Scopri le migliori offerte luce a prezzo fisso di {mese} {anno}](/luce-gas/compara/offerte-luce-prezzo-fisso/)**"*

**Risparmio parole**: ~500
**Link equity**: trasferita alla nuova pagina

### 🔴 Sezione 2 — "Altre 10 migliori offerte luce a prezzo fisso da confrontare" (H2 #9)

**Contiene**: tabella con 10 offerte a prezzo fisso + descrizioni + CTA (stimato 800-1.200 parole).

**Problema**: 10 offerte a prezzo fisso dettagliate → duplicato esatto di quello che sarà il blocco 03 tabella nella nuova pagina.

**Azione**: **rimuovere interamente**. La nuova pagina sarà la fonte canonica per la tabella completa prezzo fisso.

**Risparmio parole**: ~1.000
**Impatto**: nessuno se il link interno (dalla sezione 1) è visibile e cliccabile

### 🟡 Sezione 3 — "Prezzo Fisso" (H3 #20, dentro "Le offerte luce più convenienti nel mercato libero")

**Contiene**: verosimilmente 1 paragrafo comparativo che spiega brevemente il prezzo fisso (stimato 80-150 parole).

**Azione**: **tenere** ma **ridurre a 60-80 parole max**, assicurandosi che:
- Non linki/menzioni offerte specifiche (solo definizione generica)
- Contenga un link *"approfondisci: [migliori offerte luce a prezzo fisso](/luce-gas/compara/offerte-luce-prezzo-fisso/)"*
- Non compaia la keyword `migliori offerte luce a prezzo fisso` in posizione prominente (usare "scopri di più", "approfondisci", "guida dedicata")

**Risparmio parole**: minimo (sezione già corta), ma **riduce il segnale keyword**.

### ✅ Sezione 4 — Top 3 + 10 offerte prezzo variabile (H2 #10, #18)

**Azione**: **non toccare**. La nuova pagina targetta prezzo fisso, non variabile. Queste sezioni non cannibalizzano.

**Suggerimento laterale**: sarebbe anche opportuno pesare le sezioni variabile di più nel top fold, per rafforzare il segnale "questa pagina è sul generico luce / variabile", non sul prezzo fisso.

### ✅ Sezione 5 — "Le offerte luce più convenienti nel mercato libero" + "Come confrontare..." + sezioni PUN/educational

**Azione**: **non toccare**. Sono contenuto editoriale generico che aiuta la pagina a rankare su query broad come `offerte luce`, `migliori offerte luce`, `offerte luce casa`.

### ✅ Sezione 6 — 3 H3 all'inizio "Energia PuntoFisso / Octopus Fissa 12M / Energia Lunga Luce" (senza H2 sopra)

**Contiene**: queste 3 H3 all'inizio (prima del primo H2) sembrano essere un "jump teaser" al podio prezzo fisso. **Rimuovere** insieme alla sezione 1.

---

## 6. Riepilogo azioni proposte

| Azione | Dove | Parole rimosse | Impatto cannibalizzazione |
|---|---|---:|---|
| 1. Rimuovere 3 H3 teaser iniziale (Energia PuntoFisso, Octopus Fissa 12M, Energia Lunga Luce) | Top della pagina | ~100 | Medio |
| 2. Rimuovere H2 "Top 3 migliori offerte luce a prezzo fisso" + 3 card podio | Top fold | ~500 | 🔴 Alto |
| 3. Sostituire con paragrafo+link alla nuova pagina | Stesso posto | +80 | Trasferisce link equity |
| 4. Rimuovere H2 "Altre 10 migliori offerte luce a prezzo fisso da confrontare" + tabella 10 offerte | Mid page | ~1.000 | 🔴 Alto |
| 5. Ridurre H3 "Prezzo Fisso" nella sezione comparativa a ≤ 80 parole con link soft | Bottom page | ~70 | Basso |
| 6. Rinforzare sezioni prezzo variabile e PUN/educational | Tutti i blocchi rimasti | — | Consolida target "variabile + generico" |
| 7. Aggiornare title se necessario | `<title>` | — | Verificare che non abbia "prezzo fisso" |
| 8. Aggiornare meta description se menziona "prezzo fisso" | `<meta>` | — | Mantenere generico |
| **TOTALE** | — | **~1.500 parole rimosse** | |

**Pagina esistente post-intervento**: da ~2.571 parole a **~1.100 parole**. **Attenzione**: questo la renderebbe **sotto-dimensionata** per competere su `offerte luce` (5.559 impr).

### ⚠️ Problema: la pagina post-intervento diventa troppo corta

**Scenario**: se togli 1.500 parole per evitare cannibalizzazione, la pagina scende a ~1.100 parole → rischio di perdere posizione sulla query generica `offerte luce` dove oggi è pos 9.97 con 5.559 impr.

**Soluzioni possibili**:

- **(a) Compensare**: riempire i 1.500 parole rimossi con contenuto originale su **tariffe variabili, PUN dinamiche, mercato libero generico, come cambiare fornitore**. Aumenta la massa sulle entità "variabile" e rafforza il focus della pagina. **Raccomandato**.
- **(b) Minimo intervento**: togliere solo gli H2 "Top 3 prezzo fisso" e "Altre 10 prezzo fisso" ma lasciare i paragrafi descrittivi generici. Perdi 600-700 parole invece di 1.500. Cannibalizzazione ridotta ma non eliminata.
- **(c) Aspettare la nuova pagina live**: pubblica prima `/offerte-luce-prezzo-fisso/`, monitora GSC 4-6 settimane, poi interviene sulla vecchia solo se la cannibalizzazione si manifesta. **Più safe ma più lento**.

**Raccomandazione finale**: combinazione **(c) + (a)**. Ordine:

1. **Pubblica la nuova pagina** `/offerte-luce-prezzo-fisso/` senza toccare la vecchia
2. **Monitor GSC 4 settimane** dopo indicizzazione nuova pagina
3. Se la vecchia inizia a perdere posizione su `offerte luce prezzo fisso` (kw 886 impr pos 9.72) **a favore** della nuova → successo, intervento minimo (solo rimuovere H2 Top 3 prezzo fisso ma tenere il resto)
4. Se la vecchia **resta aggrappata** al modificatore "prezzo fisso" e la nuova non sale → intervento completo **(a)**: rimuovere 1.500 parole + sostituire con contenuto variabile/PUN/generico

---

## 7. Nota di sistema — schema markup della vecchia pagina

La pagina esistente **ha già** uno `<script type="application/ld+json">` con `@graph` che include un blocco `Organization` (papernest.it). Questo è **coerente** con quello che ho progettato per la nuova pagina in `SCHEMA_MARKUP.md` — il blocco Organization sarà lo stesso `@id` (`https://www.papernest.it/#organization`).

**Significa che**:
- Il blocco Organization esiste già a livello dominio, Google lo conosce
- Quando pubblichiamo la nuova pagina con lo stesso `@id`, Google le collega automaticamente allo stesso brand → rafforza topical authority su "papernest = comparatore"
- Non serve fare nulla sulla vecchia pagina per questo — l'identity signal è già consolidato

**Azione**: **nessuna** sul schema della vecchia pagina per ora.

---

## 8. Conclusioni operative

**Stato cannibalizzazione attuale**: 🔴 **alto**
- 2 H2 dedicati a prezzo fisso con podio + tabella (13 offerte)
- 21 menzioni "prezzo fisso" nel body
- GSC conferma: la vecchia pagina ranka pos 9.72 su `offerte luce prezzo fisso` (886 impr)

**Raccomandazione**: **non intervenire subito**. Pubblica prima la nuova pagina, monitora 4-6 settimane, interviene sulla vecchia solo dopo aver visto come Google redistribuisce il ranking.

**Se la cannibalizzazione persiste dopo monitoring**:
- Priorità 1: rimuovere H2 #5 e H2 #9 (Top 3 + Altre 10 prezzo fisso)
- Priorità 2: sostituire con link interno alla nuova pagina
- Priorità 3: compensare con contenuto variabile/PUN per mantenere word count sopra 2.500
- Priorità 4: ridurre H3 "Prezzo Fisso" comparativo a 80 parole max

**Non toccare mai** (anche in intervento massimo):
- Sezioni prezzo variabile
- Sezione "Come funzionano le offerte luce variabili e perché il PUN è decisivo"
- Sezione "Le offerte luce più convenienti nel mercato libero" (tranne il mini-paragrafo H3 "Prezzo Fisso")
- Sezione "Come confrontare le migliori offerte luce"
- Schema markup (già ben fatto)
- Title + meta description (già generici, non contengono "prezzo fisso" esplicito)

---

## 9. Sorgenti

- Fetch live: `https://www.papernest.it/luce-gas/compara/offerte-luce/` (2026-04-15 via curl)
- File grezzo salvato temporaneamente in `/tmp/papernest_offerte_luce.html` (1.19 MB, non committato)
- GSC data: `INPUT/https___www.papernest.it_-Performance-on-Search-2026-04-15 (1)/Pages.csv` + `Queries.csv`
- Heading tree: 22 headings estratti via regex Python
- Keyword count: grep su body post-strip script/style

**Nessuna modifica applicata alla pagina live**. Questo file è un report di analisi — le modifiche verranno applicate solo se/quando Alessandro darà il via operativo post-monitoring della nuova pagina.

---

*Mini-audit generato 2026-04-15 come follow-up all'audit principale `audit_20260415_offerte-luce-prezzo-fisso.md` dopo la decisione D1 di pubblicare su URL nuovo invece che in-place.*

---

# APPENDIX — Mapping HTML concreto (update 2026-04-15 post Alessandro incolla HTML)

Alessandro ha incollato il contenuto dei campi WP `codice_intro` + `codice_testo` della pagina esistente. L'analisi precedente (sezioni 1-8 di questo file) era basata su fetch live via curl — ora ho il **codice sorgente WP esatto** e posso dare un mapping preciso dei blocchi da toccare.

## A.1 — Scoperta critica: il `<ppn-podium>` nel campo `codice_intro` è 100% prezzo fisso

**Questo non lo avevo visto dal fetch HTML renderizzato.** Il podium in cima alla pagina — la prima cosa che l'utente vede sopra la piega — contiene **3 offerte tutte a prezzo fisso**:

```
<ppn-podium podium-title="" podium-items="[
  { logo: engie, title: $IT_engie_NRJ_05_F3_Text$ (Energia PuntoFisso), subtitle: 26,70 €/mese, ..., highlighted: true },
  { logo: octopus, title: $IT_octopus_NRJ_01_F0_Text$ (Octopus Fissa 12M), subtitle: 26,90 €/mese, ... },
  { logo: illumia, title: Energia Lunga Luce, subtitle: 27,30 €/mese, ... }
]"></ppn-podium>
```

**Gravità**: 🔴🔴🔴 **massima**. Il campo `codice_intro` è il `codice_intro` WP, cioè la parte subito dopo l'H1 e prima del testo. È esattamente dove Google dà più peso tematico.

**Mismatch**: l'H1 della pagina dice "Le offerte luce di Aprile 2026" (generico) + l'intro text dice "confronti sia le offerte luce a prezzo fisso sia le offerte luce a prezzo variabile" (bilanciato), ma poi il **podium mostra solo fisso**. Già oggi la pagina sta mandando a Google un segnale contraddittorio.

Quando pubblicheremo la nuova `/offerte-luce-prezzo-fisso/`, questo podium diventa il **punto di cannibalizzazione più forte** perché:
1. È sopra la piega
2. Contiene 3 offerte fisso esatte come il podium della nuova pagina (stesso brand Engie + Octopus, stesse offerte)
3. Passa segnale "questa pagina è il top 3 fisso" a Google, che è proprio quello che vogliamo dica della nuova

## A.2 — Mapping blocchi del campo `codice_intro`

| # | Blocco | Keep / Kill / Replace | Note |
|---|---|---|---|
| 1 | `<ppn-intro>` (testo intro) | 🟡 **Modificare** | Rimuovere "offerte luce a prezzo fisso" in grassetto. Riformulare generico: *"Abbiamo analizzato il mercato libero per selezionare le **3 migliori offerte luce** di $italy_mese_anno$. In questa pagina confronti le principali tariffe luce del mercato libero italiano, con focus su prezzo energia, quota fissa e convenienza reale in bolletta."* |
| 2 | `<style>` pill buttons | ✅ Keep | CSS utility |
| 3 | Badge ARERA (div `Aggiornato con dati GME e ARERA`) | ✅ Keep | Segnale E-E-A-T |
| 4 | `<ppn-accordion>` "Come scegliamo le offerte migliori" | ✅ Keep | Metodologia — asset generico |
| 5 | **`<ppn-podium>` con 3 offerte fisso** | 🔴🔴🔴 **Kill/Replace** | Vedi A.3 — 3 opzioni |
| 6 | `<ppn-cta-block-double class="show-call-opened">` | ✅ Keep | CTA generiche |
| 7 | `<ppn-cta-block-double class="show-call-closed">` | ✅ Keep | CTA generiche |

## A.3 — Cosa sostituire al podium fisso del campo `codice_intro` (3 opzioni)

### Opzione A — **Podium misto fisso+variabile** (raccomandata, difesa massima generica)

Rimpiazzare i 3 item con un mix bilanciato:

```
ppn-podium items:
  1. Engie PuntoFisso (highlighted: true, subtitle: "Prezzo fisso 24 mesi") — 26,70 €/mese
  2. PowerX Plus (subtitle: "Prezzo variabile PUN+0,01") — 28,80 €/mese
  3. Octopus Fissa 12M (subtitle: "Prezzo fisso 12 mesi") — 26,90 €/mese
```

**Rationale**: 2 fisso + 1 variabile, ma con label esplicita "fisso" / "variabile" sotto il nome — segnala a Google che la pagina copre entrambe le tipologie. Il highlighted resta su Engie (brand magnet più forte per `offerte luce` generico).

**Impatto cannibalizzazione**: riduce di molto il segnale fisso del podium, ma non lo elimina del tutto (Engie Fisso è il highlighted). È il miglior compromesso tra "mantenere la vecchia pagina forte su `offerte luce`" e "non cannibalizzare la nuova".

### Opzione B — **Podium 100% variabile** (difesa estrema anti-cannibalizzazione)

```
ppn-podium items:
  1. PowerX Plus (highlighted: true) — 28,80 €/mese
  2. Octopus Flex Mono — 29,90 €/mese
  3. Engie VedoChiaro — 30,50 €/mese
```

**Rationale**: flip completo del top fold sul variabile. Rende la vecchia pagina chiaramente "la pagina del variabile/generico", e la nuova "la pagina del fisso".

**Svantaggio**: prezzo variabile ha stima mensile più alta (28,80 vs 26,70) — può abbassare il CTR visuale del podium, perché l'utente vede prezzi più alti. Possibile calo micro-conversioni sulla vecchia pagina.

### Opzione C — **Rimuovere interamente il podium dall'intro** e sostituire con intro educativa + link

```
Nessun <ppn-podium> nell'intro.
Al suo posto: un banner visivo con 2 box cliccabili:
  [Box 1] "Offerte luce a PREZZO FISSO" → /luce-gas/compara/offerte-luce-prezzo-fisso/
  [Box 2] "Offerte luce a PREZZO VARIABILE" → resta sulla stessa pagina, scroll a #top-3-variabili
```

**Rationale**: trasforma la pagina generica in un **hub di smistamento** tra fisso (nuova pagina) e variabile (questa pagina). Pulisce completamente l'intent.

**Svantaggio**: stravolgimento della UX attuale. Dovrebbe essere validato con il team design prima. Potenziale calo CTR se i box non sono visuali bene.

**Raccomandazione finale**: **Opzione A** (podium misto). È il minimo intervento che risolve il segnale contraddittorio e non stravolge la UX esistente.

## A.4 — Mapping blocchi del campo `codice_testo`

Dall'HTML incollato ho mappato la prima metà del testo (prezzo fisso) in modo completo. La seconda metà (variabile + generico + FAQ) è stata troncata dai 50k char ma dal fetch live so che c'è.

### Prima metà (prezzo fisso) — TUTTA DA RIMUOVERE

| # | HTML marker | Contenuto | Azione |
|---|---|---|---|
| T1 | `<h2 id="top-3-prezzo-fisso">Top 3 migliori offerte luce a prezzo fisso</h2>` | H2 principale sezione fisso | 🔴 Kill |
| T2 | `<style>` media query `.pro-contro-wrapper` | CSS utility | 🟡 Keep (riutilizzato dalla sezione variabile sotto) |
| T3 | `<h3 id="engie-puntofisso">🥇 Engie Energia PuntoFisso MONO 24 mesi</h3>` + paragrafo + `<div class="desktop-card">` + `<div class="mobile-card">` + span disclaimer | Card Engie Fisso completa (~450 parole) | 🔴 Kill |
| T4 | `<h3 id="octopus-fissa">🥈 Octopus Fissa 12M</h3>` + paragrafo + `<div class="desktop-card">` + `<div class="mobile-card">` + span disclaimer | Card Octopus Fissa completa (~450 parole) | 🔴 Kill |
| T5 | `<h3 id="illumia-energia-lunga">🥉 Illumia Energia Lunga Luce</h3>` + paragrafo + 2 card + span disclaimer | Card Illumia completa (~450 parole) | 🔴 Kill |
| T6 | `<div class="pro-contro-wrapper">` con `<table>` "Top 3 offerte luce a prezzo fisso di febbraio 2026" | Tabella pro/contro top 3 fisso (~200 parole) | 🔴 Kill |
| T7 | `<h2 id="altre-offerte-prezzo-fisso">Altre 10 migliori offerte luce a prezzo fisso da confrontare</h2>` | H2 secondaria sezione fisso | 🔴 Kill |
| T8 | Paragrafo `Oltre alla top 3, nel mercato libero luce sono presenti...` | Intro della tabella 10 offerte | 🔴 Kill |
| T9 | `<div class="table-container">` con `<table>` "Prezzi bloccati, bollette leggere: le tariffe fisse" (11 righe Alperia/Dolomiti×5/Estra/Sinergas/Edison/Power Fix/Mitica) | Tabella 11 offerte fisso con stime (~500 parole) | 🔴 Kill |
| T10 | `<span>` disclaimer "Per le stime..." | Disclaimer | 🔴 Kill (già ripetuto sotto) |

**Subtotale rimosso prima metà**: ~2.050 parole (T1 → T10) + tutti gli ID ancora `#top-3-prezzo-fisso`, `#engie-puntofisso`, `#octopus-fissa`, `#illumia-energia-lunga`, `#altre-offerte-prezzo-fisso`.

**⚠️ Nota sui link interni esistenti**: se altre pagine papernest.it linkano a queste ancore (es. `/offerte-luce/#altre-offerte-prezzo-fisso`), questi link diventeranno orfani. **Verifica prima di rimuovere** con un `site:papernest.it "#top-3-prezzo-fisso"` o grep su sitemap.

### Sostituto della prima metà (transition block + link alla nuova pagina)

Al posto del blocco prezzo fisso rimosso, inserire **un singolo blocco transition** prima della sezione prezzo variabile:

```html
<h2 id="offerte-luce-prezzo-fisso">Cerchi le offerte luce a prezzo fisso?</h2>

<p>Se vuoi proteggerti dalle oscillazioni del mercato all'ingrosso e avere una bolletta prevedibile, le <strong>offerte luce a prezzo bloccato</strong> sono la scelta giusta. Abbiamo preparato una guida dedicata con la classifica aggiornata ogni mese delle migliori tariffe fisso disponibili oggi, il confronto dettagliato dei prezzi €/kWh, la durata del blocco e i fornitori selezionati.</p>

<div style="text-align: center; margin: 30px 0;">
  <a href="https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/"
     style="display: inline-block; background-color: #5a52ff; color: #ffffff; padding: 14px 32px; border-radius: 8px; font-size: 16px; font-weight: 600; text-decoration: none; box-shadow: 0 2px 12px 1px rgba(127,131,152,0.20);">
    → Scopri le migliori offerte luce a prezzo fisso di $italy_mese_anno$
  </a>
</div>

<p>Se invece stai valutando le <strong>offerte a prezzo variabile</strong> — indicizzate al PUN del mercato all'ingrosso e potenzialmente più convenienti in fasi di discesa del prezzo energia — prosegui con la classifica qui sotto.</p>
```

**Parole sostituto**: ~130 parole. **Risparmio netto**: ~1.920 parole.

### Seconda metà (prezzo variabile + generico + FAQ) — TENERE TUTTO

Dall'HTML incollato vedo che la sezione variabile parte con `<h2 id="top-3-variabili">Top 3 migliori offerte luce a prezzo variabile</h2>`, stessa struttura della sezione fisso ma con offerte variabile (PowerX Plus, Octopus Flex Mono, Engie VedoChiaro). **Non toccare nulla da qui in poi** tranne il punto A.5.

## A.5 — Unica eccezione nella seconda metà: H3 "Prezzo Fisso" comparativo

Dal fetch live HTML ho rilevato un `<h3>Prezzo Fisso</h3>` dentro la sezione "Le offerte luce più convenienti nel mercato libero" (truncato dall'incolla). È un H3 puramente comparativo (2-3 righe).

**Azione**: **ridurre a 60-80 parole** ma tenere l'H3. Ri-orientare il contenuto verso: *"Le offerte a prezzo fisso bloccano il prezzo del kWh per 12-36 mesi, ideali per chi cerca protezione dai rincari. Per l'elenco aggiornato dei migliori prezzi fissi del momento, consulta la [guida dedicata alle offerte luce a prezzo fisso](/luce-gas/compara/offerte-luce-prezzo-fisso/)."*

La keyword `offerte luce a prezzo fisso` nell'anchor passa link equity alla nuova pagina. Niente elenchi, niente nomi fornitori specifici, niente prezzi.

## A.6 — Totale intervento sulla pagina esistente

| Area | Parole rimosse | Parole aggiunte | Delta |
|---|---:|---:|---:|
| `codice_intro` — ppn-intro text (grassetti "prezzo fisso") | ~10 | ~10 | 0 |
| `codice_intro` — ppn-podium (kill 3 items fisso → add mixed podium) | 0* | 0* | 0 |
| `codice_testo` — rimozione prima metà fisso (T1-T10) | ~2.050 | 0 | -2.050 |
| `codice_testo` — aggiunta transition block | 0 | ~130 | +130 |
| `codice_testo` — riduzione H3 comparativo | ~50 | ~70 | +20 |
| **TOTALE** | **~2.110** | **~210** | **−1.900** |

\* Il podium non conta nel word count (è un widget con dati strutturati, non body text).

**Word count post-intervento pagina**: ~2.571 − 1.900 = **~670 parole**

**⚠️ PROBLEMA**: 670 parole è **troppo poco** per competere su `offerte luce` (5.559 impr pos 9.97). Serve compensare con ~1.500-2.000 parole di contenuto originale su:

- Prezzo variabile / come funziona PUN dinamico (approfondimento)
- Mercato libero vs maggior tutela (contesto normativo)
- Come leggere la bolletta luce (voci di costo)
- Quando cambiare fornitore (scenari)
- Offerte per tipologia di consumatore (4 kW, 6 kW, seconda casa, business) — link interni ai sotto-segmenti esistenti
- FAQ generiche su "offerte luce" (5-7 domande diverse da quelle della pagina prezzo fisso)

**Obiettivo word count finale pagina esistente**: 2.500-3.000 parole (in linea con la versione attuale, ma ri-bilanciate 0% fisso / 70% variabile-generico / 30% educational).

## A.7 — Schema markup esistente

Non è nel blocco incollato (probabilmente vive fuori dai campi `codice_*` in un plugin SEO). **Non toccare** — è già ben fatto e usa `Organization` con lo stesso `@id` che la nuova pagina userà. Google collegherà automaticamente le due pagine allo stesso brand.

**Verifica post-intervento** (quando applicheremo): se il blocco `Organization` JSON-LD è inserito manualmente in un campo text WP o header WP, assicurarsi che continui a esistere identico sulla vecchia pagina dopo le modifiche.

## A.8 — Sequenza operativa finale (quando sarà il momento, NON ORA)

**Prerequisito**: nuova pagina `/offerte-luce-prezzo-fisso/` **già live** da almeno 4-6 settimane con monitoring GSC.

1. **Backup** del contenuto attuale dei campi `codice_intro` e `codice_testo` della pagina `/offerte-luce/` (salvare in `work/seo/pag-verticali-offerte/INPUT/backup_offerte-luce_{data}.html`)
2. **Verifica link interni** verso ancore che verranno rimosse (`#top-3-prezzo-fisso`, `#engie-puntofisso`, `#octopus-fissa`, `#illumia-energia-lunga`, `#altre-offerte-prezzo-fisso`) — grep su sitemap + su altre pagine compara
3. **Sostituire il `<ppn-podium>`** nel campo `codice_intro` con la versione mista (opzione A raccomandata)
4. **Sostituire il paragrafo `<ppn-intro>`** rimuovendo i grassetti "offerte luce a prezzo fisso" / "offerte luce a prezzo variabile"
5. **Rimuovere T1-T10** dal campo `codice_testo` (prima metà fisso)
6. **Inserire transition block** con H2 "Cerchi le offerte luce a prezzo fisso?" + bottone link alla nuova pagina
7. **Scrivere i ~1.500-2.000 parole compensative** sul generico/variabile/educational (questo è il lavoro editoriale più grosso — pianificabile come task separato)
8. **Ridurre H3 "Prezzo Fisso"** comparativo a 60-80 parole
9. **Deploy** in staging, preview, verifica word count finale ≥ 2.500
10. **Pubblicazione** + invio sitemap aggiornata + "Request indexing" per la pagina su GSC
11. **Monitor GSC 2 settimane** post-intervento: verificare che la vecchia non crolli su `offerte luce` generico

**Rollback plan**: se la vecchia pagina perde > 30% di impr su `offerte luce` dopo 2 settimane, ripristinare dal backup (step 1).

## A.9 — Ancor più critico: cosa NON fare in nessun caso

- ❌ NON aggiornare il title `<title>` della vecchia pagina per rimuovere "Aprile 2026" — è già generico ottimo
- ❌ NON modificare l'H1 "Le offerte luce di Aprile 2026: le migliori tariffe per l'energia di oggi"
- ❌ NON rimuovere la meta description
- ❌ NON modificare lo schema markup Organization
- ❌ NON toccare le sezioni prezzo variabile, PUN educational, "Come confrontare", "Mercato libero"
- ❌ NON rimuovere i blocchi CTA (`ppn-cta-block-double`)
- ❌ NON rimuovere il badge ARERA
- ❌ NON eliminare l'accordion metodologia
- ❌ NON rimuovere il disclaimer "consumo medio famiglia 4 persone 270 kWh"
- ❌ NON cambiare l'URL della pagina esistente (resta `/offerte-luce/`)
- ❌ NON fare nessuna di queste modifiche **prima** che la nuova pagina sia live da 4-6 settimane con monitor GSC pulito

---

*Appendix aggiunta 2026-04-15 dopo incolla HTML WP esatto. Contiene mapping preciso dei blocchi `codice_intro` + `codice_testo` della pagina esistente + scoperta critica del podium intro 100% fisso. Nessuna modifica ancora applicata.*

