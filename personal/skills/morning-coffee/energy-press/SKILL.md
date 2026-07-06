---
name: energy-press
description: "Sub-skill morning-coffee (Sezione 8): rassegna stampa mercato energia italiano. News settore, ARERA, mosse competitor fornitori, menzioni papernest. Output ~350 parole con fonti datate."
---

# Energy Press — Rassegna stampa energia IT

Rassegna stampa giornaliera del mercato energia italiano. Sub-skill di morning-coffee (Sezione 8 "Rassegna stampa energia IT").

## Intent
- Obiettivo: Alessandro sa cosa è successo nel mercato energia IT nelle ultime 24-72h che impatta papernest e i suoi cluster fornitori
- Ottimizza per: rilevanza competitiva — mosse fornitori, regolazione ARERA, prezzi, news che cambiano la SERP o l'offerta
- Sacrifica: copertura globale energia — solo mercato retail italiano luce/gas
- Successo: Alessandro identifica 1 segnale azionabile (competitor, prezzo, regolazione) per il lavoro SEO/off-page
- Fallimento: comunicati stampa riciclati o news macro senza impatto sul suo lavoro

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Non è whale-press**: questa skill è competitive intelligence (ARERA, prezzi, fornitori). Per articoli stampa filtrati per outreach whale → `morning-coffee/whale-press/SKILL.md`

- **Comunicati spacciati per news**: PR aziendali fornitori non sono notizie → segnalare la fonte, distinguere fatto da marketing
- **Macro senza impatto**: prezzo gas TTF a livello europeo non cambia il lavoro SEO → tradurre sempre in "cosa significa per papernest/cluster"
- **Date vecchie**: news di settimane fa in cima a Google → solo ultimi 1-3 giorni (max 7 se topic caldo)
- **Competitor sbagliati**: focus sui fornitori dei cluster attivi (A2A, Eni, Sorgenia, Edison, Enel + quelli in `work/seo/operating-system/CLAUDE.md`)
- **ARERA rumore**: delibere continue, molte tecniche → tenere solo ciò che tocca prezzi tutelati/mercato libero/bonus retail

## Runtime Rules
1. **Finestra temporale**: ultimi 1-3 giorni (max 7 se topic rilevante secco). Ogni voce con data esplicita
2. **Fonti prioritarie**: QualEnergia, Staffetta Quotidiana, ARERA (arera.it/comunicati), Il Sole 24 Ore energia, siti ufficiali fornitori, Trovaprezzi/SosTariffe per offerte
3. **Cluster-aware**: leggere i cluster attivi da `work/seo/operating-system/CLAUDE.md` e privilegiare news su quei fornitori
4. **Filtro azionabilità**: ogni voce passa il test "questo cambia qualcosa nel lavoro SEO/off-page/offerte di Alessandro?"
5. **Mai inventare numeri/prezzi**: citare solo cifre con fonte. Se non c'è fonte, non includere la cifra
6. **Output**: ~350 parole, max 400

## Workflow

### 1. Context cluster
Leggere la tabella "Cluster status" in `work/seo/operating-system/CLAUDE.md` → lista fornitori prioritari del momento.

### 2. Ricerca (WebSearch parallele)
- `mercato energia luce gas Italia news` (ultimi 3 giorni)
- `ARERA delibera OR comunicato prezzi luce gas bonus` (ultimi 7 giorni)
- `[fornitori cluster: A2A Eni Sorgenia Edison Enel] offerta OR tariffa OR news` (ultimi 3 giorni)
- `papernest energia` (menzioni/brand, ultimi 7 giorni)

### 3. Filtro e selezione
- Scartare: macro pura senza impatto retail, PR senza notizia, news fuori finestra temporale
- Tenere: mosse competitor su offerte/prezzi, delibere ARERA retail, trend SERP energia, menzioni papernest
- Max 3-4 voci

### 4. Traduzione per il lavoro
Per ogni voce: impatto concreto su SEO/off-page/pagine offerta papernest + azione/monitoraggio se applicabile.

## Output
```
📰 Rassegna stampa energia IT

• **[Notizia]** (fonte, data)
  [Cosa è successo in 1-2 righe]
  → Impatto papernest/cluster: [specifico]
  → Azione/monitor: [se applicabile]

[3-4 voci, ~350 parole totali]
```

## QA Gates
- [ ] Ogni voce ha fonte + data (ultimi 1-7 giorni)
- [ ] Almeno 1 voce su un fornitore dei cluster attivi
- [ ] Nessun prezzo/cifra senza fonte
- [ ] Ogni voce tradotta in impatto sul lavoro di Alessandro
- [ ] Niente comunicato stampa spacciato per notizia senza segnalarlo
