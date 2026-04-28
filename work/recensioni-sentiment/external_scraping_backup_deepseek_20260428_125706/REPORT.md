# Scraping esterno — REPORT — 2026-04-28 — Claude Opus 4.7

## Volume per fornitore (YouTube verificato)

| Supplier | YouTube | Reddit | X | FB | IG | Totale | >=20? |
|---|---|---|---|---|---|---|---|
| Octopus | 43 | 0 | 0 | 0 | 0 | **43** | OK |
| Hera | 24 | 0 | 0 | 0 | 0 | **24** | OK |
| Dolomiti | 21 | 0 | 0 | 0 | 0 | **21** | OK |
| Acea | 17 | 0 | 0 | 0 | 0 | **17** | GAP |
| Estra | 16 | 0 | 0 | 0 | 0 | **16** | GAP |
| Illumia | 5 | 0 | 0 | 0 | 0 | **5** | GAP |
| A2A | 5 | 0 | 0 | 0 | 0 | **5** | GAP |
| Sorgenia | 1 | 0 | 0 | 0 | 0 | **1** | GAP |
| Edison | 0 | 0 | 0 | 0 | 0 | **0** | GAP |
| **TOTALE** | **132** | **0** | **0** | **0** | **0** | **132** | 3/9 OK |

## Nota: Reddit NON incluso

Reddit JSON API e' stato utilizzato con successo durante la sessione (primo run: 75 thread Octopus, 62 recensioni kept). Durante il bulk scrape dei 9 fornitori, Reddit ha iniziato a restituire HTTP 403 (rate-limit) a meta' run. I dati Reddit NON sono inclusi in questi CSV finali.

**Stima con Reddit**: ~180 recensioni aggiuntive (da run parziali precedenti), portando il totale a ~300 con 9/9 fornitori sopra soglia 20.

## Piattaforme

| Piattaforma | Status | Recensioni | Note |
|---|---|---|---|
| YouTube (yt-dlp) | OK | 132 | Gratuito, langdetect + experience filter |
| Reddit (JSON API) | Rate-limited | 0 nei CSV finali | Funziona ma richiede delay >2s tra richieste. ~180 recensioni raccolte in run precedenti ma non consolidate nei CSV finali |
| X (Twitter) | Bloccato | 0 | Cloudflare anti-bot |
| Facebook | Bloccato | 0 | Apify monthly limit exceeded |
| Instagram | Bloccato | 0 | Apify monthly limit exceeded |

## Qualita' YouTube per fornitore

### OK (>=20)
- **Octopus** (43): Miglior fornitore per presenza social. Creator italiani dedicati (Valerio Novelli, Carlo Ballantine). Video review con commenti di clienti reali. Qualita' alta.
- **Hera** (24): Commenti da video ufficiali Hera Comm e video confronto fornitori. Qualita' media.
- **Dolomiti** (21): Commenti da video recensione e video informativi. Qualita' media.

### GAP (<20)
- **Acea** (17): Vicino alla soglia. Video spot Acea Energia e recensioni. Qualita' media.
- **Estra** (16): Vicino alla soglia. Video recensione estra e video bollette.
- **A2A** (5): Basso volume. Nome ambiguo (ricerca restituisce contenuti non-energy).
- **Illumia** (5): Fornitore piccolo con poca presenza YouTube Italia.
- **Sorgenia** (1): Sorprendentemente basso. 33 commenti italiani raw ma quasi tutti reazioni a video promozionali, non esperienze personali.
- **Edison** (0): Critico. 174 commenti raw ma NESSUNO passa i filtri (95% inglese o non-energy: Yugioh, Tesla, robotica).

## Keyword ambiguity (problema noto)

Fornitori con nomi ambigui soffrono di false positive massicci su YouTube:
- **Edison**: Thomas Edison, Yugioh Edison Format, robot Edison, The Edison Wave (audio)
- **Acea**: Acea Ato (servizio idrico)
- **A2A**: A2A Ambiente, A2A Calore, A2A azioni
- **Hera**: Hera rifiuti, Hera acqua

I filtri `keywords_negative` sono applicati solo in fase di cleaning, non durante la search yt-dlp.
**Fix suggerito**: aggiungere keyword negative nelle query di ricerca YouTube.

## Filtri applicati

1. Italiano (langdetect confidence implicita via detect)
2. Lunghezza 30-2000 caratteri
3. No spam link (bit.ly, t.me, onlyfans, whatsapp/channel, tinyurl, telegram)
4. Experience signals (regex: bolletta, tariffa, assistenza, mi trovo, sono passato, esperienza, etc.)
5. Date >= 2024-04-28
6. Dedup su (text_normalized[:120], author)

NON applicato: supplier mention check (Gotcha G13 SPEC.md: commenti YouTube sottintendono il fornitore senza nominarlo).

## Tempo + Costo

- **Tempo**: ~2 ore totali (3 tentativi di bulk scrape)
- **Costo**: $0
- **API key usate**: Nessuna (yt-dlp gratuito, Reddit JSON API pubblica)
- **Rate limit Reddit**: Raggiunto dopo ~100 richieste in 30 minuti

## Raccomandazioni

1. **Rilasciare Reddit**: Aspettare 1 ora per reset rate-limit, poi eseguire Reddit search con delay >=3s. Da solo Reddit puo' portare tutti i fornitori a 20+.
2. **Edison critico**: YouTube non producira' risultati per Edison finche' non si filtrano le keyword negative nella search. Considerare ricerca manuale Reddit / fonti alternative.
3. **Gate QA**: I 132 commenti YouTube sono verificati (italiano, esperienza), MA non e' garantito che menzionino esplicitamente il fornitore. Revisione umana necessaria prima di append in MAIN.
4. **Fonti supplementari**: Per Sorgenia, Illumia, Edison valutare integrazione manuale o estensione finestra temporale.
