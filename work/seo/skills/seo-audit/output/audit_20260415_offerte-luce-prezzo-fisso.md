# Audit SEO — pagina verticale offerte luce (papernest)

**Target query primaria**: `offerte luce prezzo fisso` (vol 2.300 IT, KD 11)
**Pagina target**: `work/seo/pag-verticali-offerte/offerte-vert/pages/luce_testo.html` + `components/01_intro.html`
**URL pubblico**: `https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/` (**nuovo URL**, confermato 2026-04-15)
**Status**: non live
**Data audit**: 2026-04-15
**Snapshot SERP**: 2026-04-10 (Ahrefs) + 2026-04-15 (fetch live)

---

## TL;DR (leggi prima questo)

1. **La pagina è drammaticamente sottodimensionata** per il SERP in cui deve competere: **939 parole vs median competitor ~4.000**. Senza massa critica di contenuto, no top 5 possibile.
2. **Il target keyword dichiarato è corretto ma non è il massimo**: `offerte luce prezzo fisso` (2.300 vol, KD 11) è il miglior rapporto vol/difficulty, ma **il cluster vero vale 13.290 vol/mese** e il 50%+ è su "luce **e gas**". Decisione D2: la pagina dovrebbe essere costruita come **template dual-commodity**, replicabile 1:1 su `offerte-luce-gas/` (cluster da 4.800 vol extra).
3. **Papernest è già in pagina 1** per la target kw (pos 9.72, GSC) e per `offerte luce` (pos 9.97, 5.559 impr). **Quick win grosso**: con l'ottimizzazione giusta, 5-10 posizioni in più valgono realisticamente +5-15x click mensili su queste sole due query.
4. **Il template vincente da battere è luce-gas.it (Selectra)**, non Enel: DR simile, architettura comparator, schema completo, freshness mensile. Enel ed Eni Plenitude rankano per brand, non per struttura — non replicare.
5. **Il moat difensivo di papernest è unico nel SERP**: sentiment reale Reddit/YouTube (blocchi 06-07). Nessun competitor lo ha. Va mostrato prominentemente, non nascosto a metà pagina.
6. **Gap critici da chiudere prima del go-live**: (a) blocco 04 placeholder "TO PASTE", (b) blocco 08 placeholder "TO PASTE", (c) blocco 09 fornitori non scritto, (d) blocco 10 FAQ non scritto, (e) nessun H1 visibile in `01_intro.html`, (f) schema markup assente.

---

## 1. Decisioni strategiche da prendere (gate umano)

### D1 — URL target della pagina nuova

**Decisione presa 2026-04-15**: la pagina nuova va su URL **`/luce-gas/compara/offerte-luce-prezzo-fisso/`** — **URL nuovo**, non sostituisce in-place l'esistente.

**Contesto**: GSC mostra che la pagina esistente `https://www.papernest.it/luce-gas/compara/offerte-luce/` ha **17.371 impressions/mese, pos 13.51, 74 click** — ma ha un target keyword **diverso e più generico** (`offerte luce`, non `offerte luce prezzo fisso`). Il nuovo URL targeterà il modificatore "prezzo fisso" in modo specifico, lasciando la pagina generica al suo posto.

**Implicazioni di questa scelta** (differenti da una sostituzione in-place):

1. **Nessun redirect 301 necessario**: le due pagine coesistono su URL diversi e targettano query diverse (`offerte luce` vs `offerte luce prezzo fisso`).
2. **Rischio cannibalizzazione**: entrambe le pagine possono entrare nel ranking per `offerte luce prezzo fisso`. Mitigazione: differenziare esplicitamente gli H1 e il focus (vedi punto 3).
3. **Differenziazione editoriale obbligatoria**:
   - **Vecchia pagina** `/offerte-luce/` → H1 generico "Migliori offerte luce di {mese} {anno}", focus ampio su tutte le tipologie (fisso + variabile + bioraria + ecc.)
   - **Nuova pagina** `/offerte-luce-prezzo-fisso/` → H1 specifico "Migliori offerte luce a prezzo fisso di {mese} {anno}", focus esclusivo sul prezzo bloccato
   - Se la vecchia pagina attualmente parla di "prezzo fisso" nel body, **rimuovere/ridurre quella sezione** e linkare alla nuova
4. **Internal linking**: la vecchia pagina deve linkare **alla nuova** con anchor "Scopri le migliori offerte luce a prezzo fisso" → passa link equity + segnala a Google la specializzazione della nuova
5. **Canonical clean**: ogni pagina deve avere `rel="canonical"` che punta a se stessa (niente canonical incrociato)
6. **Sitemap**: la nuova URL va aggiunta alla `sitemap.xml` al momento del go-live per accelerare l'indicizzazione

**Strategia di transizione traffico**:
- Settimana 1-2 dopo go-live: la nuova pagina è in fase di indicizzazione/assessment, la vecchia continua a catturare il traffico "prezzo fisso" esistente
- Settimana 3-6: Google inizia a differenziare il target delle due pagine; monitorare GSC per vedere lo shift delle impressions su "offerte luce prezzo fisso" dalla vecchia alla nuova
- Settimana 6+: consolidamento; se la nuova supera la vecchia su "prezzo fisso", ridurre ulteriormente la sezione prezzo fisso nella vecchia per evitare residua cannibalizzazione

**Opzioni di D1 originariamente considerate** (ora superate dalla decisione):
- ~~**(a) Sostituzione in-place** sullo stesso URL `/offerte-luce/`~~ — non scelta. Era l'opzione safer ma avrebbe snaturato la pagina esistente generica.
- ~~**(b) URL nuovo con redirect 301 dal vecchio**~~ — non scelta. Avrebbe cancellato l'esistente.
- **(c) URL nuovo in coesistenza, con differenziazione editoriale esplicita** → **scelta**. È la più ambiziosa ma permette di targettare due query sibling senza perdere niente.

### D2 — Target kw primaria: solo "luce" o "luce e gas" dual?

**Contesto**: il cluster matching-terms mostra che la head term è `offerte luce e gas prezzo fisso` (**4.800 vol**, KD 30), più del doppio della kw target dichiarata. GSC conferma: papernest ranka pos 14.21 su `offerte luce e gas prezzo fisso` (1.278 impr) — già sulla soglia di pagina 2.

**Opzioni**:

- **(a) Monolitico "luce"** — H1: *Migliori offerte luce a prezzo fisso di {mese} {anno}*. Target 2.300 vol. Safer per KD 11, ma lascia 4.800 vol sul tavolo.
- **(b) Dual "luce e gas"** — H1: *Migliori offerte luce e gas a prezzo fisso di {mese} {anno}*. Target 4.800 vol principale + 2.300 vol secondario. Più ambizioso (KD 30), ma il template offerte-vert è replicabile quindi si può comunque spin-offare `/offerte-luce-gas/` dopo.
- **(c) Pattern replicabile (consigliato)** — La pagina `/offerte-luce/` resta monolitica su "luce" (target 2.300 vol), ma il template è progettato per essere **clonato 1:1** su `/offerte-luce-gas/` cambiando solo il JSON dati. Il blocco 09 fornitori + blocco 10 FAQ della versione luce-gas copre il cluster luce+gas. **Nessun volume lasciato sul tavolo**, massima pulizia di intent, zero cannibalizzazione perché i due URL targettano query diverse.

**Raccomandazione**: **(c)**. È coerente con la filosofia "5 pagine da 1 template" già documentata in `offerte-vert/CLAUDE.md`, e con il workflow già esistente (5 JSON in `data/`).

**Decisione Alessandro**: ______

### D3 — Schema markup strategy

**Contesto**: Enel ha Product × N + AggregateRating (14.669 reviews). luce-gas.it ha Article + Organization + Product × N + FAQPage + AggregateRating. Papernest **non ha schema markup visibile** né nel file locale né nei competitor profile per dominio.

**Opzioni**:

- **(a) Minimal**: solo `FAQPage` sul blocco 10 — quick win, abilita rich snippet FAQ
- **(b) Standard comparator**: `Article` + `FAQPage` + `Product` per le card del podio — completo
- **(c) Full stack**: aggiungi anche `AggregateRating` ma **basata sul sentiment Reddit/YouTube aggregato** (non Trustpilot, già escluso) — moat originale

**Raccomandazione**: **(b)** come primo step → **(c)** come secondo step se vogliamo differenziarci.

**Decisione Alessandro**: ______

---

## 2. Verdetto intent SERP

**SERP mista commerciale-informativa** (non pura, non transactional):

- 1 AI Overview (informational synthesis)
- 5 brand provider pages (transactional)
- 2 comparator (commercial investigation)
- 1 istituzionale ARERA (informational regulation)

**Implicazione**: la pagina papernest deve essere **layered a 3 livelli**:

| Livello | Dove | Intent servito | Segnale SEO |
|---|---|---|---|
| 1. Commerciale top fold | blocco 01 intro + podio 3 + CTA | "voglio attivare subito" (transactional) | rich snippet Product + AggregateRating |
| 2. Educativo mid page | blocchi 04, 05 + nuove sottosezioni PUN/kWh | "voglio capire prima di scegliere" (informational) | cattura AI Overview citation + autorità topical |
| 3. Trust bottom | blocchi 06, 07 sentiment + 08 orari + 09 fornitori + 10 FAQ | "voglio verificare + scoprire opzioni" (research) | FAQPage schema + entity coverage |

**Non replicare il modello Enel/Eni** (brand incumbent con DR ≥65 che rankano con 1.200-7.000 parole anche senza comparazione). **Replicare luce-gas.it** (DR 69, 4.241 parole, architettura comparator).

---

## 3. H1 / Title / Meta description proposti

Valido sia per opzione D2-(a) sia D2-(c). Cambia solo la parola "luce" → "luce e gas" per la variante.

### H1 (visible in page)
> **Migliori offerte luce a prezzo fisso di {mese} {anno}**

**Rationale**:
- "Migliori" → GSC conferma pos 8.8 su `migliori offerte luce` (3.075 impr, kw già catchata)
- "offerte luce a prezzo fisso" → match esatto target kw
- "di {mese} {anno}" → pattern luce-gas.it vincente (freshness mensile)
- No "confronta" → già coperto da CTA tabella e ha volume basso come keyword

### Title SEO (55-60 char)
> **Offerte luce prezzo fisso {mese} {anno}: le migliori | papernest**

~58 char, keyword esatta front-load, freshness, brand in coda.

### Meta description (150-160 char)
> **Confronta le offerte luce a prezzo fisso di {mese} {anno} aggiornate con dati ARERA e PUN. Risparmia fino a {X}€ l'anno con il nostro comparatore gratuito.**

- Claim numerico (X€ risparmio) per alzare CTR
- "aggiornate con dati ARERA e PUN" → autorità istituzionale
- "gratuito" → obiezione economica
- **Nota**: il claim numerico va popolato dinamicamente (es. dallo storico risparmio medio dalle pratiche gestite). Se non disponibile, usa "decine di €/mese" o omit.

---

## 4. Heading tree proposto — mapping blocchi + keyword

Struttura ottimizzata per passare da 7 H2 effettivi a **~15-20 H2 strategici** (target median competitor), con H3 multipli per espandere long-tail e entity coverage.

### Blocco 01 — `01_intro.html` (`codice_intro` WP)

```
H1: Migliori offerte luce a prezzo fisso di {mese} {anno}
    [ppn-intro copy — 80-120 parole, include entità: PUN, ARERA, fine mercato tutelato]
    [Badge ARERA — già presente]
    [ppn-podium con 3 offerte — già presente]
H2: Come scegliamo le offerte migliori per te                  ← già nel ppn-accordion, ma serve visibile come H2
    [ppn-accordion — già presente]
    [ppn-cta-block-double show-call-opened — già presente]
    [ppn-cta-block-double show-call-closed — già presente]
```

**Fix**:
- **Aggiungere H1 visibile nel markup** (non solo Post Title WP). Oggi `01_intro.html` non ha né H1 né H2 strutturali, solo H3/H4 interni alle card podio.
- Il testo interno dell'accordion deve avere H3 per le singole voci (es. "Il prezzo è chiaro e aggiornato", "Il fornitore è trasparente", ecc.) → abilita featured snippet potenziale.

**Keyword catturate**: `offerte luce prezzo fisso`, `migliori offerte luce prezzo fisso`, `prezzo fisso luce`, `confronto offerte luce`.

### Blocco 03 — `03_tabella-offerte.html` (`codice_testo` WP)

```
H2: Tutte le offerte luce a prezzo fisso di {mese} {anno}
    [Tabella comparativa: Fornitore | Nome offerta | Prezzo €/kWh | Quota fissa €/mese | Spesa annua stimata | CTA]
    H3: Come leggere la tabella delle offerte
        [Copy 60-80 parole spiegando colonne e unità di misura]
```

**Fix**:
- Cambiare l'H2 attuale da "Le migliori offerte luce a prezzo fisso **di oggi**" → "di {mese} {anno}" per allineare freshness con il pattern vincente.
- Aggiungere H3 "Come leggere la tabella" → piccolo blocco educational che fa da ponte verso l'entity coverage (kWh, quota fissa).
- La tabella deve citare PUN/ARERA in nota sotto o nell'intro della sezione.

**Keyword catturate**: `confronta offerte luce prezzo fisso`, `offerte luce prezzo €/kWh`, `tabella offerte luce`.

### Blocco 04 — `04_card-cluster.html` — **PLACEHOLDER "TO PASTE", DA SCRIVERE**

```
H2: A chi sono rivolte le offerte luce a prezzo fisso
    H3: Per chi vuole protezione dai rincari
        [Card: 3 offerte consigliate per questo profilo]
    H3: Per la seconda casa                                   ← GSC: 1060 impr/mese
        [Card: 3 offerte con potenza ridotta / attivazione facile]
    H3: Per partita IVA e piccole attività                    ← cluster 200 vol + GSC 1025 impr
        [Card: 3 offerte business con flat fisso]
    H3: Per chi ha fotovoltaico
        [Card: 3 offerte compatibili con immissione in rete]
    H3: Per consumi alti (oltre 3.500 kWh/anno)
        [Card: 3 offerte con scaglioni favorevoli]
    H3: Per consumi bassi (sotto 1.800 kWh/anno)
        [Card: 3 offerte con quota fissa ridotta]
```

**Rationale**: le 6 card del template 3×2 diventano **6 cluster di profili utente**, ciascuno con una micro-tabella da 3 offerte. Questo:
- Cattura segmenti dal cluster (partita IVA, seconda casa, casa)
- Fornisce internal linking naturale verso pagine esistenti (`/compara/offerte-luce/biorarie/`, `/business/`, `/bolletta/seconda-casa/`)
- Serve l'intent "è giusto per me?" che nessun competitor copre in modo strutturato

**Keyword catturate**: `offerte luce partita iva prezzo fisso` (200 vol), `offerte luce seconda casa`, `offerte luce casa prezzo fisso` (150 vol), `offerte luce business prezzo fisso` (150 vol).

### Blocco 05 — `05_h2-fisso-variabile.html` (`codice_testo` WP)

```
H2: Prezzo fisso o variabile: quale conviene oggi per la luce?
    H3: Cos'è il prezzo fisso per la luce
        [Definizione 60-80 parole + esempio numerico]
    H3: Cos'è il prezzo variabile (o indicizzato PUN)          ← coverage PUN
        [Definizione 60-80 parole + cosa è il PUN, GME, ARERA]
    H3: Come si calcola il prezzo fisso
        [Formula sintetica + voci bolletta]
    H3: Quando conviene il prezzo fisso
        [3-4 scenari concreti]
    H3: Quando conviene il prezzo variabile
        [3-4 scenari concreti]
    H3: Prezzo fisso vs variabile: come è andata negli ultimi 12 mesi
        [Blocco data-driven storico — già presente come "com'è andata"]
```

**Fix**:
- L'attuale H2 è ok. Ma l'unico H3 "com'è andata" va espanso in **6 H3** per coprire entity + intent educativo.
- Questa sezione è dove la pagina **compete con Portale ARERA pos 6 e con AI Overview pos 1**. Deve essere ricca e autorevole.

**Keyword catturate**: `prezzo fisso luce`, `prezzo variabile luce`, `PUN luce`, `indice PUN`, `fisso o variabile luce quale conviene`.

### Blocco 06 — `06_sentiment.html` (`codice_testo` WP)

```
H2: Cosa pensano davvero gli utenti del prezzo fisso
    [Blocco sentiment analysis da Reddit/YouTube — già presente]
    H3: I temi più discussi negli ultimi 12 mesi
    H3: I pro e i contro secondo chi l'ha provato
```

**Fix**: l'H2 attuale "Cosa pensano gli utenti del prezzo fisso" è ok, giusto aggiungere "davvero" per differenziare da testimonials finti. 2 H3 per strutturare la sezione.

**Rationale**: questo è il **moat difensivo di papernest** — nessun competitor ha sentiment reale da Reddit/YouTube. Valorizzarlo visivamente (posizione mid-page, non bottom).

### Blocco 07 — `07_commenti-social.html` (`codice_testo` WP)

```
H2: Commenti reali su offerte e fornitori luce
    [Scrolling commenti YouTube/Reddit — già presente]
```

**Nota memory**: NO Trustpilot (come da feedback memory). Solo Reddit/YouTube/Facebook/X.

**Fix**: l'attuale H2 "Le testimonianze degli utenti" va cambiato in "Commenti reali..." per differenziare chiaramente da "testimonianze" (che suonano finte).

### Blocco 08 — `08_h2-orari.html` — **PLACEHOLDER "TO PASTE", DA SCRIVERE**

```
H2: Offerte luce monorarie, biorarie e multiorarie
    H3: Cos'è una tariffa monoraria                ← GSC: 828 impr `offerte luce bioraria`
        [Definizione + quando conviene]
    H3: Cos'è una tariffa bioraria
        [F1 / F23 fasce orarie, quando conviene]
    H3: Cos'è una tariffa multioraria (F1/F2/F3)
        [Fasce complete, quando conviene]
    H3: Come capire quale fascia di orario conviene a te
        [Mini decision tree]
    H3: Offerte consigliate per 6 kW di potenza    ← GSC: 595 impr `offerte luce 6 kw`
        [Link interno a /compara/offerte-luce/biorarie/]
```

**Keyword catturate**: `offerte luce bioraria`, `offerte luce monoraria`, `tariffa bioraria luce`, `offerte luce 6 kw`.

### Blocco 09 — `09_card-fornitori.html` — **DA SCRIVERE** (usa `../../generali/provider-carousel/`)

```
H2: Confronta le offerte luce dei principali fornitori
    [Carousel loghi fornitori — linkato da provider-carousel shared]
    H3: Offerte luce Enel Energia a prezzo fisso           ← branded 350 vol
        [Mini card con link a /fornitori-energia-elettrica/enel/offerte/]
    H3: Offerte luce Eni Plenitude a prezzo fisso          ← branded 250 vol
        [Mini card con link a /fornitori-energia-elettrica/eni-plenitude/offerte/]
    H3: Offerte luce Edison a prezzo fisso                 ← branded 100 vol
    H3: Offerte luce Iren a prezzo fisso                   ← branded 250 vol
    H3: Offerte luce Hera a prezzo fisso                   ← branded 150 vol
    H3: Offerte luce Engie a prezzo fisso                  ← branded 200 vol
    H3: Offerte luce Acea a prezzo fisso                   ← GSC 3456 impr
    H3: Offerte luce Octopus Energy a prezzo fisso         ← GSC 3456 impr su /octopus-energy/
    H3: Offerte luce Sorgenia a prezzo fisso
    H3: Offerte luce A2A Energia a prezzo fisso
    H3: Offerte luce Poste Energia a prezzo fisso          ← GSC 3402 impr
    H3: Offerte luce E.ON a prezzo fisso
```

**Rationale**: 12 H3 branded → cattura il cluster branded (~2.000 vol) + fa link building interno verso le pagine fornitori esistenti (molte già in top 10 GSC). **Questo blocco è il più sottovalutato** nell'attuale bozza: il template dice "scrolling card fornitori" ma senza H3 strutturati per fornitore si perde il 90% del valore SEO.

**Keyword catturate**: `offerte enel luce e gas prezzo fisso` (350 vol), `offerte luce e gas prezzo fisso eni plenitude` (250), `offerte iren luce e gas prezzo fisso` (250), `offerte engie luce e gas prezzo fisso` (200), `offerte luce e gas hera prezzo fisso` (150), `offerte luce e gas prezzo fisso enel energia` (150), `offerte luce e gas prezzo fisso edison` (100), + altre non coperte dal CSV ma implicite.

**Internal linking enabled**: Octopus (3.456 impr), Acea (1.289+3.456 impr), Poste (3.402 impr), Plenitude (11.143 impr) → tutte pagine papernest esistenti da linkare.

### Blocco 10 — `10_faq.html` — **DA SCRIVERE**

```
H2: Domande frequenti sulle offerte luce a prezzo fisso
    H3: Cosa significa "offerta luce a prezzo fisso"?
    H3: Per quanto tempo è garantito il prezzo fisso?
    H3: Cosa succede alla scadenza del prezzo fisso?
    H3: Posso passare da variabile a fisso senza penali?
    H3: Qual è la differenza tra prezzo fisso e PUN?
    H3: Il prezzo fisso conviene davvero nel {anno}?
    H3: Come si confrontano le offerte luce a prezzo fisso?
    H3: Quanto costa in media 1 kWh a prezzo fisso oggi?
    H3: Quali sono le offerte luce a prezzo fisso più convenienti di {mese}?
    H3: C'è penale per uscire anticipatamente dal contratto fisso?
    H3: Come cambiare fornitore per attivare un'offerta a prezzo fisso?
    H3: Cosa succede in bolletta con il prezzo fisso quando il PUN sale?
```

**Rationale**:
- 12 FAQ → abilita FAQPage schema (D3 raccomandazione)
- Ogni FAQ risponde a una long-tail del cluster (121 kw totali, molte <100 vol)
- L'FAQ con schema markup è **l'asset con migliore ROI SEO** in questo SERP — competitor like luce-gas.it lo sfrutta

**Keyword catturate**: long-tail del cluster (volumi <100 ma cumulativamente ~1.000 vol).

---

## 5. Gap matrix — competitor × feature → papernest status

| Feature | Segugio | Enel | Eni P. | luce-gas | ARERA | Papernest as-is | Papernest target |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Podio / card top offerte | ? | ✓ | ✓ | ✓ | — | ✓ (3 card) | ✓ (3 card) |
| Tabella comparativa | ? | — | — | ✓ | — | ✓ (H2 presente) | ✓ (enriched) |
| Sezione "fisso vs variabile" | ? | ~ | ~ | ✓ | ✓ | ~ (1 H3) | ✓ (6 H3) |
| Spiegazione PUN/kWh/ARERA | ? | — | ✓ | ✓ | ~ | — | ✓ |
| Segmentazione utenti (card cluster) | ? | — | — | — | — | — (placeholder) | ✓ (6 H3) |
| Sezione orari mono/bio/multi | ? | — | ~ | — | — | — (placeholder) | ✓ (5 H3) |
| Blocco fornitori con H3 branded | ? | — | — | ✓ | — | — | ✓ (12 H3) |
| FAQ con schema | ? | — | ~ | ✓ | ✓ | — | ✓ (12 Q) |
| Social proof (sentiment reale) | ? | ✓ (rating) | — | ✓ (Trustpilot) | — | **✓ (Reddit/YT — unique!)** | **✓ (moat)** |
| Schema markup Product + AggregateRating | ? | ✓ | — | ✓ | — | — | ✓ |
| Schema FAQPage | ? | — | — | ✓ | ✓ | — | ✓ |
| Freshness mensile nel title/H1 | ? | — | — | ✓ | — | — | ✓ |
| Internal linking a sotto-segmenti | ? | — | ✓ | — | — | — | ✓ |
| Word count ≥ 4.000 | ? | ~(1.500) | ✓ (7K) | ✓ (4.2K) | — (400) | — (939) | ✓ (≥4.000) |

**Legenda**: ✓ = presente, ~ = parziale, — = assente, ? = non rilevabile (Segugio 403).

**Lettura**: papernest as-is ha 2/14 feature su 14 (podio + sentiment moat). Target: 14/14. Gap da chiudere: 12.

---

## 6. Piano azioni prioritarizzate

### P0 — Bloccanti per go-live (entro pre-pubblicazione)

| # | COSA | DOVE | PERCHÉ |
|---|---|---|---|
| P0.1 | Decidere D1 (URL target), D2 (target kw), D3 (schema) | — | Prerequisito strutturale per tutto il resto |
| P0.2 | Aggiungere H1 visibile nel markup di `01_intro.html` | `components/01_intro.html` | Oggi non c'è H1 strutturato, solo Post Title WP. Google vuole H1 nel DOM. |
| P0.3 | Scrivere blocco 04 (6 card cluster) con H2 + 6 H3 | `components/04_card-cluster.html` | Placeholder "TO PASTE" attuale. Cattura segmenti partita IVA, seconda casa, consumi. |
| P0.4 | Scrivere blocco 08 (orari mono/bio/multi) con H2 + 5 H3 | `components/08_h2-orari.html` | Placeholder "TO PASTE" attuale. Cattura 828+595 impr GSC. |
| P0.5 | Scrivere blocco 09 (fornitori) con H2 + 12 H3 branded | `components/09_card-fornitori.html` | Non presente. Cattura 2.000 vol branded + 15k impr GSC internal linking. |
| P0.6 | Scrivere blocco 10 (FAQ) con H2 + 12 H3 + FAQPage schema | `components/10_faq.html` | Non presente. È l'asset con migliore ROI schema markup. |
| P0.7 | Espandere blocco 05 (fisso vs variabile) da 1 H3 a 6 H3 con PUN/kWh/ARERA | `components/05_h2-fisso-variabile.html` | Compete con Portale ARERA pos 6 + AI Overview pos 1. Richiede massa critica. |
| P0.8 | Raggiungere word count ≥ 4.000 sulla pagina completa | tutti i blocchi | Target median competitor. As-is 939. Gap: +3.000 parole minimo. |
| P0.9 | Aggiornare H1/title/meta con pattern "Migliori... di {mese} {anno}" | `01_intro.html` + WP meta | Freshness è il pattern vincente (luce-gas.it) — asset gratuito. |

### P1 — Alto impatto, non bloccanti

| # | COSA | DOVE | PERCHÉ |
|---|---|---|---|
| P1.1 | Aggiungere schema `Article` + `Product` × N + `FAQPage` | template WP | Rich snippet in SERP → +CTR |
| P1.2 | Internal linking da blocco 09 verso `/fornitori-energia-elettrica/{brand}/offerte/` (12 link) | blocco 09 | Link equity hub → pagine già in top 10 |
| P1.3 | Internal linking da blocco 04 verso `/biorarie/`, `/business/`, `/bolletta/seconda-casa/`, `/mercato-libero/` | blocco 04 card cluster | Topical cluster consolidation |
| P1.4 | Citation ARERA + PUN + GME in blocco 01 intro copy + blocco 05 | blocchi 01, 05 | Entity SEO + E-E-A-T |
| P1.5 | Migrare H2 blocco 07 da "Le testimonianze degli utenti" a "Commenti reali da Reddit e YouTube" | `components/07_commenti-social.html` | Rafforza il moat + chiarisce differenza da testimonials finti |
| P1.6 | Abilitare ancore ID su ogni H2 del blocco 09 (tipo `#enel`, `#eni-plenitude`) | blocco 09 | Sitelinks Google come luce-gas.it pos 9 |

### P2 — Miglioramenti successivi (post go-live)

| # | COSA | DOVE | PERCHÉ |
|---|---|---|---|
| P2.1 | Aggiungere `AggregateRating` schema basato su sentiment Reddit/YouTube aggregato | FAQPage schema | Differenziazione vs Trustpilot-based rating competitor |
| P2.2 | Sviluppare un "papernest Score" proprietario per le offerte (tipo Selectra Score) | podio + tabella | Asset proprietario di comparazione, genera backlink |
| P2.3 | Aggiornamento mensile automatico (mese/anno, PUN stimato, classifica) | build system | Freshness signal continuo |
| P2.4 | Replicare template su `/offerte-luce-gas/` con stessi 10 blocchi | nuovo URL | Cattura 4.800 vol head term cluster |

---

## 7. Quick wins da GSC (oltre il target primario)

| Query GSC | Impr | Pos attuale | Azione | Quick win |
|---|---:|---:|---|---|
| `offerte luce` | 5.559 | 9.97 | Ottimizzare title/meta del blocco 01 con "offerte luce" non solo "prezzo fisso" | Top 5 possibile → +CTR |
| `offerte luce e gas` | 4.792 | 12.05 | Serve pagina `/offerte-luce-gas/` (P2.4) | +300-500 click/mese |
| `migliori offerte luce` | 3.075 | 8.80 | "Migliori" nell'H1 (già raccomandato in H1 proposto) | Top 5 possibile |
| `offerte luce casa` | 1.828 | 15.54 | Blocco 04 card "casa" cattura | Top 10 possibile |
| `offerte luce e gas prezzo fisso` | 1.278 | 14.21 | Serve D2 opzione (c) — pagina replicata luce+gas | Top 10 con nuova pagina |
| `offerte luce bioraria` | 828 | n/a | Blocco 08 P0.4 + link a `/biorarie/` | Cattura via hub |
| `offerte luce seconda casa` | 1.060 | 10.33 | Blocco 04 card "seconda casa" + link | Top 5 |
| `offerte luce partita iva prezzo fisso` | 537 | 2.26 | Già top 3 — assicurare che blocco 04 non cannibalizzi | **PROTEZIONE rank** |

**Nota**: quest'ultimo è interessante — papernest **è già pos 2.26** su `offerte luce partita iva prezzo fisso`, con pagina verosimilmente `/luce-gas/business/`. Il blocco 04 card con H3 "Per partita IVA" deve **linkare** a quella pagina, non competere. Protezione rank > nuova cattura.

---

## 8. Checklist pre-publishing (binary — sì/no)

Quando Alessandro dice "pronto per go-live", la pagina deve superare ogni riga. Binary, nessun review aperto.

- [ ] H1 visibile nel DOM (non solo Post Title WP)
- [ ] H1 contiene "migliori" + "offerte luce" + "prezzo fisso" + "{mese} {anno}"
- [ ] Word count pagina completa ≥ 4.000
- [ ] ≥ 15 H2 totali su tutta la pagina (intro + testo)
- [ ] Blocco 04 card cluster scritto (no placeholder "TO PASTE")
- [ ] Blocco 08 orari scritto (no placeholder "TO PASTE")
- [ ] Blocco 09 fornitori con ≥ 12 H3 branded
- [ ] Blocco 10 FAQ con ≥ 10 H3 + FAQPage schema markup
- [ ] Blocco 05 espanso con ≥ 5 H3 (cos'è fisso, cos'è variabile, PUN, quando conviene fisso, quando conviene variabile)
- [ ] Badge ARERA con data aggiornata visibile
- [ ] Podio 3 offerte con dati <30 giorni di freschezza
- [ ] Internal linking ≥ 12 link verso pagine papernest esistenti (fornitori + sotto-segmenti)
- [ ] Schema `Article` + `FAQPage` + `Product × N` presenti (da Search Console inspector post-publish)
- [ ] Meta description ≤ 160 char con claim numerico o "aggiornate con dati ARERA"
- [ ] Title SEO ≤ 60 char con freshness
- [ ] Sentiment blocchi 06-07 senza mention "Trustpilot" (solo Reddit/YouTube/Facebook/X)
- [ ] Lighthouse / CWV: nessun regresso > 10% vs baseline (test in preview)
- [ ] Nessun inline style > 500 char (regola design system)

---

## 9. Replicabilità su gas / fibra / mobile / acqua

Il template offerte-vert è pensato per 5 commodity. Questo audit è valido solo per **luce**, ma ha prodotto un **pattern replicabile** su altre 4 con minimi aggiustamenti:

| Commodity | Adattamenti specifici |
|---|---|
| **Gas** | Sostituire PUN → PSV (Punto di Scambio Virtuale), kWh → Smc/Gj, fasce orarie irrilevanti (blocco 08 diventa "Gas a condizioni tecniche diverse": m³, classi cottura, ecc.) |
| **Fibra/Internet** | Blocco 05 "fisso vs variabile" diventa "FTTH vs FTTC vs FWA", blocco 08 orari diventa "velocità e latenza", blocco 09 fornitori cambia lista |
| **Mobile** | Blocco 05 diventa "GB inclusi vs a consumo", blocco 08 diventa "5G / 4G / copertura", blocco 10 FAQ diverso |
| **Acqua** | Meno rilevante in chiave commerciale (monopolio geografico), blocco 05 ricade su classi ATO, PUN/ARERA sostituiti da normative locali |

**Azione suggerita**: una volta completata la pagina luce e validata in GSC per 4-8 settimane, ri-lanciare `seo-audit` su "offerte gas prezzo fisso" e confermare/aggiustare il pattern. **Non replicare alla cieca** — ogni commodity ha SERP dinamiche diverse.

---

## 10. Sorgenti e dati (traceability)

- **Ahrefs matching terms**: `INPUT/google_it_offerte-luce-prezzo_matching-terms_2026-04-15_12-47-47.csv` (121 kw)
- **Ahrefs SERP overview**: `INPUT/google_it_offerte-luce-prezzo-f_serp-overview_2026-04-15_12-39-45.csv` (61 rows, snapshot 2026-04-10)
- **GSC papernest.it**: `INPUT/https___www.papernest.it_-Performance-on-Search-2026-04-15/` (510 queries, 470 pages)
- **Page locale analizzata**: `work/seo/pag-verticali-offerte/offerte-vert/pages/luce_testo.html` + `components/01_intro.html`
- **Competitor analizzati via WebFetch live**:
  - Enel https://www.enel.it/it-it/offerte-luce (fetched 2026-04-15)
  - Eni Plenitude https://eniplenitude.com/offerta/casa/gas-e-luce/offerte-energia-elettrica (fetched 2026-04-15)
  - luce-gas.it https://luce-gas.it/confronto/offerte-luce (fetched 2026-04-15)
  - Portale ARERA https://www.ilportaleofferte.it/portaleOfferte/it/prezzo_fisso_prezzo_variabile.page (fetched 2026-04-15)
- **Competitor NON analizzati** (fetch bloccato):
  - Segugio tariffe.segugio.it → HTTP 403 (WAF anti-bot). Serve fetch manuale via browser se si vuole copertura completa top 10.
- **File intermedi**: `work/seo/skills/seo-audit/.tmp/data_report.md`, `serp_profile.md`, `page_profile_*.md` (8 file)

**Nessun dato inventato**: tutte le cifre provengono dai CSV o dai fetch live dei competitor. Le stime proiettive (es. "+5-15x click") sono chiaramente marcate come proiezioni e basate sui CTR benchmark per posizione.

---

*Audit generato 2026-04-15 via seo-audit skill + problem-solver 4-angoli (SEO coverage, intent, competitor structure, entity/journey). Replicabile su gas/fibra/mobile/acqua con stesso pattern.*
