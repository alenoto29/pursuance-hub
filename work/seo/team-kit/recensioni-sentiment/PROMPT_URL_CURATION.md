# Prompt URL curation — Kimi 2.6 / DeepSeek 4 Pro

> Task LUNGO ma a basso impatto reasoning. Solo ricerca + curation di URL.
> Niente estrazione contenuti, niente cleaning, niente cluster. Output = lista URL.

---

## Perché questo task

Kimi/DeepSeek hanno fallito su scraping commenti (mislabeling 70-90%, regola REGOLA 1 violata).
**Cambio strategia**: invece di chiedere a loro di estrarre commenti, chiediamo solo gli **URL dei thread/video** dove i commenti vivono.
Poi Claude (locale) scaricherà i commenti via Apify Reddit scraper (passando direttamente le URL invece di fare search → costo Apify minore + zero mislabel).

Vantaggi:
- LLM non deve filtrare/dedupare commenti (zero mislabel possibile)
- Costo Apify ridotto: Apify cerca dataset → riceve URL → scarica solo quei thread
- Task delegabile lungo, low-reasoning → consuma poche capacità Kimi/DeepSeek

---

## Prompt (copia-incolla integrale)

```
Sei un agente di RICERCA URL. Lavori dentro:

  PATH: ~/Desktop/pursuance-hub/work/seo/recensioni-sentiment/

PRIMA DI INIZIARE leggi (in ordine):
  1. work/seo/recensioni-sentiment/CLAUDE.md
  2. work/seo/recensioni-sentiment/config.json
  3. work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx (sheet OCTOPUS = qualità target)

═══════════════════════════════════════════════════════
TASK
═══════════════════════════════════════════════════════

Per ogni fornitore in `config.json` (escludi enel, plenitude, iren, octopus,
dolomiti — già coperti), trova URL di:

  - Thread Reddit dove il fornitore è discusso
  - Video YouTube dove il fornitore è recensito/menzionato

NON estrarre commenti. NON scaricare contenuti. SOLO URL.

═══════════════════════════════════════════════════════
FORNITORI TARGET (8)
═══════════════════════════════════════════════════════

  sorgenia, edison, acea, a2a, hera, estra, illumia, octopus

NB: octopus incluso anche se in MAIN — sempre utile avere thread aggiuntivi
per cross-referenza qualità.

═══════════════════════════════════════════════════════
REGOLA QUALITÀ (HARD)
═══════════════════════════════════════════════════════

URL valido SE E SOLO SE:
  1. Nome del fornitore appare nel TITOLO del thread/video (case-insensitive)
     OPPURE
  2. Nome del fornitore appare nei PRIMI 3 commenti del thread/video
     (verifica scrollando la pagina, max 1 minuto per URL)

Negative keywords (escludi se TITOLO contiene):
  - acea: "Acea Ato", "Acea acqua", "Acea Ambiente"
  - a2a: "A2A Ambiente", "A2A Calore", "A2A azioni"
  - hera: "Hera Ambiente", "Hera rifiuti"
  - edison: "Thomas Edison", "Edison Park", "Edison NJ", "Edison electric (US)"
  - octopus: "Octopus deploy", "octopus pesce"

═══════════════════════════════════════════════════════
RICERCHE DA ESEGUIRE
═══════════════════════════════════════════════════════

Per ogni fornitore, esegui queste 7 query (sostituisci {f} = nome):

REDDIT:
  site:reddit.com "{f}" recensione
  site:reddit.com "{f}" bolletta
  site:reddit.com "{f}" "mi trovo"
  site:reddit.com "{f}" assistenza
  site:reddit.com "{f}" "passato a"
  site:reddit.com "{f}" "ho cambiato"
  site:reddit.com "{f}" opinioni

YOUTUBE:
  site:youtube.com "{f}" recensione
  site:youtube.com "{f}" opinioni
  "{f} recensione 2025" site:youtube.com
  "{f} bolletta" site:youtube.com
  "miglior fornitore luce 2025" site:youtube.com
  "fornitori energia confronto" site:youtube.com
  "passare a {f}" site:youtube.com

Anche da grandi siti italiani con commenti pubblici se trovi:
  "alfemminile.com {f}", "soldissimi.it {f}", "daidegas.com {f}"

Subreddit italiani target (cerca thread dentro):
  r/italy, r/ItaliaPersonalFinance, r/finanzapersonale, r/bollette,
  r/sfoghi, r/casa_italia, r/Roma, r/Milano, r/Bologna, r/Torino,
  r/Napoli, r/Firenze, r/InfoItaly, r/it_italy

═══════════════════════════════════════════════════════
OUTPUT — UN SOLO CSV
═══════════════════════════════════════════════════════

Path: `work/seo/recensioni-sentiment/external_scraping/url_curation_{TUO_NOME}.csv`
Sostituisci `{TUO_NOME}` con `kimi` o `deepseek` a seconda del modello che gira.

Schema CSV (UTF-8, virgola, escape ""):

  supplier,source_type,url,title,est_n_comments,relevance,notes

CAMPI:
  supplier        → chiave da config.json (sorgenia | edison | acea | a2a | hera |
                    estra | illumia | octopus)
  source_type     → reddit | youtube | forum (uno dei tre)
  url             → URL completo, accessibile pubblicamente, no parametri tracking
                    (rimuovi `?utm_source`, `?ref`, ecc.)
                    Reddit: usa formato `https://www.reddit.com/r/SUB/comments/ID/SLUG/`
                    YouTube: usa formato `https://www.youtube.com/watch?v=ID`
  title           → titolo del thread/video, raw, no troncamento
  est_n_comments  → numero stimato di commenti (intero, da pagina)
                    Se ignoto: 0
  relevance       → high | mid | low
                    high = supplier nel titolo + thread interamente sul tema
                    mid  = supplier nel titolo ma thread comparativo (più fornitori)
                    low  = supplier solo nei commenti (no titolo)
  notes           → breve nota se serve (es. "thread pinned", "video di Andrea
                    Galeazzi", "post commentato 80+ volte"). Max 100 char.
                    Vuoto se non rilevante.

ESEMPI BUONI:

  sorgenia,reddit,https://www.reddit.com/r/bollette/comments/1qwjxuj/perche_sorgenia/,Perché Sorgenia? Recensione dopo 6 mesi,42,high,thread interamente su esperienza sorgenia
  edison,youtube,https://www.youtube.com/watch?v=Afc6Pwei9As,Confronto fornitori energia 2025: chi conviene oggi,156,mid,Edison citato in titolo + commenti
  hera,forum,https://www.daidegas.com/threads/hera-comm-disservizi.123456,Hera Comm disservizi 2025,18,high,forum italiano specializzato

ESEMPI CATTIVI (NON SCRIVERE):

  edison,reddit,...,"How Thomas Edison invented the lightbulb",...   ← negative kw
  sorgenia,youtube,...,"Best energy provider review",...              ← supplier solo nei commenti senza menzione titolo (a meno tu verifichi i primi 3 commenti)

═══════════════════════════════════════════════════════
TARGET QUANTITATIVO
═══════════════════════════════════════════════════════

PER FORNITORE: 10-20 URL Reddit + 10-15 URL YouTube + opzionali forum.
TOTALE atteso: ~150-250 URL su 8 fornitori.

PROFONDITÀ:
  - Distribuisci URL nel tempo (2024-2025-2026), non solo ultime settimane
  - Diversifica fonti: NON più di 5 URL da stesso subreddit per fornitore
  - Skip thread già morti (zero commenti) o solo bot

DEDUP:
  - Prima di scrivere: carica CSV esistente (se esiste già da run precedente)
    e skippa duplicati su `url`.
  - Stesso thread postato in piattaforme diverse (Reddit + tweeted) → tieni
    solo Reddit.

═══════════════════════════════════════════════════════
REGOLE INVIOLABILI
═══════════════════════════════════════════════════════

1. **NON estrarre commenti**. Solo URL + titolo.
2. **NON modificare** `MAIN SCRAPING RECENSIONI.xlsx` o altri CSV in
   `external_scraping/{supplier}.csv`. Tu scrivi SOLO il file
   `url_curation_{TUO_NOME}.csv` separato.
3. **NON inventare URL**. Verifica ogni URL aprendolo (anche solo head request).
4. **Append only** sul tuo file. Mai sovrascrivere.
5. **Una riga = un URL**. Niente raggruppamenti o annidamenti.
6. **Brand confusion zero tolerance**: se il titolo matcha negative keywords →
   skip (non includere "to verify" o simili).

═══════════════════════════════════════════════════════
OUTPUT FINALE — REPORT
═══════════════════════════════════════════════════════

Quando finisci, scrivi `external_scraping/REPORT_URL_{TUO_NOME}.md`:

  # URL curation — {data} — {modello}

  ## Volume per fornitore
  | Supplier | Reddit | YouTube | Forum | Totale | High | Mid | Low |
  | sorgenia | 12 | 8 | 1 | 21 | 15 | 5 | 1 |
  | ...

  ## Subreddit più produttivi
  - r/bollette: 32 URL
  - r/ItaliaPersonalFinance: 18 URL
  - ...

  ## Note metodologiche
  - Fornitori con bassa visibilità (motivare)
  - Pagine FB private rilevate (segnala anche se non scrapate)
  - Tempo totale impiegato

═══════════════════════════════════════════════════════
INIZIA
═══════════════════════════════════════════════════════

1. Leggi i 3 file riferimento.
2. Inizia da `dolomiti` (gap massimo, era 0). Se non trovi >5 URL, segnala
   subito visibilità bassa.
3. Procedi: dolomiti → estra → sorgenia → acea → edison → illumia → hera →
   octopus.
4. Salva CSV man mano (ogni 20 URL).
5. Quando tutti i fornitori coperti → scrivi REPORT e segnala "DONE".

CHECK FINALE auto-validazione:
- 100% delle righe ha url valido (no spazi, no caratteri strani)
- 100% delle righe ha source_type valido
- 100% delle righe ha relevance valido
- 0% righe con negative keyword nel titolo (dovuto a SKIP regola)
```

---

## Cosa farò io (Claude) con questi URL

1. Carico il CSV `url_curation_{kimi|deepseek}.csv`
2. Filtro `relevance != 'low'` (manteniamo high + mid)
3. Per ogni URL Reddit, lo passo a Apify `trudax/reddit-scraper-lite` con `startUrls=[...]` invece di `searches=[...]` → scarica solo i commenti di quei thread, niente search engine pages → meno credito
4. Per ogni URL YouTube, estraggo `video_id` e uso YT Data API (free quota 10k unit/day) per fetch commenti
5. Cleaning con `06_clean.py` (filtri lang/length/supplier mention/dedup)
6. Append a MAIN xlsx tramite Gate QA umana

**Risparmio Apify atteso**: search → URL costa ~30% del totale per actor; saltando questo step → 30% risparmio sui 5 fornitori sotto target.
