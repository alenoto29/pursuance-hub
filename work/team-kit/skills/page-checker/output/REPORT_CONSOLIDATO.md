# Page Checker — Report Consolidato (5 pagine)

**Data analisi**: 2026-04-16

## Panoramica

| # | URL | Verdetto | Critici | Medi | Bassi | Score IT |
|---|-----|----------|---------|------|-------|----------|
| 1 | `/offerte-luce-gas/` | Fix necessari ⚠ | 3 | 6 | 4 | 4/5 |
| 2 | `/offerte-green/` | Fix necessari ⚠ | 2 | 5 | 4 | 3/5 |
| 3 | `/offerte-luce/biorarie/` | Fix necessari ⚠ | 2 | 5 | 3 | 4/5 |
| 4 | `/offerte-luce-gas/seconda-casa/` | Fix necessari ⚠ | 2 | 5 | 4 | 3/5 |
| 5 | `/offerte-luce-gas/giovani/` | Fix necessari ⚠ | 2 | 5 | 4 | 3/5 |

**Nessuna pagina pubblicabile as-is.** Tutte richiedono fix.

---

## Problemi Ricorrenti (cross-pagina)

### 1. Prezzi Octopus Fissa 12M obsoleti (3 pagine)
Presente su: offerte-luce-gas, offerte-green, seconda-casa
- Luce: pagina dice 0,121-0,1232 €/kWh → fonti aprile 2026: **0,132 €/kWh**
- Gas: pagina dice 0,365-0,475 €/Smc → fonti aprile 2026: **0,54 €/Smc** (+48%)
- **Severita: CRITICO** — invalida confronti

### 2. Spread Sorgenia discordanti (3 pagine)
Presente su: offerte-luce-gas, offerte-green, seconda-casa
- Luce: pagina 0,007 vs fonti 0,006 €/kWh
- Gas: pagina 0,055 vs fonti 0,050 €/Smc
- **Severita: Medio** — da verificare su scheda contrattuale

### 3. Orari servizio papernest errati (tutte)
Pagine dicono: Lun-Ven 9:00-20:00, Sab 9:00-17:00
Pagina contatti ufficiale: Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30
- **Severita: Medio**

### 4. Prezzi senza data di validita esplicita (tutte)
Nessuna pagina ha disclaimer "prezzi aggiornati al [data]" accanto a tabelle/card.
- **Severita: Medio**

### 5. Stime mensili senza profilo consumo dichiarato (4 pagine)
Stime tipo "51 €/mese" senza dire kWh/anno e Smc/anno usati.
- **Severita: Medio**

---

## Finding Critici per Pagina

### 1. `/offerte-luce-gas/` — 3 critici
| Problema | Dettaglio |
|----------|-----------|
| **Acea Sprint Web spread errati** | Luce: PUN+0,004 → reale PUN+0,007. Gas: PSV+0,011 → reale PSV+0,023. Classifica #2 potrebbe cambiare |
| **E.ON ChiaraGas prezzo gas 0,02 €/Smc** | Irrealisticamente basso (tutelato ~0,42). Probabile errore: e' lo spread, non il prezzo. Stima 58,43€ fuorviante |
| **Octopus prezzi obsoleti** | Vedi sopra |

Extra medio: FAQ #5 e #9 dicono "aprile 2025" su pagina aggiornata aprile 2026.

### 2. `/offerte-green/` — 2 critici
| Problema | Dettaglio |
|----------|-----------|
| **Octopus luce obsoleto** | 0,1232 vs 0,132 €/kWh (7% di scarto) |
| **Octopus gas obsoleto** | 0,365 vs 0,54 €/Smc (48% di scarto) |

Extra medio: Edison bonus "150€" → fonti dicono 160€. Ripetizione concettuale "ridurre impatto ambientale" 3x.

### 3. `/offerte-luce/biorarie/` — 2 critici
| Problema | Dettaglio |
|----------|-----------|
| **NeN "Flex Bioraria" non esiste** | NeN offre SOLO monorarie. Intera riga tabella con prezzi F1/F23 e' un dato falso |
| **Engie PLACET non domestici in pagina domestica** | Offerta B2B + F1=F23=0,429 (monoraria di fatto). Non pertinente |

Extra medio: Enel Fix Web mostra "Offerta non disponibile" per F23 senza spiegazione. 3 H2 consecutivi "Come...".

### 4. `/offerte-luce-gas/seconda-casa/` — 2 critici
| Problema | Dettaglio |
|----------|-----------|
| **Edison Dynamic spread luce errato** | Pagina: 0,017 → fonti: 0,014 €/kWh |
| **Unita misura tabella sbagliate** | "2.7 kWh" → deve essere "2.700 kWh/anno". Errore su tutte le righe |

Extra medio: H3 "Top 5 offerte luce green del **2025**" su pagina 2026. "Davvero" in 4 heading su 9.

### 5. `/offerte-luce-gas/giovani/` — 2 critici
| Problema | Dettaglio |
|----------|-----------|
| **NeN "Offerta Dieci Dual" non esiste** | NeN Dieci e' solo luce, non dual. Informazione errata nel bullet intro |
| **Prezzo NeN Dieci obsoleto** | Pagina: 0,12 €/kWh + 10€/mese → fonti: 0,106 €/kWh + 9,50€/mese |

Extra medio: Promo "3 mesi Sky+Netflix" probabilmente scaduta (ultima conferma marzo 2025). CGN+EYCA: non specifica limite 30 anni per Europa.

---

## Qualita Italiano — Pattern comuni

| Segnale | Pagine coinvolte |
|---------|-----------------|
| Frasi troppo corte, sotto benchmark Paisa | green, seconda-casa, giovani |
| Pochi connettori, testo choppy | green, seconda-casa, giovani |
| Punto e virgola quasi assente | tutte |
| Filler AI ("in un contesto in continua evoluzione", "e fondamentale ricordare") | offerte-luce-gas, seconda-casa, giovani |
| Ripetizioni concettuali | green (3x "ridurre impatto"), seconda-casa (5x "davvero") |
| Sezioni FAQ thin content | green (3 FAQ, 1 riga ciascuna), giovani |

---

## Top 10 Fix Prioritari (cross-pagina)

| # | Severita | Fix | Pagine |
|---|----------|-----|--------|
| 1 | CRITICO | Aggiornare tutti i prezzi Octopus Fissa 12M (luce+gas) | 3 pagine |
| 2 | CRITICO | Correggere E.ON ChiaraGas prezzo gas (0,02 → valore reale) | offerte-luce-gas |
| 3 | CRITICO | Correggere spread Acea Sprint Web (luce+gas) | offerte-luce-gas |
| 4 | CRITICO | Rimuovere NeN "Flex Bioraria" (non esiste) | biorarie |
| 5 | CRITICO | Rimuovere/correggere NeN "Dieci Dual" (non esiste) + prezzo obsoleto | giovani |
| 6 | CRITICO | Correggere unita misura tabella ("2.7 kWh" → "2.700 kWh/anno") | seconda-casa |
| 7 | MEDIO | Aggiornare orari servizio papernest su tutte le pagine | tutte |
| 8 | MEDIO | Aggiungere data validita/disclaimer prezzi | tutte |
| 9 | MEDIO | Verificare spread Sorgenia (luce+gas) su scheda contrattuale | 3 pagine |
| 10 | MEDIO | Aggiornare FAQ "aprile 2025" e H3 "2025" | offerte-luce-gas, seconda-casa |

---

## Report singoli

- [offerte-luce-gas.md](offerte-luce-gas.md)
- [offerte-green.md](offerte-green.md)
- [biorarie.md](biorarie.md)
- [seconda-casa.md](seconda-casa.md)
- [giovani.md](giovani.md)
