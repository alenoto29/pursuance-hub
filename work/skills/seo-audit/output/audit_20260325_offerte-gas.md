# SEO AUDIT REPORT — offerte gas casa
Data: 2026-03-25
Fonti dati: page_profile_papernest (HTML scrape), page_profile_luce-gas.it (WebFetch), page_profile_economia-italia (WebFetch), SERP top 10
Pagina propria: https://www.papernest.it/luce-gas/compara/offerte-gas/

---

## 1. Executive Summary

- **Contenuto troppo corto**: ~1.640 parole vs ~4.500-5.000 dei competitor principali (luce-gas.it). Gap del 65% — impatto diretto sul ranking.
- **Struttura heading superficiale**: solo 2 H2 + 6 H3, nessun H4. Competitor hanno 10-12 H2 con profondita H3-H4 per ogni fornitore.
- **FAQ quasi assente**: solo 1 domanda visibile ("Quanto costa il gas al metro cubo nel 2026?"). Competitor hanno 5+ FAQ strutturate. Nessun FAQPage schema.
- **Zero JSON-LD**: nessun structured data trovato. Competitor usano Article + FAQPage + Organization + BreadcrumbList.
- **Lang errato**: `lang="en"` su pagina 100% italiana → segnale negativo per hreflang/localizzazione.
- **Internal linking debole**: solo 7 link interni unici vs 85+ dei competitor.

---

## 2. Content Gaps

| Topic mancante | Presente in N competitor | In AI Overview? | Impatto | Azione |
|----------------|--------------------------|-----------------|---------|--------|
| Sezioni dedicate per singolo fornitore (H2 per Edison, Sorgenia, Enel, ecc.) | 2/2 | N/D | Alto | Aggiungere H2 dedicato a ogni fornitore top 5 con dettaglio offerta, pro/contro, prezzo |
| Guida "Prezzo fisso vs variabile — cosa conviene oggi" | 2/2 | Probabile | Alto | H2 dedicato con analisi PSV attuale, scenari, consiglio pratico |
| Contesto mercato energetico marzo 2026 (PUN, PSV, trend) | 2/2 | Probabile | Medio | H2 introduttivo con indici riferimento, trend 6 mesi, impatto bolletta |
| FAQ strutturate (5+ domande) | 2/2 | Probabile | Alto | Sezione FAQ con domande PAA: costo Smc, come cambiare fornitore, documenti, tempi |
| Consigli risparmio bolletta | 2/2 | N/D | Medio | H2 con 5-6 consigli pratici (manutenzione, monitoraggio, domiciliazione) |
| Offerte dual fuel (luce + gas) | 1/2 | N/D | Basso | Menzione con link a pagina comparazione luce+gas |
| Spiegazione tecnica PSV/P_INGT/spread | 2/2 | Probabile | Medio | Box esplicativo o H3 sotto "Come funzionano le offerte gas variabili" |
| Grafico/chart andamento PSV storico | 1/2 | N/D | Medio | Grafico 12 mesi trend PSV per contestualizzare le offerte |

---

## 3. Entity Gaps

| Entita | In N competitor | In AIO? | Nella nostra pagina? | Azione |
|--------|-----------------|---------|----------------------|--------|
| PUN (Prezzo Unico Nazionale) | 2/2 | N/D | NO | Aggiungere nel contesto mercato (rilevante anche per dual fuel) |
| ARERA (come regolatore, non solo link) | 2/2 | N/D | Menzione minima (1 link) | Espandere: ruolo ARERA, STG, tutele consumatore |
| Enel Energia (offerte specifiche) | 2/2 | N/D | Solo "Enel" 2 volte | Aggiungere nella tabella (Fix Web Gas e nota) |
| PDR (Punto Di Riconsegna) | 1/2 | N/D | NO | Menzione nella guida al cambio fornitore |
| PCV (Prezzo Commercializzazione Vendita) | 1/2 | N/D | NO | Spiegare in sezione "come leggere i prezzi" |
| Oneri di sistema (ASOS, ARIM) | 1/2 | N/D | NO | Menzione nel contesto "cosa compone la bolletta" |
| Coefficiente C (correzione gas) | 1/2 | N/D | NO | Menzione nella FAQ tecnica |
| Trustpilot/recensioni | 1/2 | N/D | Menzione nel CTA | Rafforzare con rating visibile + schema |

---

## 4. Structural Gaps

### Schema Markup
- **Papernest**: ZERO JSON-LD trovato. Nessun Article, FAQPage, BreadcrumbList, Organization.
- **Luce-gas.it**: Article + Person + Organization JSON-LD completi
- **Economia-Italia**: Article + WebPage + FAQPage + BreadcrumbList + Organization + Person + ImageObject
- **Gap critico**: mancano tutti gli schema. Priorita FAQPage (per rich snippet) + Article + BreadcrumbList.

### H-Tag Architecture
```
PAPERNEST (attuale):
H1: Migliori offerte gas casa: le tariffe più convenienti di marzo 2026
  H3: Acea Sprint Web ← SALTO LIVELLO (H1→H3, mancano H2 intermedi)
  H3: Fixa Time
  H3: Energia VedoChiaro
  H2: Le 3 migliori offerte gas casa di marzo 2026
    H3: 1° Posto: Acea Sprint Web
    H3: 2° Posto: Eni Plenitude Fixa Time
    H3: 3° Posto: Engie VedoChiaro
  H2: Le 15 migliori tariffe gas del momento

ANOMALIE:
- Salto H1→H3 (i primi 3 H3 sono orfani, prima dell'H2)
- Solo 2 H2 per tutto il contenuto editoriale
- Nessun H4
- Struttura piatta: non copre i sotto-topic in profondita
```

### Core Web Vitals
- **CWV NON DISPONIBILI** — PageSpeed API ha restituito 429 (rate limit). Da verificare manualmente.

### Link Profile
| Metrica | Papernest | Luce-gas.it |
|---------|-----------|-------------|
| Link interni unici | 7 | ~85+ |
| Link esterni unici | 1 (ARERA) | ~3 |
| Anchor diversity | Bassa (3 "Scopri di piu") | Alta |
| CTA | Banner telefono Papernest | Telefono + scheduling + attivazione online |

### Meta Tags
| Metrica | Papernest | Benchmark |
|---------|-----------|-----------|
| Title | 70 char ✅ | OK |
| Meta desc | 122 char (corta) | 150-160 target |
| Lang | `en` ❌ | Deve essere `it` |
| Hreflang | Assente | Da aggiungere se versioni multilingua |
| OG tags | Completi ✅ | OK |
| Twitter card | Completa ✅ | OK |

---

## 5. Winning Patterns

### Pattern Title Tag (SERP top 5)
- Formula dominante: **"[Migliori] Offerte Gas [Casa] [Mese Anno]: confronta [le tariffe]"**
- Papernest: "Migliori Offerte Gas Casa Marzo 2026: confronta le tariffe" → allineato ✅
- Nota: alcuni competitor usano "le piu convenienti" (luce-gas.it) come variante emozionale

### Pattern Struttura Contenuto (top competitor)
1. **Intro + contesto mercato** (trend prezzi, indici PSV/PUN) — crea autorevolezza
2. **Tabella comparativa** con 10-15 offerte — focus scannerability
3. **Sezioni H2 dedicate** per ogni fornitore top (5-8 fornitori) — profondita
4. **Fisso vs variabile** — sezione obbligatoria, presente in tutti
5. **FAQ 5+ domande** — sia per rich snippet che per long-tail
6. **Consigli pratici** per risparmiare — chiude con valore aggiunto

### Contenuto Probabile in AI Overview
Basandomi su SERP e competitor:
- Tabelle comparative con prezzi €/Smc e stime mensili (presenti in Papernest ✅)
- Spiegazione PSV e prezzo fisso vs variabile
- FAQ "Quanto costa il gas al metro cubo"

---

## 6. Keyword Opportunities

**DATI INSUFFICIENTI** — Nessun CSV GSC o Ahrefs fornito.

Keyword suggerite basate su analisi SERP e competitor:
- "offerte gas prezzo fisso 2026" (commercial)
- "offerte gas prezzo variabile" (commercial)
- "gas piu conveniente" / "fornitore gas piu conveniente" (commercial — luce-gas.it ranka)
- "quanto costa il gas al metro cubo 2026" (informational — gia in FAQ)
- "come cambiare fornitore gas" (informational)
- "PSV gas oggi" (informational — contesto mercato)
- "offerte gas seconda casa" (commercial — niche)
- "confronto tariffe gas metano" (commercial)

---

## 7. Azioni Prioritizzate

| # | Azione | Dove | Perche | Impatto | Priority |
|---|--------|------|--------|---------|----------|
| 1 | Correggere `lang="en"` → `lang="it"` | Tag `<html>` | Segnale localizzazione errato per Google. Pagina italiana con lang inglese. | Alto | **P0** |
| 2 | Aggiungere JSON-LD: FAQPage + Article + BreadcrumbList | `<head>` | Zero structured data. Competitor hanno 3-6 tipi schema. FAQPage abilita rich snippet FAQ. | Alto | **P0** |
| 3 | Espandere contenuto da ~1.640 a ~3.500-4.000 parole | Body intero | 65% sotto benchmark competitor. Word count correlato a ranking per query commercial. | Alto | **P0** |
| 4 | Aggiungere 5+ FAQ strutturate | Nuova sezione pre-footer | Solo 1 FAQ attuale. Competitor ne hanno 5-9. Target PAA: costo Smc, cambio fornitore, documenti, tempi, risparmiare. | Alto | **P0** |
| 5 | Fixare salto heading H1→H3 (3 H3 orfani prima dell'H2) | Top del contenuto | Anomalia strutturale: le card offerta top 3 usano H3 senza H2 parent. Aggiungere H2 wrapper. | Medio | **P1** |
| 6 | Aggiungere H2 "Contesto mercato gas marzo 2026" con dati PSV/trend | Dopo intro, prima tabella | 2/2 competitor hanno sezione contesto. Mostra competenza editoriale + cattura keyword informazionali. | Alto | **P1** |
| 7 | Aggiungere H2 per singolo fornitore (almeno top 5: Acea, Eni, Engie, Edison, Sorgenia) | Dopo tabella 15 offerte | 2/2 competitor hanno sezione dedicata per fornitore. Gap di profondita. | Alto | **P1** |
| 8 | Aggiungere H2 "Prezzo fisso vs indicizzato: cosa conviene nel 2026" | Prima delle FAQ | 2/2 competitor hanno questa sezione. Papernest ha solo un box "consiglio" ma non una sezione editoriale. | Alto | **P1** |
| 9 | Espandere meta description da 122 a 150-155 char | Meta tag | Sotto la soglia ottimale. Aggiungere keyword "prezzo fisso/variabile" e CTA. | Basso | **P1** |
| 10 | Potenziare internal linking (da 7 a 20+ link) | Body testo | 7 link interni vs 85+ competitor. Linkare a: pagine fornitori, guide bolletta, comparazione luce, pagine offerta singole. | Alto | **P1** |
| 11 | Aggiungere sezione "Consigli per risparmiare sulla bolletta gas" | Pre-FAQ | 2/2 competitor. Valore aggiunto editoriale + cattura long-tail. | Medio | **P2** |
| 12 | Aggiungere Hreflang se esistono versioni FR/ES della pagina | `<head>` | Papernest opera in piu paesi. Se esiste equivalente, il segnale aiuta. | Basso | **P2** |
| 13 | Aggiungere autore visibile con schema Person | Byline + JSON-LD | Competitor hanno autore con bio + schema Person. E-E-A-T signal per YMYL content (energia/finanza). | Medio | **P2** |

---

## 8. Structural Brief

### H-Tag Architecture Suggerita
```
H1: Migliori offerte gas casa: le tariffe più convenienti di marzo 2026
  H2: Le migliori offerte gas a colpo d'occhio  ← wrapper per le 3 card top
    H3: 1° Posto: Acea Sprint Web
    H3: 2° Posto: Eni Plenitude Fixa Time
    H3: 3° Posto: Engie VedoChiaro
  H2: Il mercato gas a marzo 2026: PSV e trend prezzi  ← NUOVO
    H3: Andamento PSV ultimi 6 mesi
    H3: Cosa aspettarsi nei prossimi mesi
  H2: Le 15 migliori tariffe gas del momento  ← esistente (tabella)
  H2: Offerte gas a prezzo fisso: le più convenienti  ← NUOVO
    H3: Eni Plenitude Fixa Time
    H3: E.ON ChiaraGas
    H3: A2A Click Gas
  H2: Offerte gas a prezzo indicizzato (variabile)  ← NUOVO
    H3: Acea Sprint Web
    H3: Engie VedoChiaro
    H3: Illumia Flex
  H2: Prezzo fisso o indicizzato? Come scegliere  ← NUOVO (espansione del box attuale)
    H3: Quando conviene il fisso
    H3: Quando conviene l'indicizzato
    H3: Il ruolo del PSV nella scelta
  H2: Come cambiare fornitore gas  ← NUOVO
    H3: Documenti necessari
    H3: Tempi e procedura
  H2: Consigli per risparmiare sulla bolletta gas  ← NUOVO
  H2: Domande frequenti sulle offerte gas  ← espansione FAQ
```

### Entity List Target
Integrare nel testo (con contesto naturale):
- **PUN** (in sezione mercato, anche per contesto dual)
- **ARERA** (espandere: ruolo regolatore, STG, tutele)
- **PSV** (gia presente 18x, ma spiegare meglio cos'e)
- **Enel Energia** / Fix Web Gas (manca dalla tabella — competitor principale lo include)
- **PDR** (nella guida cambio fornitore)
- **Oneri di sistema** (nella sezione "come leggere i prezzi")
- **Mercato libero** (gia presente 5x ✅, rafforzare nel contesto)

### Word Count Target
- Attuale: ~1.640 parole
- Target: **3.500-4.000 parole** (benchmark competitor 4.500 - 20% margine conservativo)

### Schema da Aggiungere
1. **FAQPage** — per le 5+ FAQ (rich snippet immediato)
2. **Article** — headline, author, datePublished, dateModified, publisher
3. **BreadcrumbList** — Home > Luce e Gas > Compara > Offerte Gas
4. **Organization** — Papernest con logo, contatti
5. **Person** — autore pagina (Daniele Pjetri gia presente nel byline)

### CWV Fix
- **NON VALUTABILE** — PageSpeed API non disponibile durante l'audit. Testare manualmente su PageSpeed Insights.

### FAQ Suggerite (da PAA + competitor)
1. Quanto costa il gas al metro cubo nel 2026? ← gia presente, espandere risposta
2. Qual e il fornitore gas piu conveniente di marzo 2026?
3. Che differenza c'e tra prezzo fisso e indicizzato?
4. Come si cambia fornitore gas? Quanto tempo ci vuole?
5. Che documenti servono per il passaggio?
6. Cosa succede quando cambio fornitore del gas?
7. Come abbassare la bolletta del gas?

### Internal Linking Suggestions
**Link DA questa pagina verso:**
- Pagine singolo fornitore: `/luce-gas/fornitori-energia-elettrica/acea/offerte/`, `/eni-plenitude/offerte/`, ecc.
- Guide correlate: `/luce-gas/mercato-energetico/prezzo-gas-smc/`, `/luce-gas/bolletta/deposito-cauzionale/`
- Comparazione luce: `/luce-gas/compara/offerte-luce/` (se esiste)
- Guida cambio fornitore: linkare se esiste
- Guida bolletta gas: linkare se esiste

**Link VERSO questa pagina da:**
- Homepage o hub `/luce-gas/`
- Pagine singoli fornitori (sezione "confronta tutte le offerte gas")
- Blog post correlati (mercato gas, risparmiare bolletta)

---

## 9. Data Coverage

| Fonte | Stato | Note |
|-------|-------|------|
| Own page HTML (papernest.it) | ✅ Completo | Scraping via curl, HTML SSR Next.js parsato |
| Competitor luce-gas.it | ✅ Completo | WebFetch riuscito, analisi completa |
| Competitor economia-italia.com | ✅ Completo | WebFetch riuscito, analisi completa |
| Competitor selectra.net | ❌ Fallito | 404 su tutte le URL tentate |
| Competitor facile.it | ❌ Fallito | Connessione chiusa (WAF/bot protection) |
| Competitor segugio.it | ❌ Fallito | 403 Forbidden |
| Competitor bollettecasa.it | ❌ Fallito | 403 Forbidden |
| SERP "migliori offerte gas casa 2026" | ✅ Top 10 | Via WebSearch |
| PageSpeed Insights (CWV) | ❌ Fallito | 429 Rate Limit — testare manualmente |
| GSC CSV | ❌ Non fornito | Per quick wins e CTR analysis, esportare da GSC |
| Ahrefs CSV | ❌ Non fornito | Per content gap e keyword opportunities |
| AI Overview | ❌ Non analizzabile | WebSearch non restituisce AIO |

**Limitazioni**: audit basato su 2 competitor su 4 target. I gap identificati sono confermati da entrambi i competitor analizzati, ma la copertura e parziale. Per un audit piu robusto: fornire CSV GSC + Ahrefs e ritestare competitor con Firecrawl MCP.
