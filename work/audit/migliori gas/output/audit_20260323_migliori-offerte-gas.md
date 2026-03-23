# AUDIT REPORT: migliori offerte gas

**URL**: https://www.papernest.it/luce-gas/compara/offerte-gas/
**Data**: 2026-03-23
**Keyword principale**: migliori offerte gas (4,400/mo, trend +22%)
**Posizione attuale**: ~9-15 (head term), ~7.39 media ponderata GSC
**Competitor analizzati**: Segugio.it (#1), Selectra/luce-gas.it (#2), Facile.it (#3-4)
**Vincolo**: NO modifiche layout -- solo contenuto, keyword, entita, internal linking, wording, pods refresh

---

## 1. EXECUTIVE SUMMARY

### Stato attuale
La pagina si posiziona in media 7.39 con un CTR di **0.31%** -- un valore critico che indica che anche quando la pagina appare, gli utenti non cliccano. Su 88,696 impressions totali, arrivano solo 277 click. I fragment (#top-3, #prezzo-fisso, #prezzo-variabile, #migliori-offerte) generano 21,074 impressions aggiuntive con **0 click** e peggiorano la posizione media di ~2 punti, creando auto-cannibalizzazione.

### Gap principali vs competitor
1. **Contenuto thin**: 1,392 parole vs 4,500+ di Selectra (3.2x meno contenuto)
2. **Title/meta non competitivi**: manca data dinamica, manca "casa", CTR 16x sotto atteso per query pos 4-5
3. **Zero link esterni**, solo 10 interni vs 150+ di Selectra
4. **Nessuna FAQ**, nessun chart interattivo, nessun breakdown bolletta -- elementi presenti in 2+ competitor
5. **Schema carente**: no FAQPage, no Article, breadcrumb incompleto, URL mismatch

### Top 3 azioni ad alto impatto
1. **P0 -- Riscrittura title + meta description** con data dinamica e "casa" per recuperare CTR (impatto stimato: da 277 a 800+ click/trimestre)
2. **P0 -- Espansione contenuto a 4,500+ parole** con sezioni "Come scegliere il fornitore gas", "Composizione bolletta gas", FAQ (5+ domande da PAA)
3. **P0 -- Fix cannibalizzazione fragment** tramite noindex su fragment o rimozione anchor ID superflui dalla sitemap/GSC

---

## 2. CONTENT GAP ANALYSIS

### Topic/heading presenti in 2+ competitor ma assenti in own

| Topic | Segugio | Selectra | Facile | Own |
|---|---|---|---|---|
| Come scegliere il fornitore gas | H2 | H2 | H2 | ASSENTE |
| Prezzo fisso o variabile? (confronto dedicato) | H2 | H2 (separato) | H2 | Parziale (solo H2 tabelle, no spiegazione) |
| Composizione bolletta gas | H2 | -- | -- | ASSENTE |
| FAQ accordion (PAA targeting) | -- | 5 domande | H2 | ASSENTE |
| Chart PSV / storico prezzi | link dedicato | Chart.js 30 mesi | -- | ASSENTE |
| Recensioni / Trustpilot | -- | 7 testimonial | -- | ASSENTE |
| News/aggiornamenti mensili | -- | H2 news | linkate | ASSENTE |
| Profilo consumo standard | 755 Smc/anno | si | si | ASSENTE |

### Word count: own vs competitor

| Pagina | Word count |
|---|---|
| **Own (Papernest)** | **1,392** |
| Segugio.it | 1,500-3,000 |
| Facile.it | 2,000-4,000 |
| Selectra | 4,500-5,200 |
| **Media competitor** | **~3,400** |

**Flag**: own (1,392) < media competitor (3,400) x 0.7 = 2,380. La pagina ha il **41% del contenuto medio** dei competitor top 3. Gap critico.

### Elementi di contenuto assenti

| Elemento | Competitor che lo usano | Own |
|---|---|---|
| FAQ accordion | Selectra (5), Facile.it | NO |
| Chart interattivo (PSV) | Selectra | NO |
| Breakdown bolletta | Segugio | NO |
| Expert opinion / autore con credenziali | Selectra (Energy Engineer) | Solo nome autore, nessuna credenziale specifica |
| Testimonial / Trustpilot | Selectra (7 recensioni) | NO |
| Profilo consumo di riferimento | Segugio (755 Smc), Selectra | NO |
| Video | Nessuno | NO (non un gap competitivo) |

### Content depth: sezioni senza H3 in own

- H2 "Le 15 migliori tariffe gas del momento" -- nessun H3, lista piatta in tabella
- H2 "Le 5 migliori offerte gas a prezzo fisso" -- nessun H3
- H2 "Le 5 tariffe gas piu convenienti a prezzo indicizzato" -- nessun H3
- H2 "Come confrontare le diverse offerte gas?" -- nessun H3, paragrafo breve

I competitor usano H3 per ogni offerta individuale sotto le sezioni di confronto, e H3 per sotto-topic dentro le sezioni informative.

---

## 3. ENTITY GAP ANALYSIS

### a) Unione entita da tutti i competitor

| Entita | Segugio | Selectra | Facile | AI Overview | Own |
|---|---|---|---|---|---|
| Edison | si | si (prominente) | si | si | si (6x) |
| Enel Energia | -- | si | si | si | NO esplicito |
| Eni Plenitude | -- | si | -- | si | si (8x) |
| Sorgenia | si | si | si | si | si (3x) |
| Iren | -- | si | -- | si | si (12x) |
| A2A Energia | -- | si | -- | si | si (6x) |
| NeN | si | si | -- | si | si (6x) |
| Wekiwi | si | -- | si | -- | si (4x) |
| Alperia | si | -- | si | -- | NO |
| Hera | -- | -- | si | -- | si (3x) |
| PSV (indice prezzo gas) | si | si (chart) | -- | si | 1 link, no spiegazione |
| ARERA | -- | si | si | -- | NO |
| Mercato Libero | si | si | si | si | Implicito, no menzione esplicita |
| Edison Web Gas | -- | si | si | si (best offer) | NO |
| Prezzo fisso vs variabile | si (H2) | si (H2) | si (H2) | si | Solo titoli tabella |
| Bolletta gas composizione | si (H2) | -- | -- | -- | NO |
| Smc (Standard metro cubo) | si | si | si | si | Parziale |

### b) Entita presenti in AI Overview

L'AI Overview cita: Edison Web Gas (best offer a 0,375 EUR/Smc), confronto fisso vs variabile, Selectra, Facile.it, Segugio.it come fonti.

Entita AI Overview: **Edison, Edison Web Gas, Sorgenia, Enel, Eni, prezzo fisso, prezzo variabile, PSV, EUR/Smc, Selectra, Facile.it, Segugio.it**

### c) Entita in AI Overview assenti dalla pagina -- PRIORITA MASSIMA

| Entita | Motivo priorita |
|---|---|
| **Edison Web Gas** (offerta specifica) | Best offer citata in AI Overview e Featured Snippet (0,375 EUR/Smc). Assente dalla pagina Papernest. |
| **ARERA** | Autorita regolatrice, citata da 2 competitor, rafforza E-E-A-T |
| **Mercato Libero** (menzione esplicita) | Presente in tutti i competitor, concetto chiave per il contesto |
| **Alperia** | Brand in crescita, presente in Segugio e Facile |

### d) Entita ordinate per frequenza nei competitor

| Entita | Frequenza (su 3 competitor) | In own? |
|---|---|---|
| Edison | 3/3 | Si (6x) |
| Sorgenia | 3/3 | Si (3x) -- sotto-rappresentato |
| Prezzo fisso vs variabile (come topic) | 3/3 | Solo titoli, no contenuto esplicativo |
| PSV | 2/3 | 1 link, no contenuto |
| Enel Energia | 2/3 | NO |
| A2A Energia | 2/3 | Si (6x) |
| NeN | 2/3 | Si (6x) |
| Wekiwi | 2/3 | Si (4x) |
| Alperia | 2/3 | NO |
| ARERA | 2/3 | NO |
| Iren | 2/3 | Si (12x) |
| Eni Plenitude | 2/3 | Si (8x) |

---

## 4. STRUCTURAL GAP ANALYSIS

### a) Schema markup

| Schema type | Segugio | Selectra | Facile | Own | Gap? |
|---|---|---|---|---|---|
| Article | -- | si | si (stimato) | NO | SI -- aggiungere |
| FAQPage | -- | NO | si (stimato) | NO | SI -- aggiungere |
| Product + AggregateRating | -- | si (4.92/5) | -- | NO | Valutare |
| ItemList | -- | -- | si (stimato) | NO | SI -- per lista offerte |
| BreadcrumbList | si | si | si | INCOMPLETO | FIX -- aggiungere 4 livello |
| Organization | si | si (Corporation) | si | si | OK |
| WebPage | -- | -- | -- | si (URL mismatch) | FIX -- allineare URL |
| SoftwareApplication | -- | -- | -- | si | RIMUOVERE -- inappropriato |

**Azioni schema**:
1. Aggiungere `FAQPage` (prerequisito: creare sezione FAQ)
2. Aggiungere `Article` con author markup completo
3. Fix BreadcrumbList: aggiungere "Offerte Gas" come 4 livello
4. Fix WebPage: url deve corrispondere a canonical (`/luce-gas/compara/offerte-gas/`)
5. Rimuovere `SoftwareApplication` (non pertinente)
6. Valutare `ItemList` per lista offerte

### b) H-tag anomalie own vs competitor

| Aspetto | Own | Competitor best practice |
|---|---|---|
| H1 lunghezza | 104 chars | 52-58 chars (Segugio, Facile) |
| H1 contenuto | Include "L'analisi di Papernest" | Keyword-focused, conciso |
| N. H2 | 5 | 5-13 (Selectra ne ha 13) |
| N. H3 | 3 (solo podio) | 11-16 (Selectra) |
| H3 sotto tabelle | NO | SI (competitor usano H3 per ogni offerta) |
| FAQ come H2+H3 | NO | SI (Selectra, Facile) |

### c) Link profile

| Metrica | Own | Selectra | Facile | Segugio |
|---|---|---|---|---|
| Internal links | 10 | 150+ | 50-100+ | 30+ (stimato) |
| External links | 0 | 25-30 | 10+ (stimato) | 5+ (stimato) |
| Ratio I/E | 10/0 | 5:1 | 5:1 | 6:1 |
| Brand con link dedicato | pochi | tutti | tutti | tutti |

**Gap critico**: 0 external links. Google considera i link esterni come segnale di qualita e completezza. Tutti i competitor hanno link a fonti autoritative (ARERA, Trustpilot, pagine fornitori).

10 internal links sono insufficienti per una pagina hub. I competitor hanno 5-15x piu link interni, costruendo un silo tematico robusto.

### d) Meta tags

| Aspetto | Own | Best practice SERP |
|---|---|---|
| Title | 64 chars, no data, no "casa" | Data dinamica (Facile), "2026" (Segugio), "casa" (Selectra) |
| Description | 141 chars, generica ("Scopriamo di piu") | Specifica con brand e prezzi (Selectra: 152 chars) |
| Keyword nel title | "Migliori Offerte Gas" | Si, tutti i top 3 |
| Data nel title | NO | 2/3 competitor (Facile: data esatta, Segugio: 2026) |

### e) Fragment cannibalization

| Fragment | Impressions | Click | Pos media |
|---|---|---|---|
| /offerte-gas/#top-3 | 6,038 | 0 | 9.33 |
| /offerte-gas/#prezzo-variabile | 5,179 | 0 | 9.52 |
| /offerte-gas/#migliori-offerte | 5,032 | 0 | 9.41 |
| /offerte-gas/#prezzo-fisso | 4,825 | 0 | 9.38 |
| **Totale fragment** | **21,074** | **0** | **~9.4** |

21,074 impressions (19.2% del totale) con 0 click. I fragment competono con la pagina principale (pos 7.39) a posizioni peggiori (9.3-9.5), diluendo il CTR e confondendo Google sulla pagina da rankare.

---

## 5. WINNING PATTERNS (dalla SERP)

### a) Pattern title tag top 3

| Pos | Title | Pattern |
|---|---|---|
| #1 Segugio | "Migliori Offerte Gas: le tariffe piu convenienti 2026 \| Segugio.it" | [KW]: [value prop] [anno] \| [brand] |
| #2 Selectra | "Offerte Gas Casa: le tariffe gas piu convenienti di marzo 2026" | [KW] Casa: [value prop] di [mese anno] |
| #3 Facile | "Migliori offerte gas di oggi 16/01/2026 \| Facile.it" | [KW] di oggi [data] \| [brand] |

**Pattern vincente**: keyword esatta + segnale temporale (2026 o mese/data) + brand.

### b) Pattern struttura contenuto top 3

1. **Top offers** in apertura (cards/tabella con prezzi esatti)
2. **Sezione "Come scegliere"** (informazionale, targeting PAA)
3. **Split fisso vs variabile** (sezioni dedicate con spiegazione)
4. **FAQ accordion** (targeting PAA e Featured Snippet)
5. **Expert/trust signals** (autore, Trustpilot, ARERA)

### c) Contenuto citato in AI Overview

- Offerta specifica: Edison Web Gas a 0,375 EUR/Smc (prezzo fisso)
- Confronto fisso vs variabile con raccomandazione
- Fonti: Selectra, Facile.it, Segugio.it (NON Papernest)

Per essere citati in AI Overview serve: **dato numerico specifico + struttura chiara + brand autorevoli + freshness**.

### d) PAA -> FAQ da integrare

| PAA | Presente in own? | Azione |
|---|---|---|
| Qual e la migliore offerta gas per risparmiare? | Parziale (H2 simile, no risposta diretta) | Creare FAQ con risposta + prezzo esatto |
| Qual e il fornitore gas piu conveniente? | NO | Creare FAQ -- 15K+ impressions cluster |
| Quanto costa il gas al metro cubo nel 2026? | NO | Creare FAQ con dato PSV aggiornato |
| Meglio prezzo fisso o variabile per il gas? | NO (solo H2 tabelle) | Creare FAQ con pro/contro + raccomandazione |
| Come cambiare fornitore gas? | NO | Creare FAQ con procedura 3-step |
| Qual e il fornitore luce e gas piu economico nel 2026? | NO | Creare FAQ cross-link a pagina luce+gas |

---

## 6. KEYWORD OPPORTUNITIES (dal data_report)

### a) Quick wins top 5

| # | Keyword | Pos | Volume | Click attuali | Click potenziali | Content gap collegato |
|---|---|---|---|---|---|---|
| 1 | offerte gas prezzo fisso | 4.7 | 4,400/mo | 14 | 225 | Rafforzare sezione #prezzo-fisso con H3 per singola offerta, aggiungere prezzo EUR/Smc |
| 2 | gas prezzo fisso migliore | 5.1 | 3,442 imp | 12 | 344 | Stessa sezione, aggiungere confronto diretto top 3 fisso |
| 3 | migliori offerte gas | 9.1 | 4,400/mo | 6 | 220 | Title tag rewrite + contenuto +3,000 parole |
| 4 | fornitore gas piu conveniente | 9.1 | 2,365 imp | 4 | 47 | NUOVA sezione H2 "Qual e il fornitore gas piu conveniente?" |
| 5 | tariffe gas prezzo fisso | 6.5 | 1,508 imp | 3 | 75 | Integrare "tariffe" come sinonimo in sezione prezzo fisso |

### b) Low CTR -> riscrittura meta

**Problema**: query in posizione 3-5 ottengono 0.07-0.83% CTR vs atteso 5%+. Il title e la description non convincono.

**Title attuale**: "Migliori Offerte Gas: quali sono le tariffe piu convenienti ora?" (64 chars)
- Manca: data/anno, "casa", brand Papernest
- "ora" e vago vs "marzo 2026" dei competitor

**Description attuale**: "Quali sono e come trovare le migliori tariffe gas per la propria utenza di casa? Scopriamo di piu sulle proposte convenienti per risparmiare!" (141 chars)
- Tono generico ("Scopriamo di piu")
- Nessun prezzo, nessun brand, nessun numero specifico

**Proposta title**: "Migliori Offerte Gas Casa Marzo 2026: confronta le tariffe | Papernest" (70 chars)
- Aggiunge: "Casa" (cluster 4,400/mo), "Marzo 2026" (freshness), "confronta" (intent match), "Papernest" (brand)

**Proposta description**: "Confronta le migliori offerte gas di marzo 2026: Edison, Eni, Sorgenia e altri. Prezzo fisso da 0,375 EUR/Smc. Classifica aggiornata + guida alla scelta." (153 chars)
- Aggiunge: brand riconoscibili, prezzo specifico, value proposition chiara

### c) Content gap keywords -- dove integrarle

| Keyword gap | Volume/mo | Dove integrare |
|---|---|---|
| gas prezzi | 9,900 | NUOVA sezione "Prezzi gas 2026: quanto costa il gas al metro cubo?" |
| fornitori gas | 2,400 | NUOVA sezione H2 "Migliori fornitori gas 2026" |
| confronto tariffe gas | 590 | Rafforzare H2 "Come confrontare le diverse offerte gas" con tabella comparativa |
| miglior fornitore gas | 720 | Integrare in sezione fornitori |
| offerte gas casa | 4,400 | Integrare "casa" in title, H1, primi paragrafi |
| enel gas offerte | 3,600 | Menzionare Enel Energia esplicitamente con offerte specifiche |

### d) Cannibalization fix

**Problema**: 4 fragment URL generano 21,074 impressions con 0 click e posizioni peggiori.

**Soluzione**:
1. Verificare che i fragment (#top-3, #prezzo-fisso, #prezzo-variabile, #migliori-offerte) non siano nella sitemap XML
2. Se Google li indicizza autonomamente, valutare `data-nosnippet` sugli anchor o rimozione degli ID
3. Monitorare in GSC dopo fix per 4-6 settimane
4. Le impressions dei fragment (21K) dovrebbero consolidarsi sulla URL principale, migliorando posizione e CTR

---

## 7. AZIONI PRIORITIZZATE

### P0 -- CRITICO (questa settimana)

**Azione 1: Riscrittura title tag + meta description**
- **COSA**: Cambiare title in "Migliori Offerte Gas Casa Marzo 2026: confronta le tariffe | Papernest" e description in "Confronta le migliori offerte gas di marzo 2026: Edison, Eni, Sorgenia e altri. Prezzo fisso da 0,375 EUR/Smc. Classifica aggiornata + guida alla scelta."
- **DOVE**: Meta tag `<title>` e `<meta name="description">`
- **PERCHE**: CTR 0.31% vs atteso 2-5%. Query pos 4-5 ottengono 0.07-0.83%. 3/3 competitor top hanno data nel title. Il cluster "offerte gas casa" ha 4,400/mo volume e non e coperto dal title attuale.
- **IMPATTO**: ALTO -- recupero CTR stimato da 0.31% a 1-2% = da 277 a 800-1,700 click/trimestre
- **PRIORITY**: P0

**Azione 2: Accorciare H1**
- **COSA**: Cambiare H1 da "Le migliori offerte gas: un confronto delle tariffe piu convenienti del momento - L'analisi di Papernest" (104 chars) a "Migliori offerte gas casa: confronta le tariffe piu convenienti di marzo 2026" (~76 chars)
- **DOVE**: Tag H1 della pagina
- **PERCHE**: H1 attuale 104 chars vs best practice 60-70. Competitor top: 52-58 chars. "L'analisi di Papernest" non aggiunge valore SEO.
- **IMPATTO**: MEDIO -- allineamento con best practice top 3
- **PRIORITY**: P0

**Azione 3: Fix cannibalizzazione fragment**
- **COSA**: Verificare che #top-3, #prezzo-fisso, #prezzo-variabile, #migliori-offerte non siano in sitemap. Se Google li indicizza comunque, valutare rimozione degli ID anchor o rinominarli con ID non keyword-rich.
- **DOVE**: Sitemap XML + anchor ID nella pagina
- **PERCHE**: 21,074 impressions (19.2%) con 0 click, pos media 9.4 vs 7.39 della pagina principale. Auto-cannibalizzazione documentata in GSC.
- **IMPATTO**: ALTO -- consolidamento impressions sulla URL principale
- **PRIORITY**: P0

**Azione 4: Aggiungere Edison Web Gas + Enel Energia nel contenuto**
- **COSA**: Aggiungere Edison Web Gas (0,375 EUR/Smc, prezzo fisso) nelle tabelle/podio. Aggiungere Enel Energia con offerta corrente. Aggiungere Alperia.
- **DOVE**: Tabelle offerte + eventuale aggiornamento podio
- **PERCHE**: Edison Web Gas e la best offer citata in AI Overview e Featured Snippet. Enel Energia e in 2/3 competitor ed e il brand #1 in Italia. Alperia in 2/3 competitor. Nessuno dei tre ha visibilita adeguata nella pagina.
- **IMPATTO**: ALTO -- prerequisito per essere citati in AI Overview
- **PRIORITY**: P0

### P1 -- IMPORTANTE (entro 2 settimane)

**Azione 5: Aggiungere sezione "Come scegliere il fornitore gas"**
- **COSA**: Nuovo H2 "Come scegliere il fornitore gas piu conveniente" con H3: "Prezzo fisso o variabile?", "Cosa guardare oltre il prezzo", "Come leggere la bolletta del gas". 400-600 parole.
- **DOVE**: Dopo le tabelle offerte, prima delle FAQ
- **PERCHE**: 3/3 competitor hanno questa sezione. Cluster "fornitore gas piu conveniente" ha 15,329 impressions a pos 8.8. PAA "Qual e il fornitore gas piu conveniente?" non e coperta.
- **IMPATTO**: ALTO -- copre gap contenutistico piu grande + targeting PAA
- **PRIORITY**: P1

**Azione 6: Aggiungere sezione FAQ (5-6 domande)**
- **COSA**: Nuovo H2 "Domande frequenti sulle offerte gas" con H3 per ogni domanda:
  1. "Qual e la migliore offerta gas per risparmiare?" (risposta con prezzo esatto best offer)
  2. "Qual e il fornitore gas piu conveniente?" (risposta con top 3)
  3. "Quanto costa il gas al metro cubo nel 2026?" (dato PSV aggiornato)
  4. "Meglio prezzo fisso o variabile per il gas?" (pro/contro + raccomandazione)
  5. "Come cambiare fornitore gas?" (procedura 3 step)
  6. "Qual e il fornitore luce e gas piu economico nel 2026?" (cross-link)
- **DOVE**: Dopo sezione "Come scegliere", prima del footer
- **PERCHE**: 2/3 competitor hanno FAQ. Le 6 domande corrispondono alle PAA di Google. Selectra ha 5 FAQ e si posiziona #2.
- **IMPATTO**: ALTO -- targeting diretto PAA e Featured Snippet
- **PRIORITY**: P1

**Azione 7: Aggiungere sezione "Prezzo gas al metro cubo 2026"**
- **COSA**: Nuovo H2 con dato PSV corrente (0,53624 EUR/Smc al 15/03/2026), spiegazione PSV, range prezzi fisso (0,375-1,55 EUR/Smc), range mensile (20-30 EUR/mese per profilo standard 755 Smc/anno). 300-400 parole.
- **DOVE**: Prima delle tabelle offerte (da contesto al confronto)
- **PERCHE**: "gas prezzi" ha 9,900/mo volume e la pagina non ranka. Il dato PSV specifico e il tipo di contenuto estratto in AI Overview. Segugio lo mostra prominentemente.
- **IMPATTO**: ALTO -- keyword 9,900/mo non coperta + prerequisito AI Overview
- **PRIORITY**: P1

**Azione 8: Espandere sezione "Prezzo fisso" con H3 per offerta**
- **COSA**: Sotto H2 "Le 5 migliori offerte gas a prezzo fisso", aggiungere H3 per ogni offerta con: nome offerta, prezzo EUR/Smc, costo mensile stimato, pro/contro, rating. Includere Edison Web Gas come #1.
- **DOVE**: Sezione #prezzo-fisso esistente
- **PERCHE**: Cluster "offerte gas prezzo fisso" ha 16,600 impressions a pos 6.7 ma CTR 0.31%. Selectra usa H3+H4 per ogni offerta. La struttura piatta attuale non compete.
- **IMPATTO**: ALTO -- quick win principale (pos 4.7, 4,498 impressions)
- **PRIORITY**: P1

**Azione 9: Aggiungere FAQPage + Article schema**
- **COSA**: Implementare FAQPage schema per la sezione FAQ. Aggiungere Article schema con author (Daniele Pjetri), datePublished, dateModified. Fix BreadcrumbList (4 livello). Fix WebPage URL mismatch. Rimuovere SoftwareApplication.
- **DOVE**: JSON-LD nella pagina
- **PERCHE**: 2/3 competitor hanno Article schema. FAQPage migliora visibilita SERP con rich result. BreadcrumbList incompleto e URL mismatch sono errori tecnici.
- **IMPATTO**: MEDIO-ALTO -- rich results FAQ + trust signals
- **PRIORITY**: P1

**Azione 10: Triplicare internal links (da 10 a 30+)**
- **COSA**: Aggiungere link interni a:
  - Pagine fornitori: /fornitori/edison/, /fornitori/enel/, /fornitori/eni/, /fornitori/sorgenia/ (o equivalenti)
  - Pagine tematiche: /mercato-energetico/prezzo-gas-smc/ (gia linkato), /mercato-energetico/psv/ (gia linkato), /compara/offerte-luce/ (gia linkato)
  - Pagine correlate: /cambio-fornitore/, /mercato-libero/, /bolletta-gas/
  - Anchor text descrittivi e keyword-rich (es. "Edison Web Gas" linkato alla pagina Edison)
- **DOVE**: Distribuiti nel contenuto, specialmente nelle nuove sezioni
- **PERCHE**: 10 link interni vs 150+ di Selectra. 19 brand menzionati ma pochissimi linkati. I link interni sono il segnale on-page piu forte per il crawl budget e la distribuzione di PageRank.
- **IMPATTO**: MEDIO-ALTO -- miglioramento crawlability + topical authority
- **PRIORITY**: P1

### P2 -- NICE-TO-HAVE (entro 1 mese)

**Azione 11: Aggiungere 3-5 external links**
- **COSA**: Link a ARERA (portaleofferte.it), pagine ufficiali fornitori citati, eventuale fonte dati PSV
- **DOVE**: Distribuiti nel contenuto dove pertinente
- **PERCHE**: 0 external link vs 5-30 dei competitor. I link esterni a fonti autoritative sono segnale E-E-A-T.
- **IMPATTO**: BASSO-MEDIO
- **PRIORITY**: P2

**Azione 12: Aggiungere profilo consumo di riferimento**
- **COSA**: Specificare in apertura o nella sezione prezzi: "Stime basate su un profilo standard di 755 Smc/anno, uso domestico, Milano"
- **DOVE**: Sotto la prima tabella o nel paragrafo introduttivo
- **PERCHE**: Segugio e Selectra specificano il profilo. Migliora trasparenza e E-E-A-T. Aiuta l'utente a contestualizzare i prezzi.
- **IMPATTO**: BASSO-MEDIO
- **PRIORITY**: P2

**Azione 13: Integrare "Mercato Libero" e "ARERA" come entita**
- **COSA**: Aggiungere menzione esplicita del Mercato Libero (contesto normativo) e ARERA (autorita regolatrice) nel contenuto. Es. "Sul Mercato Libero dell'energia, regolato da ARERA, i fornitori competono..."
- **DOVE**: Paragrafo introduttivo o sezione "Come scegliere"
- **PERCHE**: Entita presenti in 2-3 competitor, assenti in own. ARERA e segnale E-E-A-T forte.
- **IMPATTO**: BASSO-MEDIO
- **PRIORITY**: P2

**Azione 14: Ridurre densita CTA**
- **COSA**: Valutare rimozione di 3-4 CTA per portare il rapporto da 1 CTA ogni 116 parole a 1 ogni 300+ parole (in linea con il nuovo word count target)
- **DOVE**: Distribuzione CTA nella pagina
- **PERCHE**: 12 CTA per 1,400 parole e aggressivo. Con l'espansione contenuto a 4,500+ parole, il rapporto migliorera naturalmente, ma valutare se alcuni CTA ridondanti possono essere rimossi.
- **IMPATTO**: BASSO -- migliora UX ma impatto SEO indiretto
- **PRIORITY**: P2

---

## 8. STRUCTURAL BRIEF (per implementazione)

### H-tag architecture suggerita

```
H1: Migliori offerte gas casa: confronta le tariffe piu convenienti di marzo 2026

  H2: Le 3 migliori offerte gas di marzo 2026
    H3: 1. Edison Web Gas -- miglior prezzo fisso
    H3: 2. [Offerta #2 corrente]
    H3: 3. [Offerta #3 corrente]

  H2: Prezzo gas 2026: quanto costa il gas al metro cubo?
    H3: Andamento PSV ultimi 12 mesi
    H3: Prezzo fisso vs prezzo indicizzato

  H2: Le 15 migliori tariffe gas del momento
    (tabella con H3 per le top 5)

  H2: Le 5 migliori offerte gas a prezzo fisso
    H3: Edison Web Gas
    H3: [Offerta fisso #2]
    H3: [Offerta fisso #3]
    H3: [Offerta fisso #4]
    H3: [Offerta fisso #5]

  H2: Le 5 migliori tariffe gas a prezzo indicizzato
    H3: [Offerta variabile #1]
    H3: [Offerta variabile #2]
    H3: [Offerta variabile #3]
    H3: [Offerta variabile #4]
    H3: [Offerta variabile #5]

  H2: Come scegliere il fornitore gas piu conveniente
    H3: Prezzo fisso o variabile? Pro e contro
    H3: Cosa guardare oltre il prezzo al metro cubo
    H3: Come leggere la bolletta del gas

  H2: Come confrontare le offerte gas
    H3: I criteri di confronto di Papernest

  H2: Domande frequenti sulle offerte gas
    H3: Qual e la migliore offerta gas per risparmiare?
    H3: Qual e il fornitore gas piu conveniente?
    H3: Quanto costa il gas al metro cubo nel 2026?
    H3: Meglio prezzo fisso o variabile per il gas?
    H3: Come cambiare fornitore gas?
    H3: Qual e il fornitore luce e gas piu economico nel 2026?
```

**Totale**: 1 H1 + 8 H2 + 21 H3 (vs attuale: 1 H1 + 5 H2 + 3 H3)

### Entity list da integrare (con contesto d'uso)

| Entita | Contesto d'uso | Priorita |
|---|---|---|
| Edison Web Gas | Podio/tabella fisso: "Edison Web Gas a 0,375 EUR/Smc, la migliore offerta gas a prezzo fisso di marzo 2026" | Critica |
| Enel Energia | Tabelle + sezione fornitori: "Enel Energia offre [offerta] a [prezzo]" | Alta |
| Alperia | Tabella indicizzato: "Alperia Gas Home Easy con PSV + 0,00 EUR/Smc" | Alta |
| ARERA | Sezione "Come scegliere": "L'Autorita di Regolazione per Energia Reti e Ambiente (ARERA) stabilisce..." | Media |
| Mercato Libero | Introduzione: "Sul Mercato Libero, i consumatori possono scegliere il fornitore gas..." | Media |
| PSV (con spiegazione) | Sezione prezzi: "Il PSV (Punto di Scambio Virtuale) e l'indice di riferimento per il prezzo del gas in Italia. Al 15 marzo 2026: 0,53624 EUR/Smc" | Alta |
| Smc | Sezione prezzi: definire "Standard metro cubo (Smc), l'unita di misura del gas" | Media |
| 755 Smc/anno | Profilo standard: "Le stime si basano su un consumo di 755 Smc/anno (famiglia media)" | Media |

### Word count target

- Competitor medio: ~3,400 parole
- Competitor benchmark (Selectra): 4,500-5,200 parole
- **Target own**: 4,500 parole (+20% vs media = 4,080, arrotondato a 4,500 per allinearsi al benchmark top)
- Attuale: 1,392 parole
- **Delta**: +3,100 parole da aggiungere

### Schema markup da aggiungere

```json
// 1. FAQPage (dopo creazione sezione FAQ)
{
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Qual e la migliore offerta gas per risparmiare?",
      "acceptedAnswer": { "@type": "Answer", "text": "..." }
    }
    // ... 5-6 domande
  ]
}

// 2. Article
{
  "@type": "Article",
  "headline": "Migliori offerte gas casa marzo 2026",
  "author": { "@type": "Person", "name": "Daniele Pjetri" },
  "datePublished": "2025-07-23",
  "dateModified": "2026-03-XX"  // data aggiornamento
}

// 3. Fix BreadcrumbList -- aggiungere 4° elemento
{ "@type": "ListItem", "position": 4, "name": "Offerte Gas", "item": "https://www.papernest.it/luce-gas/compara/offerte-gas/" }

// 4. Fix WebPage -- allineare URL a canonical
"url": "https://www.papernest.it/luce-gas/compara/offerte-gas/"

// 5. Rimuovere SoftwareApplication
```

### FAQ suggerite (da PAA non coperte)

1. **Qual e la migliore offerta gas per risparmiare?**
   "La migliore offerta gas di marzo 2026 e Edison Web Gas con un prezzo fisso di 0,375 EUR/Smc e un costo mensile stimato di circa [XX] EUR/mese per un consumo standard di 755 Smc/anno."

2. **Qual e il fornitore gas piu conveniente?**
   "I fornitori gas piu convenienti di marzo 2026 sono: 1) Edison (Web Gas, 0,375 EUR/Smc fisso), 2) Sorgenia (~24 EUR/mese), 3) [terzo]. Il fornitore ideale dipende dal profilo di consumo."

3. **Quanto costa il gas al metro cubo nel 2026?**
   "Il prezzo del gas al metro cubo dipende dal tipo di offerta. A marzo 2026, il PSV (prezzo all'ingrosso) e 0,53624 EUR/Smc. Le migliori offerte a prezzo fisso partono da 0,375 EUR/Smc."

4. **Meglio prezzo fisso o variabile per il gas?**
   "Il prezzo fisso garantisce stabilita e prevedibilita della bolletta. Il prezzo variabile (indicizzato PSV) puo essere piu economico ma oscilla. Con PSV a 0,53 EUR/Smc e offerte fisse a 0,375 EUR/Smc, il fisso e attualmente piu conveniente."

5. **Come cambiare fornitore gas?**
   "Cambiare fornitore gas e gratuito e si completa in 3 step: 1) Confronta le offerte, 2) Scegli il nuovo fornitore e attiva online, 3) Il passaggio avviene in automatico in 1-2 mesi senza interruzione del servizio."

6. **Qual e il fornitore luce e gas piu economico nel 2026?**
   "Per chi cerca un'offerta combinata luce e gas, i fornitori piu economici di marzo 2026 sono [lista]. Scopri il confronto completo nella nostra guida alle migliori offerte luce e gas." (cross-link)

### Internal linking suggestions

**Link DA la pagina offerte gas VERSO:**

| Pagina target | Anchor text suggerito | Sezione di inserimento |
|---|---|---|
| /luce-gas/fornitori-energia/edison/ (o equivalente) | "Edison Web Gas" | Podio, tabella fisso |
| /luce-gas/fornitori-energia/enel/ | "offerte Enel Energia" | Tabelle, sezione fornitori |
| /luce-gas/fornitori-energia/eni/ | "offerte Eni Plenitude" | Tabelle |
| /luce-gas/fornitori-energia/sorgenia/ | "offerte Sorgenia" | Tabelle |
| /luce-gas/mercato-energetico/prezzo-gas-smc/ | "prezzo gas al metro cubo" | Sezione prezzi |
| /luce-gas/mercato-energetico/psv/ | "indice PSV" | Sezione prezzi, FAQ #3 |
| /luce-gas/compara/offerte-luce/ | "migliori offerte luce" | FAQ #6, intro |
| /luce-gas/compara/offerte-luce-e-gas/ (se esiste) | "offerte luce e gas" | FAQ #6 |
| /luce-gas/cambio-fornitore/ (se esiste) | "come cambiare fornitore" | FAQ #5 |
| /luce-gas/bolletta/come-leggere/ (se esiste) | "come leggere la bolletta" | Sezione bolletta |
| /luce-gas/mercato-libero/ (se esiste) | "Mercato Libero" | Intro |

**Link VERSO la pagina offerte gas DA:**
- Suggerire ad Alessandro di aggiungere link dalle pagine fornitori, dalla pagina prezzi gas, dalla pagina PSV verso /offerte-gas/ con anchor "migliori offerte gas" o "confronta offerte gas".

### Meta tag rewrites

**Title**:
- Attuale: "Migliori Offerte Gas: quali sono le tariffe piu convenienti ora?" (64 chars)
- **Proposto**: "Migliori Offerte Gas Casa Marzo 2026: confronta le tariffe | Papernest" (70 chars)

**Description**:
- Attuale: "Quali sono e come trovare le migliori tariffe gas per la propria utenza di casa? Scopriamo di piu sulle proposte convenienti per risparmiare!" (141 chars)
- **Proposto**: "Confronta le migliori offerte gas di marzo 2026: Edison, Eni, Sorgenia e altri. Prezzo fisso da 0,375 EUR/Smc. Classifica aggiornata + guida alla scelta." (153 chars)

**Note**: title e description devono essere dinamici con mese/anno (come fanno Facile.it e Selectra).

---

## 9. DATA COVERAGE

### Cosa analizzato
- **SERP profile**: top 10 risultati, SERP features, AI Overview, PAA, intent classification, entity patterns (fonte: analisi manuale SERP)
- **Page profile own**: meta tag, H-tag, contenuto, entita, schema, link, CTA (fonte: crawl pagina Papernest)
- **Page profile Selectra**: struttura completa posizione #2 (fonte: crawl pagina)
- **Page profile Facile.it**: struttura parziale posizioni #3-4 (fonte: crawl pagina, dati stimati per alcuni campi)
- **Page profile Segugio.it**: struttura completa posizione #1 (fonte: crawl pagina)
- **Data report GSC**: 3 mesi, ~1,000 query, click, impressions, CTR, posizioni (fonte: Google Search Console)
- **Data report Google Ads**: volumi keyword, trend, cluster (fonte: Google Ads Keyword Planner)

### Cosa NON analizzato
- **Core Web Vitals**: quota API PageSpeed esaurita. Non disponibili LCP, FID/INP, CLS.
- **Backlink profile**: nessun dato Ahrefs/Majestic sui backlink own vs competitor
- **Rendering JS**: variabili dinamiche ($IT_...$) potrebbero non renderizzare per Googlebot. Non verificato.
- **Facile.it word count**: stimato (2,000-4,000), non misurato esattamente (pagina fortemente dinamica)
- **Competitor secondari** (pos 5-10): ilportaleofferte.it, tariffe.ilsole24ore.com, irenlucegas.it, altroconsumo.it, aranzulla.it non profilati in dettaglio
- **Mobile vs Desktop SERP**: analisi solo mobile
- **Storico posizioni**: non disponibili dati Ahrefs per trend posizionamento nel tempo
- **Cannibalizzazione inter-pagina**: non verificato se altre pagine Papernest competono per le stesse query (solo fragment analizzati)
- **CTR curve benchmark**: CTR attesi basati su medie di settore, non su dati specifici Papernest

### Limitazioni
- I dati GSC coprono solo gli ultimi 3 mesi (gennaio-marzo 2026)
- I volumi Google Ads sono stime mensili medie e possono variare stagionalmente
- Le posizioni SERP sono un snapshot al 23/03/2026 e possono oscillare quotidianamente
- L'analisi dei competitor e basata su crawl singoli; contenuti dinamici potrebbero variare

---

*Report generato il 2026-03-23. Prossimo aggiornamento consigliato: dopo implementazione azioni P0 (7 giorni) per misurare impatto su CTR e posizioni.*
