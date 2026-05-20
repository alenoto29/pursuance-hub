# Page Checker Report — Eni Plenitude Numero Verde

**URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/

**Data analisi:** 2026-05-20

---

## Contenuto estratto

### Numeri di telefono

| Canale | Numero | Note |
|--------|--------|------|
| Gratuito (fisso) | 800.900.700 | Gratuito da rete fissa |
| Mobile | 02.444.141 | Costo secondo piano tariffario |
| Dall'estero | +39 02.444.141 | |
| Antitruffe | 800.689.829 | Per segnalare chiamate sospette |
| Imprese/Condomini (fisso) | 800.900.400 | |
| Imprese/Condomini (mobile/estero) | 02.444.130 | |

### Orari servizi

- **Servizi commerciali:** Lun–Sab, 8:00–20:00 (festivi esclusi)
- **Autolettura:** Tutti i giorni, 6:00–24:00
- **Call center chiuso:** Domeniche e fasce notturne (20:00–09:00)

### Operazioni rapide

| Operazione | Canale |
|-----------|--------|
| Voltura | 800.900.700 o 02.444.141 |
| Autolettura (gas/luce) | 800.900.700 o 02.444.141 |
| Rateizzazione | Non disponibile via telefono; usare app o area clienti |
| Morosità | 800.900.700 (recente) / verificare bollettino per agenzia esterna |
| Guasti luce/gas | Contattare distributore locale (numero su bollettino, es. 803.500 per E-Distribuzione) |

### Accesso operatore

- **Assistente virtuale:** Lucilla risponde prima
- **Suggerimento:** Selezionare "non ancora cliente" → "interessato a fornitura luce/gas" → collegamento a operatore umano

### Migliori orari per chiamare

| Giorno | Fasce consigliate |
|--------|-------------------|
| **Sabato** | Tutti gli orari di apertura = Ottimale |
| **Lun–Ven** | 12:00–14:00 e 14:00–16:00 = Ottimale |
| **Da evitare** | Mattine del lunedì (Dubbia/basso) |

### Protezione truffe

- **Verifica chiamate:** eniplenitude.com/info/telefonate-sospette
- **Segnalazione truffe:** 800.689.829 o via chat
- **Operatori reali:** Si identificano chiaramente; non chiedono denaro contante né minacciano distacchi immediati

### Canali digitali

| Canale | Riferimento |
|--------|-------------|
| Area clienti (My Eni) | eniplenitude.com/my-eni |
| App Android | Google Play Store |
| App iOS | App Store |
| PEC (Reclami) | servizio.clienti@pec.eniplenitude.com |
| PEC (Consumo) | clienti@pec.eniplenitude.com |
| Posta ordinaria | Casella Postale 71 – 20068 Peschiera Borromeo (MI) |
| Sede legale | Via Giovanni Lorenzini 4, 20139 Milano |
| Stampa/Azionisti | ufficio.stampa@eni.com |

### Funzionalità self-service

Tramite **My Eni** o **Plenitude App** (24/7):
- Visualizza/scarica bollettini PDF
- Invia letture contatore
- Monitora consumi
- Aggiorna contatti personali

### Segnali di allarme truffa

Eni Plenitude **mai**:
- Chiede pagamenti in contanti a domicilio
- Minaccia distacco immediato via telefono
- Richiede codici POD/PDR per verifica fatturazione

In caso di sospetto frode, terminare la chiamata immediatamente e verificare tramite canali ufficiali.

---

## Analisi token — Stime indicative

> **Nota:** Token stimati basati su tassi medi di tokenizzazione per testo italiano (1 token ≈ 4 caratteri per inglese, ≈ 3-4 caratteri per italiano). Valori reali variano secondo modello e configurazione API.

### Pipeline analisi completa (senza caveman)

| Passaggio | Input tokens (stima) | Output tokens (stima) |
|-----------|----------------------|------------------------|
| WebFetch + prompt analisi struttura | ~1.200 | ~400 |
| WebFetch + prompt estrazione completa | ~1.200 | ~800 |
| Synthesys output finale | ~2.000 | ~1.500 |
| **Totale** | **~4.400** | **~2.700** |

### Pipeline analisi completa (con caveman mode)

| Passaggio | Input tokens (stima) | Output tokens (stima) |
|-----------|----------------------|------------------------|
| WebFetch + prompt analisi struttura | ~1.200 | ~350 (-12%) |
| WebFetch + prompt estrazione completa | ~1.200 | ~700 (-12%) |
| Synthesys output caveman | ~2.000 | ~1.100 (-27%) |
| **Totale** | **~4.400** | **~2.150** |

### Risparmio stimato

| Metrica | Senza caveman | Con caveman | Risparmio |
|---------|---------------|-------------|-----------|
| Output tokens totali | ~2.700 | ~2.150 | ~20% |
| Input tokens | ~4.400 | ~4.400 | 0% |

---

## Note metodologiche

- Input tokens invariati: caveman colpisce solo output, non input
- Risparmio output calcolato su riduzione logiche: frasi più corte, less articles, frammenti
- Stime conservative: range effettivo ±15% secondo modello
- Per misurazioni precise: instrumentare API con parametri `usage` restituiti da Anthropic SDK