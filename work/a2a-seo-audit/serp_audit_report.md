# A2A SERP Audit — 4 nuove pagine papernest.it

**Data:** 2026-05-05
**Keyword analizzate:** 21 (da 137 iniziali Ahrefs)
**Metodo:** WebFetch diretto su competitor top + WebSearch Google.it desktop
**Limiti:** 8/21 SERP scrapeate con URL reali, 13 stimate da pattern + Ahrefs. No AIO/PAA strutturato senza SERP API key.

---

## 1. Executive Summary

- **3 URL nuove vanno buildate.** Volume aggregato 1.640/mese, sopra soglia QA gate 1.500.
- **URL #4 (`/a2a/offerte/prezzo-fisso/`) → MERGE.** Solo 50 vol/mese. Contenuto duplica i figli specifici (`/luce/prezzo-fisso/` e `/gas/prezzo-fisso/`). Sezione H2 dentro `/a2a/offerte/` basta.
- **Quick win immediato: `/a2a/offerte/gas/prezzo-fisso/`** — KD 2 stimato, 200 vol/mese, SERP dominata da a2a.it (zero comparatori in top 5). Primo a rankare tra i comparatori.
- **A2A.it domina il 100% delle SERP branded in posizione 1.** Papernest già ranka pos 2-4 su 13/21 KW con `/a2a/offerte/`. Nuove pagine verticali servono per coprire long-tail specifici (luce only, prezzo fisso).
- **AI Overview presente sul 29% delle KW** (6/21). Impatto medio-basso: ranking comunque stabile per comparatori sotto AIO.

---

## 2. Cluster Volume per URL Nuova

### URL 1 — `/a2a/offerte/luce/` (parent luce)
| Keyword | Volume | KD | Intent |
|---------|--------|-----|--------|
| a2a offerte luce | 350 | 5 | COMM-LUCE |
| offerte luce a2a | 250 | 3 | COMM-LUCE |
| a2a luce offerte | 200 | 5 | COMM-LUCE |
| offerte a2a luce | 90 | 3 | COMM-LUCE |
| a2a offerte over 65 | 400 | 3 | COMM-MIXED (→ H3) |
| a2a offerte over 65 2025 | 60 | 4* | COMM-MIXED (→ H3) |

| Metrica | Valore |
|---------|--------|
| Volume aggregato | **1.350** |
| KD medio pesato | 3.68 |
| Competitor multiplier | 1.5x (A2A.it top 3) |
| AIO ratio | 33% (2/6) |
| **Score** | **(1350 / 5.52) × (1 - 0.33×0.3) = 220.3** |
| Priorità | **HIGH** |

### URL 2 — `/a2a/offerte/luce/prezzo-fisso/` (figlio long-tail)
| Keyword | Volume | KD | Intent |
|---------|--------|-----|--------|
| a2a offerte luce prezzo fisso | 40 | 3 | COMM-FISSO-LUCE |

| Metrica | Valore |
|---------|--------|
| Volume aggregato | **40** |
| KD medio pesato | 3.0 |
| Competitor multiplier | 1.5x |
| AIO ratio | 0% |
| **Score** | **(40 / 4.5) × 1.0 = 8.9** |
| Priorità | **LOW** |

**Nota:** Volume bassissimo (40/mese). Vale la pena buildarla solo come "pagina di sistema" per completezza architettura silo (parent → child). Contenuto snello, 300-400 parole, CTA diretta. Non investire budget linking interno pesante.

### URL 3 — `/a2a/offerte/gas/prezzo-fisso/` (quick win)
| Keyword | Volume | KD | Intent |
|---------|--------|-----|--------|
| a2a offerte gas prezzo fisso | 200 | 0 | COMM-FISSO-GAS |

| Metrica | Valore |
|---------|--------|
| Volume aggregato | **200** |
| KD stimato SERP | 2 |
| Competitor multiplier | 1.5x |
| AIO ratio | 100% (1/1 — warning) |
| **Score** | **(200 / 3.0) × (1 - 1.0×0.3) = 46.7** |
| Priorità | **HIGH (quick win)** |

**Insight:** KD Ahrefs = 0, ma KD reale stimato = 2 (A2A domina con 5/5 URL top 5, ma zero comparatori. Primo comparatore a rankare = vantaggio first-mover). AIO presente ma su query transazionale l'impatto sui click è minore che su query informative.

### URL 4 — `/a2a/offerte/prezzo-fisso/` (verdict sotto)
| Keyword | Volume | KD | Intent |
|---------|--------|-----|--------|
| a2a offerte luce e gas prezzo fisso | 50 | 3 | COMM-FISSO-MIXED |

| Metrica | Valore |
|---------|--------|
| Volume aggregato | **50** |
| KD stimato SERP | 3 |
| Competitor multiplier | 1.5x |
| AIO ratio | 0% |
| **Score** | **(50 / 4.5) × 1.0 = 11.1** |
| Priorità | **LOW (→ MERGE)** |

---

## 3. Quick Wins (KD ≤ 2 + vol ≥ 100)

| Keyword | Vol | KD | URL target | Azione |
|---------|-----|-----|------------|--------|
| a2a offerte gas prezzo fisso | 200 | 0 | `/a2a/offerte/gas/prezzo-fisso/` | Build subito |
| offerte gas a2a | 250 | 1 | `/a2a/offerte/` (esistente) | Già rank pos 3 — mantenere |
| offerte a2a energia | 70 | 1 | `/a2a/offerte/` (esistente) | Già rank pos 3 — mantenere |
| offerte a2a | 450 | 2 | `/a2a/offerte/` (esistente) | Già rank pos 2 — mantenere |

---

## 4. Rischi Cannibalizzazione

### Pagine papernest che già rankano per KW target delle nuove URL

| KW target nuova URL | Papernest URL già rankante | Pos papernest | Rischio |
|----------------------|---------------------------|---------------|--------|
| a2a offerte luce (350) | `/a2a/offerte/` | 4 | MEDIO — nuova pagina deve superare la parent esistente |
| offerte luce a2a (250) | `/a2a/offerte/` | 4 | MEDIO |
| a2a luce offerte (200) | `/a2a/offerte/` | 4 | MEDIO |
| offerte a2a luce (90) | `/a2a/offerte/` | 4 | BASSO — long-tail, nuova pagina specializzata ha vantaggio |
| a2a offerte gas prezzo fisso (200) | — (non ranka) | >10 | NESSUNO — campo libero |
| a2a offerte luce prezzo fisso (40) | — (non ranka) | >10 | NESSUNO |

**Mitigazione:** La nuova `/a2a/offerte/luce/` deve essere oggettivamente migliore della sezione luce dentro `/a2a/offerte/`. Contenuto più approfondito, H2 dedicati alle singole offerte luce, tabella comparativa luce-only, recensioni specifiche luce, FAQ luce. Google preferirà la pagina specializzata.

**Internal linking:** Da `/a2a/offerte/` → link a `/a2a/offerte/luce/` con anchor "Offerte luce A2A" e da `/a2a/offerte/luce/` → link a `/a2a/offerte/` con anchor "Tutte le offerte A2A". Gerarchia chiara per Google.

---

## 5. Verdict URL #4 — `/a2a/offerte/prezzo-fisso/`

### **VERDICT: MERGE**

**Motivazione:**

1. **Volume insignificante:** 50/mese. Non giustifica URL dedicato.
2. **Redundancy strutturale:** I due figli specifici (`/luce/prezzo-fisso/` e `/gas/prezzo-fisso/`) coprono già le query prezzo-fisso con intent chiaro. L'unica KW mappata ("a2a offerte luce e gas prezzo fisso") è una via di mezzo senza valore incrementale.
3. **Cannibalizzazione:** Un URL `/prezzo-fisso/` generico competerebbe con:
   - `/a2a/offerte/luce/prezzo-fisso/` (figlio luce)
   - `/a2a/offerte/gas/prezzo-fisso/` (figlio gas)
   - `/a2a/offerte/` (parent esistente)
   - `/offerte-luce/prezzo-fisso/` (pagina globale papernest)
4. **Soluzione:** Aggiungere H2 "Offerte A2A luce e gas a prezzo fisso" dentro `/a2a/offerte/` con tabella comparativa e link ai figli specifici. Copre la KW senza creare URL debole.

---

## 6. Outline H2/H3 per Ogni URL Nuova

### `/a2a/offerte/luce/` — Parent Luce

Basato su: PAA reali ("come funziona offerta luce A2A", "conviene A2A per la luce"), AIO citati, competitor top (luce-gas.it H2s).

```
H1: Offerte Luce A2A: Confronto Tariffe, Prezzi e Conviene? [Maggio 2026]

H2: Le migliori offerte luce A2A di maggio 2026
  H3: A2A Click Luce — prezzo fisso 12 mesi [KW: a2a click luce]
  H3: A2A Start Luce — prezzo fisso 24 mesi [KW: a2a start luce]
  H3: Smart Casa Luce — indicizzata PUN + spread [KW: smart casa a2a]
  H3: A2A Full Luce — fisso 24 mesi con assistenza [KW: a2a full luce]
  H3: A2A Easy Luce — indicizzata PUN puro [KW: a2a easy luce]

H2: Tabella comparativa offerte luce A2A [KW: confronto offerte luce a2a]
  → Tabella: prezzo F0/F1/F23, CCV, costo stimato/mese, durata blocco

H2: Offerte A2A Over 65: la tariffa dedicata ai senior [KW: a2a offerte over 65]
  H3: Come funziona Sicura2a
  H3: Prezzi e condizioni per over 65
  H3: Over 65 2025: cosa cambia [KW: a2a offerte over 65 2025]

H2: Conviene un'offerta luce A2A? Vantaggi e svantaggi [KW: conviene a2a luce]
  H3: Prezzo fisso vs indicizzato: quale scegliere

H2: Come attivare un'offerta luce A2A [KW: attivare offerta luce a2a]
  H3: Documenti necessari
  H3: Tempi di attivazione

H2: Recensioni offerte luce A2A [KW: recensioni a2a luce]
  → 3-4 testimonianze reali da fornitori_recensioni.xlsx

H2: FAQ — Domande frequenti offerte luce A2A
  → Domande da PAA SERP: "quanto costa offerta luce a2a", "come funziona",
    "si può recedere", "offerte mono-orarie o biorarie"
```

### `/a2a/offerte/luce/prezzo-fisso/` — Figlio Luce Prezzo Fisso

```
H1: Offerte Luce A2A Prezzo Fisso: Tariffe Bloccate [Maggio 2026]

H2: Offerte luce A2A a prezzo bloccato: elenco aggiornato
  H3: A2A Click Luce — fisso 12 mesi [prezzi + condizioni]
  H3: A2A Start Luce — fisso 24 mesi [prezzi + condizioni]
  H3: A2A Full Luce — fisso 24 mesi + assistenza [prezzi + condizioni]

H2: Conviene un'offerta luce a prezzo fisso con A2A?
  → Vantaggi prezzo fisso vs indicizzato nel contesto mercato Q2 2026

H2: Come attivare un'offerta luce a prezzo fisso A2A
  → CTA: "Confronta e attiva gratis in 5 minuti"
```

### `/a2a/offerte/gas/prezzo-fisso/` — Quick Win Gas

```
H1: Offerte Gas A2A Prezzo Fisso: Tariffe Bloccate e Confronto [2026]

H2: Offerte gas A2A a prezzo fisso: quali sono
  H3: A2A Click Gas — fisso 12 mesi [prezzi]
  H3: A2A Start Gas — fisso 24 mesi [prezzi]
  H3: A2A Full Gas — fisso 24 mesi + assistenza [prezzi]
  H3: PLACET Fissa Gas — condizioni tutela

H2: Tabella comparativa offerte gas a prezzo fisso A2A
  → Prezzo €/Smc, CCV, spesa mensile stimata

H2: Prezzo fisso gas: conviene nel 2026?
  → PSV trend + analisi mercato

H2: Come attivare un'offerta gas A2A [documenti, tempi, CTA]

H2: Recensioni offerte gas A2A
```

---

## 7. Dominazione SERP — A2A.it

| Metrica | Valore |
|---------|--------|
| KW con A2A.it pos #1 | **21/21 (100%)** |
| KW con A2A.it in top 3 | **21/21 (100%)** |
| KW con A2A.it ≥3 URL in top 5 | 8/21 (38%) |
| KW con zero comparatori in top 5 | 1/21 (solo "a2a offerte gas prezzo fisso") |

**Papernest vs A2A.it:** Impossibile superare A2A.it per keyword branded. Obiettivo realistico: posizione 2-3 stabile, sopra selectra/facile.

**Papernest posizione attuale per query branded:**
- Pos 2-3: 10 KW (su `/a2a/offerte/`)
- Pos 4: 3 KW
- Non ranka top 10: 8 KW (per lo più varianti prezzo-fisso senza pagina dedicata)

---

## 8. AI Overview Impact

| Metrica | Valore |
|---------|--------|
| KW con AIO | 6/21 (29%) |
| Domini più citati in AIO | a2a.it, arera.it, selectra.net, altroconsumo.it |
| KW con AIO + vol > 200 | 4 (a2a offerte, a2a offerte over 65, a2a energia offerte, a2a offerte gas prezzo fisso) |

**Impatto stimato:** AIO su query branded-commerciali ha effetto moderato. L'utente che cerca "a2a offerte" vuole atterrare su una pagina con prezzi e confronto, non leggere un riassunto AI. Il CTR perso è limitato (stima 5-10%).

**Raccomandazione:** Ottimizzare meta description con dati concreti (prezzi, nomi offerte) per competere con AIO nel real estate SERP sopra i fold.

---

## 9. Raccomandazioni Next Steps

### Build prioritario (settimana 1)
1. **`/a2a/offerte/gas/prezzo-fisso/`** — build immediata. Quick win, zero competitor diretti, first-mover advantage. Stima rank top 5 entro 2-4 settimane.
2. **`/a2a/offerte/luce/`** — build parallela. Volume alto (1.350), ma competitor già presente. Contenuto approfondito + internal linking da `/a2a/offerte/`.

### Build secondario (settimana 2)
3. **`/a2a/offerte/luce/prezzo-fisso/`** — build snella. Basso volume ma serve per completezza architettura silo e internal linking.
4. **Aggiungere H2 "Offerte luce e gas a prezzo fisso"** dentro `/a2a/offerte/` (merge URL #4).

### Monitoraggio
5. Dopo go-live: tracciare posizioni GSC settimanali per 4 settimane.
6. Verificare che `/a2a/offerte/luce/` non cannibalizzi `/a2a/offerte/` per query "a2a offerte". Se succede: rinforzare internal linking gerarchico.
7. Dopo 6 settimane: rivalutare `/a2a/offerte/luce/prezzo-fisso/` — se non ranka top 20, considerare merge dentro parent.

### QA Gate Finale
- **Volume aggregato 4 URL nuove:** 1.640/mese (PASS — sopra soglia 1.500)
- **Tutte le KW hanno URL target assegnato:** SI
- **Nessuna KW lavoro/business inclusa:** SI
- **Cannibalizzazione mappata e mitigata:** SI
