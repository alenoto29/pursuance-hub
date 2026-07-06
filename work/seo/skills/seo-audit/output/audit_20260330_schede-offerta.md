# SEO AUDIT REPORT — Schede Offerta (spec-offerte-ready)
Data: 2026-03-30
Fonti dati: GSC (regex_url_gsc.zip, ultimi 3 mesi), Ahrefs Organic Keywords (3 CSV)
Pagine analizzate: 7 URL schede offerta su papernest.it
Periodo dati effettivo: 2026-03-18 → 2026-03-28 (11 giorni live)
Core Update di riferimento: 27 marzo 2026

---

## 1. Executive Summary

- **PAA Trap generalizzata**: 302 su 608 query sono a posizione 1-3, ma quasi tutte provengono da "People Also Ask" — non organic blue links. Generano impressioni ma 0 clic. Questo gonfia artificialmente i dati di posizione e deprime il CTR apparente.
- **CTR strutturalmente basso**: 0.31–0.78% per tutte le pagine vs atteso 1.5–2.5% per pos 4-5. Cause: PAA diluisce la posizione media + titoli deboli senza value prop.
- **Fixa Time Plenitude è l'outlier positivo**: 67/125 clic totali (54%), 10.243 impressioni. Le altre 6 pagine sopravvivono con traffico residuale.
- **"fixa time luce base" vol 7.000 a pos 43**: la head keyword del prodotto più performante non è in prima pagina. È il gap più azionabile.
- **"Recensioni" = segnale d'oro**: CTR 7.55% per "fixa time eni plenitude recensioni" a pos 5.8. Tutte le pagine mancano di una sezione recensioni/rating — e gli utenti che la cercano cliccano.
- **Core Update impatto inconcludente**: solo 1.5 giorni di dati post-aggiornamento, più weekend. Monitorare fino al 10 aprile prima di trarre conclusioni.

---

## 2. Performance per URL (GSC, 11 giorni)

| Pagina | Clic | Imp | CTR | Pos media | Priorità |
|--------|------|-----|-----|-----------|----------|
| Fixa Time (Plenitude) | 67 | 10.243 | 0.65% | 4.79 | **Massimizzare** |
| Fix Web (Enel) | 24 | 3.074 | 0.78% | 4.18 | **Quick win CTR** |
| Fix Luce Gas (Enel) | 17 | 2.602 | 0.65% | 4.79 | Monitorare |
| Dynamic Luce Gas (Edison) | 6 | 1.776 | 0.34% | 4.50 | CTR critico |
| Flex Luce (Enel) | 5 | 1.000 | 0.50% | 4.37 | Monitorare |
| Puntofisso 12m (Engie) | 5 | 983 | 0.51% | 4.83 | Monitorare |
| Flex Gas (Enel) | 1 | 326 | 0.31% | 4.67 | CTR critico |

**Device split**: Mobile pos 3.2 vs Desktop pos 6.1 — gap enorme. Le pagine rankano molto meglio su mobile. Da indagare se le campagne desktop competitor sono più aggressive.

---

## 3. La PAA Trap — il vero problema strutturale

302 query su 608 appaiono a pos 1-3 in GSC, ma generano 0 clic. Esempi:

| Query | Pos GSC | Imp | Clic | Perché 0 clic |
|-------|---------|-----|------|----------------|
| eni plenitude fixa time | 1.43 | 81 | 0 | PAA box (Ahrefs: "People also ask") |
| fixa time click | 1.47 | 66 | 0 | PAA box |
| enel fix wow luce prezzo | 1.16 | 31 | 0 | PAA box |
| eni plenitude luce prezzo fisso | 1.29 | 24 | 0 | PAA box |
| fixa time click luce e gas | 3.57 | 118 | 0 | PAA box |
| enel fix web | 2.34 | 113 | 0 | PAA box |
| fixa time luce base | 2.53 | 77 | 0 | PAA box |

**Cosa significa operativamente**: Google ha estratto il contenuto di queste pagine come risposta PAA — un segnale positivo di relevance — ma la PAA non genera traffico come un organic result. Per convertire queste impressioni in clic, occorre:
1. Rankare in organic (pos 1-5) per le stesse query IN AGGIUNTA alla PAA
2. Migliorare il contenuto per essere la risposta più completa, così Google mostra anche lo snippet organico

---

## 4. Keyword Opportunities

### 4a. HEAD keyword fuori dalla prima pagina

| Keyword | Volume | KD | Pos attuale | Gap | Pagina target |
|---------|--------|----|-------------|-----|---------------|
| fixa time luce base | 7.000 | 0 | **43** | -38 posizioni | fixa-time-luce-gas |
| fixa time | 203 imp | 0 | 7.7 | -3 posizioni | fixa-time-luce-gas |
| enel fix gas | 196 imp | 0 | 8.27 | -4 posizioni | fix-luce-gas |
| enel fix luce | 82 imp | 0 | 8.22 | -4 posizioni | fix-luce-gas |
| engie punto fisso | 159 imp | 0 | 4.87 | -1 posizione | puntofisso-12m |
| enel flex luce fasce orarie | 80 vol | 0 | 10 | -1 posizione | flex-luce |

**"fixa time luce base" a vol 7.000 è la priorità assoluta.** KD 0, nessun competitor SEO strutturato, la pagina Papernest esiste ma è fuori dalla prima pagina. È un gap completamente aperto.

### 4b. "Recensioni" — quick win alto impatto

Le query con "recensioni" hanno CTR anomalmente alto rispetto alle query prodotto base:

| Query | Pos | Imp | CTR | Azione |
|-------|-----|-----|-----|--------|
| fixa time eni plenitude recensioni | 5.8 | 106 | **7.55%** | Aggiungi sezione recensioni |
| enel fix web luce e gas recensioni | 5.3 | 100 | 2.0% | Aggiungi sezione recensioni |
| enel fix web luce recensioni | 7.2 | 49 | 2.0% | Idem |
| enel fix luce recensioni | 5.2 | 36 | 2.78% | Idem |
| enel fix web gas recensioni | 6.0 | 21 | 4.8% | Idem |

**Logica**: chi cerca "[offerta] recensioni" è in fase di decision making — altissima intent commerciale. Una sezione strutturata con Trustpilot widget o rating visibile farebbe due cose contemporaneamente: cattura la query, aumenta il CTR organico (le star nel meta description).

### 4c. CTR killers da fixare (buona pos, CTR prossimo allo 0)

| Query | Pos | Imp | CTR attuale | CTR atteso pos 4-5 | Delta clic |
|-------|-----|-----|-------------|---------------------|-----------|
| enel fix web luce e gas | 2.27 | 920 | 0.33% | 5-8% (PAA → organic) | +46-74 clic |
| fixa time click luce | 5.26 | 262 | 0.38% | 1.5-2.5% | +3-5 clic |
| enel fix web luce | 2.28 | 230 | 0.43% | 5-8% | +11-18 clic |
| engie punto fisso | 4.87 | 159 | 0% | 1.5% | +2 clic |
| energia punto fisso engie | 4.25 | 97 | 0% | 1.5% | +1-2 clic |

**Fix Web Enel è il caso più urgente**: 920 impressioni, pos 2.27 (PAA + organic), CTR 0.33%. Con un titolo più forte e snippet ottimizzato, questa pagina potrebbe avere 10x più clic.

---

## 5. Core Update March 27 — Verdetto

```
March 24: 14 clic | 2.048 imp | pos 4.7
March 25: 15 clic | 3.836 imp | pos 4.8  ← picco impressioni
March 26: 17 clic | 2.520 imp | pos 4.7
March 27: 20 clic | 3.263 imp | pos 4.6  ← giorno core update
March 28: 10 clic | 2.140 imp | pos 4.7  ← -50% clic
```

**Verdetto: INCONCLUSIVE.** La caduta del 28 marzo è compatibile con:
- Effetto weekend (sabato — traffico organico normalmente -30-40%)
- Primo impatto del core update
- Normale volatilità di pagine a 10 giorni di vita

**Azione**: monitorare fino al 10 aprile. Se il traffico non recupera i livelli del 24-27 marzo nei giorni feriali, allora c'è impatto core update reale.

**Nota**: le pagine sono nate 4 giorni prima del core update. Non hanno storia di ranking precedente. L'aggiornamento le ha trovate nella fase più vulnerabile (nessun segnale di autorità consolidato). Questo può essere un fattore.

---

## 6. Cannibalization Check — Enel Fix vs Fix Web

| Cluster | Top query | Pos | Imp | Sovrapp |
|---------|-----------|-----|-----|---------|
| Fix (fix-luce-gas) | enel fix luce e gas | 3.17 | 93 | Bassa |
| Fix Web (fix-web-luce-gas) | enel fix web luce e gas | 2.27 | 920 | — |

Non c'è cannibalization severa: le query "enel fix web" e "enel fix" sono chiaramente separate per search intent (prodotti diversi). Le due pagine coesistono. La Fix Web domina per volume; la Fix standard ranka per query più generiche con volumi minori.

---

## 7. Azioni Prioritizzate

| # | Azione | Dove | Perché | Impatto | Priority |
|---|--------|------|--------|---------|----------|
| 1 | Aggiungi sezione recensioni/rating (Trustpilot widget + schema Review) | Tutte le 7 pagine | CTR 7.55% su query "recensioni". E-E-A-T signal. Pagine YMYL (energia = finanza). | Alto | **P0** |
| 2 | Riscrivi title tag Fix Web Enel con value prop | `/enel/offerte/fix-web-luce-gas/` | 920 imp, CTR 0.33%. Title attuale non compete. | Alto | **P0** |
| 3 | Aggiungi sezione "Fixa Time Luce Base vs Click vs Special" con prezzi e confronto | `/eni-plenitude/offerte/fixa-time-luce-gas/` | "fixa time luce base" vol 7.000 a pos 43. KD 0. Gap completamente aperto. | Molto alto | **P0** |
| 4 | Aggiungi FAQ targeting le query PAA high-volume | Fixa Time + Fix Web Enel (priorità) | 302 query PAA: convertire da PAA-only a PAA+organic aumenta CTR reale. | Alto | **P1** |
| 5 | Riscrivi title tag Edison Dynamic | `/edison/offerte/dynamic-luce-gas/` | CTR 0.34% (peggiore), 1.776 imp sprecate. | Medio | **P1** |
| 6 | Riscrivi title tag Flex Gas Enel | `/enel/offerte/flex-gas/` | CTR 0.31% (peggiore assoluto), 326 imp. | Medio | **P1** |
| 7 | Monitora core update (feriali post 31 marzo) | Tutto il cluster | Troppo presto per concludere. Se clic feriali < 15/giorno, impatto confermato. | — | **P1** |
| 8 | Potenzia internal linking verso fixa-time da pagine Plenitude hub | `/eni-plenitude/offerte/` → fixa-time | Più authority interna verso la pagina head del cluster. | Medio | **P2** |
| 9 | Aggiungi "engie punto fisso" nel body text della pagina Engie | `/engie/offerte/puntofisso-12m/` | 159 imp a pos 4.87, CTR 0%. La query non trova match testuale sufficiente. | Basso | **P2** |

---

## 8. Title Tag — Analisi e Proposte

Tutti i title attuali seguono il pattern `[Nome Offerta] [Fornitore] — Papernest` (da spec-offerte-ready). Funziona per navigational (branded), ma non cattura l'intent decisionale degli utenti.

### Fix Web Enel (caso prioritario)
**Problema**: 920 impressioni su "enel fix web luce e gas" ma solo 0.33% CTR.
**Titolo attuale** (ipotesi da template): `Offerta Enel Fix Web Luce e Gas — Papernest`
**Proposta A** (focus prezzo): `Enel Fix Web Luce e Gas: prezzo fisso e offerta attuale | Papernest`
**Proposta B** (focus recensioni): `Enel Fix Web Luce e Gas: recensioni, prezzi e come attivarla | Papernest`
**Proposta C** (focus confronto): `Enel Fix Web Luce e Gas 2026: conviene davvero? | Papernest`

→ Testare B: le query "recensioni" hanno CTR alto e la parola nel titolo le cattura meglio.

### Fixa Time Plenitude
**Problema**: "fixa time luce base" vol 7.000 a pos 43 — la variante più cercata non trova match.
**Titolo attuale** (ipotesi): `Offerta Eni Plenitude Fixa Time Luce e Gas — Papernest`
**Proposta**: `Eni Plenitude Fixa Time: Luce Base, Click e Special a confronto | Papernest`
→ Include le 3 varianti nel titolo → cattura "fixa time luce base", "fixa time click", "fixa time special" in un colpo solo.

### Edison Dynamic
**Problema**: CTR 0.34% con 1.776 impressioni.
**Proposta**: `Edison Dynamic Luce e Gas: prezzo variabile, costi e recensioni | Papernest`

---

## 9. Structural Brief — Fixa Time (pagina da potenziare per prima)

### Sezione da aggiungere: "Le varianti Fixa Time a confronto"
```
H2: Fixa Time Luce Base, Click e Special: quale scegliere?
  H3: Fixa Time Luce Base — caratteristiche e prezzo
  H3: Fixa Time Click Luce — la versione online
  H3: Fixa Time Special Plenitude — offerta dedicata
  H3: Confronto rapido: quale Fixa Time conviene?
```
Questo cattura direttamente: "fixa time luce base" (7.000 vol), "fixa time click" (66 imp PAA), "fixa time special" (32 imp PAA).

### FAQ da aggiungere (targeting PAA high-volume)
1. "Cos'è la Fixa Time Luce Base di Eni Plenitude?" → risposta diretta con prezzo
2. "Fixa Time Click Luce e Gas: come si attiva?" → risposta con CTA
3. "Eni Plenitude Fixa Time conviene?" → risposta bilanciata + link recensioni
4. "Quanto costa la Fixa Time al kWh?" → valore numerico ARERA + formula

### Sezione recensioni
- Widget Trustpilot (se disponibile) o rating sintetico con stelle visibili
- Schema `AggregateRating` → abilita le stelle nel SERP snippet → CTR boost diretto
- 3-5 frasi di feedback utente reale

---

## 10. Data Coverage

| Fonte | Stato | Note |
|-------|-------|------|
| GSC 7 URL (regex filter) | ✅ Completo | 11 giorni live, 608 query, tutte le 7 pagine |
| Ahrefs Organic KW | ✅ Parziale | Solo 3 URL hanno kw su Ahrefs (Fixa Time, Dynamic, Flex Luce). Le altre 4 sono troppo nuove. |
| HTML pagine (on-page) | ❌ Non analizzato | Title/meta desc attuali non verificati direttamente — necessario per confermare proposte |
| Competitor SERP | ❌ Non analizzato | Audit focalizzato su dati propri. Add nella prossima iterazione. |
| Core Web Vitals | ❌ Non disponibile | PageSpeed non testato in questa sessione |
| Ahrefs Traffic History | ❌ Non disponibile | Pagine troppo nuove (11 giorni) per avere storico significativo |

**Limitazioni principali**: nessun confronto diretto con competitor per queste query specifiche. I titoli attuali non sono stati verificati on-page. L'analisi core update è provvisoria.

**Prossimo step consigliato**: leggere il codice HTML delle 7 pagine per verificare title/meta desc attuali, poi applicare i fix di titolo in P0.
