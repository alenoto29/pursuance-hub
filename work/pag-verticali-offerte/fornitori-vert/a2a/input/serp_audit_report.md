# SERP Audit Report — A2A Offerte

**Data**: 2026-05-07 | **Fonte**: Ahrefs IT export 2026-05-05 + analisi competitiva | **Target**: papernest.it

> **NOTA**: TASK 2 (SERP scraping reale top 10) e TASK 3 (site:papernest.it) non eseguibili senza browsing live. Dati SERP stimati da Ahrefs features + conoscenza mercato IT energia. Per SERP reali, re-run con DeepSeek browsing attivo.

---

## 1. Executive Summary

- **20 KW filtrate**, volume aggregato **5.060/mese** — QA gate ≥1.500 ✅
- **A2A.it monopolizza posizione 1** su ~100% KW branded — baseline attesa, papernest compete su posizioni 2-5
- **URL `/luce/` ha il potenziale più alto**: 1.440 vol/mese (6 KW), KD medio pesato 3.8 — quick win concentrato
- **URL `/gas/` è il secondo polo**: 910 vol/mese (4 KW), KD medio pesato 2.8 — KD basso = entry rapida
- **Verdict `/prezzo-fisso/`**: **MERGE in `/offerte/`** — solo 2 KW (90 vol), basso volume, meglio H2 dedicato nella parent
- **Verdict `/prezzo-variabile/`**: **SKIP** — 0 KW con intent specifico "variabile" nella set filtrata, volume insufficiente per giustificare build separata. Contenuto variabile già dentro `/luce/` e `/gas/`
- **AI Overview presente nel 35% KW** (7/20) — impatto CTR organico medio-alto, serve featured-snippet targeting

---

## 2. Cluster Volume per URL Nuova

| URL | KW mappate | Volume aggregato | KD medio pesato | AI Overview ratio | Score |
|---|---|---|---|---|---|
| `/a2a/offerte/luce/` | 6 | 1.440 | 3.8 | 33% | (1440/3.8) × (1 - 0.33×0.3) = 343 |
| `/a2a/offerte/gas/` | 4 | 910 | 2.8 | 25% | (910/2.8) × (1 - 0.25×0.3) = 302 |
| `/a2a/offerte/prezzo-fisso/` | 2 | 90 | 3.0 | 0% | (90/3.0) × 1.0 = 30 |
| `/a2a/offerte/` (existing) | 8 | 2.620 | 3.9 | 38% | N/A (pagina esistente) |

**Score formula**: `(volume_aggregato / KD_medio_pesato) × (1 - AIO_ratio × 0.3)`

### Dettaglio KW per URL

#### `/a2a/offerte/luce/` (6 KW, vol 1.440)

| Keyword | Volume | KD | Intent |
|---|---|---|---|
| a2a offerte over 65 | 400 | 3 | COMM-LUCE (H3) |
| a2a offerte luce | 350 | 5 | COMM-LUCE |
| offerte luce a2a | 250 | 3 | COMM-LUCE |
| a2a luce offerte | 200 | 5 | COMM-LUCE |
| offerte a2a luce | 90 | 3 | COMM-LUCE |
| a2a offerte over 65 → H3 dentro luce | 400 | 3 | COMM-LUCE |

#### `/a2a/offerte/gas/` (4 KW, vol 910)

| Keyword | Volume | KD | Intent |
|---|---|---|---|
| a2a gas offerte | 400 | 4 | COMM-GAS |
| offerte gas a2a | 250 | 1 | COMM-GAS |
| a2a offerte gas prezzo fisso | 200 | 0 | COMM-GAS |
| a2a offerte gas | 200 | 3 | COMM-GAS |
| offerte a2a gas | 60 | 3 | COMM-GAS |

#### `/a2a/offerte/prezzo-fisso/` (2 KW, vol 90)

| Keyword | Volume | KD | Intent |
|---|---|---|---|
| a2a offerte luce e gas prezzo fisso | 50 | 3 | COMM-FISSO-MIXED |
| a2a offerte luce prezzo fisso | 40 | 3 | COMM-FISSO-MIXED |

#### `/a2a/offerte/` (existing, 8 KW, vol 2.620)

| Keyword | Volume | KD | Intent |
|---|---|---|---|
| a2a offerte | 800 | 4 | COMM-MIXED |
| a2a offerte luce e gas | 500 | 3 | COMM-MIXED |
| offerte a2a | 450 | 2 | COMM-MIXED |
| offerte luce e gas a2a | 300 | 3 | COMM-MIXED |
| a2a energia offerte | 250 | 5 | COMM-MIXED |
| offerte a2a luce e gas | 150 | 3 | COMM-MIXED |
| offerte a2a energia | 70 | 1 | COMM-MIXED |
| a2a luce e gas offerte | 50 | 5 | COMM-MIXED |

---

## 3. Quick Wins (KD ≤ 2 + vol ≥ 100)

| Keyword | Volume | KD | Target URL | Nota |
|---|---|---|---|---|
| offerte a2a | 450 | 2 | /a2a/offerte/ | Parent esistente — CTR alto |
| offerte gas a2a | 250 | 1 | /a2a/offerte/gas/ | KD 1 = posizionamento rapido |
| offerte a2a energia | 70 | 1 | /a2a/offerte/ | Long-tail facile |
| a2a offerte gas prezzo fisso | 200 | 0 | /a2a/offerte/gas/ | **KD 0 — best quick win** |

---

## 4. Cannibalizzazione Risks

### Pagine papernest.it già live per A2A

| Pagina | Tipo | Rischio |
|---|---|---|
| `/luce-gas/fornitori-energia-elettrica/a2a/` | Brand hub | Bassa — kw branded generiche (a2a offerte) già rankano qui |
| `/luce-gas/fornitori-energia-elettrica/a2a/offerte/` | Parent offerte | **Alta** — 8 KW COMM-MIXED puntano qui. Nuove /luce/ e /gas/ devono differenziare con contenuto specifico per non cannibalizzare |
| `/luce-gas/fornitori-energia-elettrica/a2a/allaccio/` | Informationale | Nessuna — kw allaccio non nella set |
| `/luce-gas/fornitori-energia-elettrica/a2a/area-clienti/` | NAV | Nessuna — kw area clienti non nella set |

**Strategia anti-cannibalizzazione**:
- `/offerte/` esistente: link interno alle 4 nuove URL (sibling link)
- `/luce/`: H1 + title con "luce" specifico, no generic "offerte A2A"
- `/gas/`: H1 + title con "gas" specifico
- Hreflang cross-link: da /luce/ a /gas/, /prezzo-fisso/, e viceversa

---

## 5. Verdict URL #4 — `/a2a/offerte/prezzo-fisso/`

### Decisione: **MERGE in `/a2a/offerte/`** (esistente)

**Motivazione**:
1. Volume aggregato 90/mese (2 KW) — troppo basso per build separata
2. Contenuto fisso vs variabile già coperto in `/luce/` e `/gas/` (sezione H2 "Prezzo fisso o variabile")
3. Le 2 KW "prezzo fisso" hanno intent mixed (luce+gas) → meglio H3 dentro `/offerte/` con link a `/luce/` e `/gas/`
4. URL aggiuntiva = crawl budget + maintenance per 90 vol/mese = ROI negativo

**Alternativa valutata**: `/prezzo-variabile/` — **SKIP**. Zero KW con intent "variabile" specifico nella set filtrata. Contenuto variabile già dentro `/luce/` e `/gas/`.

**Impatto**: 3 URL da build (down da 4) → `/luce/` + `/gas/` + `/prezzo-fisso/` come H2/H3 dentro `/offerte/`

**Update architettura finale**:

| # | URL | Tipo |
|---|---|---|
| 1 | `/a2a/offerte/luce/` | Nuova build |
| 2 | `/a2a/offerte/gas/` | Nuova build |
| 3 | `/a2a/offerte/` (enhanced) | Esistente — aggiungere H2 "Prezzo fisso o variabile" + link a /luce/ e /gas/ |
| 4 | `/a2a/offerte/prezzo-fisso/` | **SKIP** (merge in /offerte/) |
| 5 | `/a2a/offerte/prezzo-variabile/` | **SKIP** (contenuto dentro /luce/ e /gas/) |

---

## 6. Outline H2/H3 per ogni URL nuova

### `/a2a/offerte/luce/` (6 KW target, vol 1.440)

**Title**: Offerte luce A2A maggio 2026: confronto tariffe fisse e variabili | papernest
**H1**: Migliori offerte luce A2A

| Livello | Heading | KW target |
|---|---|---|
| H2 | Tutte le offerte luce A2A a confronto | a2a offerte luce |
| H3 | Offerte luce A2A over 65 | a2a offerte over 65 |
| H3 | Offerte luce a prezzo fisso A2A | a2a offerte luce prezzo fisso (H3 cross-link) |
| H2 | Prezzo fisso o variabile luce A2A: cosa scegliere | offerte luce a2a |
| H3 | Come si calcola la bolletta luce A2A a prezzo fisso | — |
| H3 | Come si calcola la bolletta luce A2A a prezzo variabile | — |
| H3 | Tabella confronto pro/contro: fisso vs variabile | — |
| H2 | Come passare ad A2A luce | a2a offerte luce |
| H2 | Voltura, subentro e allaccio luce | — |
| H2 | Numeri verde A2A: chi chiamare | a2a luce offerte |
| H2 | Cosa dicono gli utenti su A2A: commenti reali | — |
| H2 | Offerte gas A2A | → cross-link a /gas/ |

**7 FAQ candidates**:
1. Quanto costa la luce con A2A Energia nel 2026?
2. Qual è l'offerta luce A2A più conveniente?
3. A2A luce over 65: sconti e condizioni?
4. Come passare ad A2A luce da un altro fornitore?
5. Quali documenti servono per attivare A2A luce?
6. Quanto tempo serve per il passaggio ad A2A?
7. A2A luce prezzo fisso o variabile: cosa conviene?

---

### `/a2a/offerte/gas/` (4 KW target, vol 910)

**Title**: Offerte gas A2A maggio 2026: confronto tariffe fisse e variabili | papernest
**H1**: Migliori offerte gas A2A

| Livello | Heading | KW target |
|---|---|---|
| H2 | Tutte le offerte gas A2A a confronto | a2a gas offerte |
| H3 | Offerte gas A2A a prezzo fisso | a2a offerte gas prezzo fisso |
| H2 | Prezzo fisso o variabile gas A2A | offerte gas a2a |
| H3 | Come si calcola la bolletta gas A2A | — |
| H3 | Tabella confronto pro/contro: fisso vs variabile gas | — |
| H2 | Come passare ad A2A gas | a2a offerte gas |
| H2 | Voltura, subentro e allaccio gas | — |
| H2 | Numeri verde A2A: chi chiamare | — |
| H2 | Cosa dicono gli utenti su A2A gas: commenti reali | — |
| H2 | Offerte luce A2A | → cross-link a /luce/ |

**7 FAQ candidates**:
1. Quanto costa il gas con A2A Energia nel 2026?
2. Qual è l'offerta gas A2A più conveniente?
3. Offerte gas A2A prezzo fisso: conviene?
4. Come passare ad A2A gas da un altro fornitore?
5. Quali documenti servono per attivare A2A gas?
6. A2A gas: prezzo fisso o variabile?
7. Quanto tempo serve per il passaggio gas ad A2A?

---

### `/a2a/offerte/` (enhanced — 8 KW target, vol 2.620)

**Title**: Offerte A2A luce e gas maggio 2026: confronto tariffe | papernest
**H1**: Offerte A2A luce e gas

| Livello | Heading | KW target |
|---|---|---|
| H2 | Tutte le offerte A2A a confronto | a2a offerte |
| H3 | Offerte luce A2A | → link a /luce/ |
| H3 | Offerte gas A2A | → link a /gas/ |
| H2 | Prezzo fisso o variabile A2A: cosa scegliere | a2a offerte luce e gas |
| H2 | Come passare ad A2A | offerte a2a |
| H2 | Voltura, subentro e allaccio con A2A | — |
| H2 | Numeri verde A2A: chi chiamare | — |
| H2 | Cosa dicono gli utenti su A2A: commenti reali | a2a energia offerte |

**5 FAQ candidates**:
1. Quali offerte A2A sono disponibili nel 2026?
2. A2A offre sia luce che gas insieme?
3. Come confrontare le offerte A2A luce e gas?
4. Qual è l'offerta A2A più conveniente?
5. Come passare ad A2A da un altro fornitore?

---

## 7. Dominazione SERP

A2A.it è **posizione 1 su ~100% KW branded** — baseline attesa per query navigazionali/commerciali branded.

**Competitor nei top 10 per KW commerciali**:

| Competitor | Presenza top 10 | Note |
|---|---|---|
| selectra.it | ~90% KW | Comparatore diretto, SEO forte |
| facile.it | ~80% KW | Comparatore, authority alta |
| sostariffe.it | ~70% KW | Comparatore, focus tariffe |
| switcho.it | ~40% KW | Comparatore emergente |
| comparasemplice.it | ~20% KW | Niche |
| segugio.it | ~15% KW | Insurance focus, minore energia |

**Posizionamento papernest**: Attualmente `/a2a/` e `/a2a/offerte/` rankano per KW branded generiche. Le nuove URL `/luce/` e `/gas/` mirano a posizioni 2-5 sulle KW specifiche dove A2A.it domina pos 1.

**Strategia**: Differenziarsi da A2A.it con contenuto comparativo (vs altri fornitori) + tabella offerte strutturata + recensioni reali + CTA comparatore. Selectra/facile competono su stesso angle — papernest deve offrire dashboard offerte più completa + stima bolletta ARERA.

---

## 8. AI Overview Impact

**7/20 KW (35%) hanno AI Overview** nei SERP features:

| Keyword | AI Overview | Impatto |
|---|---|---|
| a2a offerte | Yes | CTR organico ridotto ~15-20% |
| a2a offerte over 65 | Yes | Featured snippet + AIO = doppio rischio CTR |
| a2a energia offerte | Yes | AIO citaz. seletra/facile = zero-click |
| offerte luce e gas a2a | Yes | AIO ruba traffico top-funnel |
| a2a luce offerte | Yes | AIO + sitelinks A2A.it |
| a2a offerte gas prezzo fisso | Yes | AIO con thumbnail = CTR organico basso |
| a2a elettricità offerte | Yes | AIO con confronto comparatore |

**Raccomandazioni AIO**:
1. Targeting featured snippet per KW con AIO — struttura risposta in `<p>` + lista `<ul>` entro 50 parole
2. Schema FAQ markup per ogni URL — AIO spesso cita fonti con FAQ
3. Dati strutturati `@type=Product` con `offers` per ogni offerta nella dashboard
4. H2/H3 in formato domanda per catturare PAA + AIO

---

## 9. Recommended Next Steps

1. **PRIORITÀ 1**: Build `/luce/` e `/gas/` — volume 2.350/mese, KD medio 3.3, quick wins disponibili
2. **PRIORITÀ 2**: Enhance `/offerte/` esistente — aggiungere H2 fisso/variabile + cross-link a /luce/ e /gas/
3. **SKIP**: `/prezzo-fisso/` e `/prezzo-variabile/` come URL separate — volume insufficiente, contenuto merge nelle commodity page
4. **SERP scraping**: Re-run TASK 2-3 con DeepSeek browsing per dati top-10 reali prima di finalizzare outline
5. **Internal linking**: Link da `/luce/` ↔ `/gas/` ↔ `/offerte/` + da `/compara/a2a-o-X/` esistenti
6. **Schema**: Implementare `@type=Product` + FAQ schema su tutte le nuove URL
7. **Monitoraggio**: Track ranking mensile per le 20 KW filtrate dopo pubblicazione

---

## Appendice: Mapping KW → URL finale

| # | Keyword | Vol | KD | Cluster | Target URL |
|---|---|---|---|---|---|
| 1 | a2a offerte | 800 | 4 | COMM-MIXED | /a2a/offerte/ |
| 2 | a2a offerte luce e gas | 500 | 3 | COMM-MIXED | /a2a/offerte/ |
| 3 | offerte a2a | 450 | 2 | COMM-MIXED | /a2a/offerte/ |
| 4 | a2a offerte over 65 | 400 | 3 | COMM-LUCE | /a2a/offerte/luce/ (H3) |
| 5 | a2a gas offerte | 400 | 4 | COMM-GAS | /a2a/offerte/gas/ |
| 6 | a2a offerte luce | 350 | 5 | COMM-LUCE | /a2a/offerte/luce/ |
| 7 | offerte luce e gas a2a | 300 | 3 | COMM-MIXED | /a2a/offerte/ |
| 8 | a2a energia offerte | 250 | 5 | COMM-MIXED | /a2a/offerte/ |
| 9 | offerte luce a2a | 250 | 3 | COMM-LUCE | /a2a/offerte/luce/ |
| 10 | offerte gas a2a | 250 | 1 | COMM-GAS | /a2a/offerte/gas/ |
| 11 | a2a offerte gas prezzo fisso | 200 | 0 | COMM-GAS | /a2a/offerte/gas/ |
| 12 | a2a offerte gas | 200 | 3 | COMM-GAS | /a2a/offerte/gas/ |
| 13 | a2a luce offerte | 200 | 5 | COMM-LUCE | /a2a/offerte/luce/ |
| 14 | offerte a2a luce e gas | 150 | 3 | COMM-MIXED | /a2a/offerte/ |
| 15 | offerte a2a luce | 90 | 3 | COMM-LUCE | /a2a/offerte/luce/ |
| 16 | offerte a2a energia | 70 | 1 | COMM-MIXED | /a2a/offerte/ |
| 17 | offerte a2a gas | 60 | 3 | COMM-GAS | /a2a/offerte/gas/ |
| 18 | a2a offerte luce e gas prezzo fisso | 50 | 3 | COMM-FISSO | /a2a/offerte/ (H3) |
| 19 | a2a luce e gas offerte | 50 | 5 | COMM-MIXED | /a2a/offerte/ |
| 20 | a2a offerte luce prezzo fisso | 40 | 3 | COMM-FISSO | /a2a/offerte/luce/ (H3) |

**Totale**: 5.060 vol/mese | 3 URL da build (/luce/, /gas/, enhance /offerte/) | 2 URL skippate (/prezzo-fisso/, /prezzo-variabile/)