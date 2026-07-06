# Prompt esterno — Scraping recensioni fornitori energia IT (Kimi 2.6 / DeepSeek 4 Pro)

> Da incollare in terminale (kimi-cli, deepseek-cli, o equivalente) eseguito **dentro** la cartella `pursuance-hub/`.
> Output atteso: un CSV per ogni fornitore in `work/seo/recensioni-sentiment/external_scraping/{supplier}.csv` che Claude poi pulisce e fonde in `MAIN SCRAPING RECENSIONI.xlsx`.

---

## Prompt (copia-incolla integrale)

```
Sei un agente di scraping/research approfondito. Lavori dentro questo repo:

  PATH: ~/Desktop/pursuance-hub/work/seo/recensioni-sentiment/

PRIMA DI INIZIARE leggi (in ordine, obbligatorio):
  1. work/seo/recensioni-sentiment/CLAUDE.md          → obiettivo + gold standard + gotchas
  2. work/seo/recensioni-sentiment/SPEC.md            → pipeline, decisioni, gates
  3. work/seo/recensioni-sentiment/config.json        → fornitori target + keywords positive/negative + FB page
  4. work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx (sheet OCTOPUS) → ESEMPIO QUALITÀ TARGET

Se hai accesso a skills/agent locali nel repo, valuta di usarli quando utili:
  - work/seo/skills/input-sanitizer/  → sanitizzazione testi raw (riusabile)
  - work/seo/skills/contract-checks/   → validation cross-progetto
  - personal/skills/skill-builder/ → solo se devi creare nuovo modulo
  - personal/skills/ROUTING.md     → mappa skill → trigger
Non sono obbligatori. Usa solo se davvero accelerano.

═══════════════════════════════════════════════════════
OBIETTIVO
═══════════════════════════════════════════════════════

Raccogliere recensioni REALI in italiano da utenti reali sui 9 fornitori energia indicati sotto.
≥ 30 recensioni/fornitore (target). Soft floor 20.
Le useremo per pagine SEO recensioni-fornitore su WordPress.

FORNITORI TARGET (9, da config.json sezione `suppliers`):
  sorgenia, edison, acea, a2a, hera, estra, illumia, dolomiti, octopus

Per Enel, Plenitude, Iren: SKIP (Fase 1 già chiusa, dati in MAIN xlsx).

═══════════════════════════════════════════════════════
QUALITÀ — TIPO DI COMMENTI CHE CERCHIAMO
═══════════════════════════════════════════════════════

Apri `MAIN SCRAPING RECENSIONI.xlsx` → sheet `OCTOPUS`. Quelli sono il GOLD STANDARD.
Esempi (riprodurre questo livello qualitativo):

  ✅ "Ho Octopus da più di un anno e mi trovato benissimo. Il servizio clienti è
     impeccabile e sono molto 'umani'. Poi mi sembra di aver risparmiato sulla
     bolletta..."

  ✅ "Sono con loro gas+luce da circa un anno. Mi trovo molto bene: assistenza
     rapida e chiara, comunicazioni sintetiche ed efficaci..."

  ✅ "Consiglio a tutti i clienti Octopus di guardarsi le tariffe che fanno in
     agosto ai nuovi, sono le più basse dell'anno..."

CARATTERISTICHE COMMENTI VALIDI:
  - Esperienza personale ("ho [fornitore] da X mesi/anni")
  - Dettagli concreti: prezzo, app, assistenza, voltura, fatturazione, contatori
  - Sia POSITIVI che NEGATIVI (vogliamo bilanciamento, non solo rant o solo lodi)
  - Italiano nativo o quasi (no traduzioni automatiche evidenti)
  - 30-2000 caratteri (no "+1", no muri di testo da forum)
  - Username reale o nickname (no anonimi tipo "Utente Reddit" se evitabile)
  - URL diretto al commento/post (NON al sito del fornitore)

CARATTERISTICHE COMMENTI DA SCARTARE:
  ✗ Domande senza esperienza ("qualcuno conosce X?")
  ✗ Ripetizione ad-copy del fornitore
  ✗ Spam con link esterni (bit.ly, t.me, onlyfans, whatsapp/channel)
  ✗ Confusione brand: per "Acea" scarta riferimenti idrico/ambiente; per "A2A"
    scarta ambiente/calore; per "Hera" scarta rifiuti/ambiente; per "Octopus"
    scarta riferimenti non energy. Vedi `keywords_negative` in config.json.
  ✗ Recensioni Trustpilot, Google Reviews, siti di comparazione (FUORI SCOPE)
  ✗ Lingua diversa da italiano (langdetect confidence < 0.9)
  ✗ Date < 2024-04-28 (cutoff 2 anni)

═══════════════════════════════════════════════════════
PIATTAFORME (in ordine di priorità)
═══════════════════════════════════════════════════════

1. REDDIT (priorità MAX)
   Subreddit: r/italy, r/ItaliaPersonalFinance, r/finanzapersonale, r/bollette,
              r/sfoghi, r/casa_italia, r/Lazio, r/Milano, r/Roma, r/torino,
              r/Bologna, r/Italia
   Query suggerite (per ogni fornitore — adatta col nome):
     site:reddit.com "{fornitore}" recensione
     site:reddit.com "{fornitore}" bolletta
     site:reddit.com "{fornitore}" "mi trovo"
     site:reddit.com "{fornitore}" "passato a"
     site:reddit.com "{fornitore}" assistenza
     site:reddit.com "{fornitore}" "ho cambiato"
   Vai in profondità: leggi i thread, estrai i commenti REALI degli utenti,
   non solo i post. Scendi a comment_depth ≥ 3.

2. YOUTUBE (commenti su video di confronto/recensione)
   Cerca video italiani recenti (2024+) di tipo:
     "{fornitore} recensione", "{fornitore} opinioni", "miglior fornitore luce 2025",
     "fornitori energia confronto", "passare a {fornitore}"
   Estrai commenti dal video. Filtra solo italiano. Skip risposte generiche
   ("bel video!", "complimenti").

3. X (TWITTER) — opzionale
   Cerca con e senza @-mention:
     "{fornitore}" lang:it -filter:replies
     "@{handle_fornitore}" disservizio | bolletta | contratto
   X è bloccato per tool di scraping standard (Cloudflare). Se hai accesso
   diretto/manuale, raccogli; altrimenti skip.

4. FACEBOOK (gruppi pubblici + commenti pagine pubbliche)
   Gruppi target: "Truffe Elettriche", "Bollette Pazze", gruppi regionali
   "Cittadini di {città}" che parlano di utenze.
   Pagine ufficiali fornitori (vedi `facebook_page_url` in config.json):
     se accessibile → estrai commenti agli ultimi 30 post.
   Molte pagine ufficiali sono private/limited → segna come "no public access"
   nel CSV con riga vuota.

5. INSTAGRAM — solo se i 4 sopra danno < 20/fornitore
   Commenti ai post recenti delle pagine ufficiali.

NON USARE: Trustpilot, Google Reviews, Trovaprezzi, ConfrontaTariffe, SegugioConfronta.
Questi sono FUORI SCOPE per decisione editoriale.

═══════════════════════════════════════════════════════
OUTPUT — UN CSV PER FORNITORE
═══════════════════════════════════════════════════════

Crea cartella se non esiste:
  work/seo/recensioni-sentiment/external_scraping/

Per OGNI fornitore scrivi:
  work/seo/recensioni-sentiment/external_scraping/{supplier}.csv

Schema CSV (UTF-8, separatore virgola, escape doppie virgolette via "":

  supplier,text,author,platform,source_url,date,notes

CAMPI:
  supplier   → chiave da config.json (sorgenia | edison | acea | a2a | hera |
               estra | illumia | dolomiti | octopus)
  text       → testo recensione, RAW (no troncamento, no edit, mantieni
               punteggiatura/maiuscole originali). Se contiene virgolette,
               escape doppia (""). Se multilinea: tienila su una riga (sostituisci
               \n con spazio).
  author     → username/nickname così come appare. "@user" su X, "u/user" su
               Reddit, nome+cognome su FB, handle su YT.
  platform   → reddit | youtube | x | facebook | instagram (lowercase)
  source_url → URL DIRETTO al commento/post. Su Reddit: `permalink` del
               commento. Su YT: URL video + ancora `&lc={comment_id}` se
               disponibile, altrimenti URL video. Su X: URL del tweet.
               Su FB: URL post se pubblico, vuoto se privato.
  date       → ISO 8601 (YYYY-MM-DD) o ISO datetime se disponibile.
               Se non disponibile, vuoto.
  notes      → SOLO se serve contesto (es. "thread su confronto fornitori",
               "commento sotto video di Andrea Galeazzi"). Max 100 char. Vuoto
               se non rilevante.

ESEMPIO RIGA:
  octopus,"Ho Octopus da più di un anno e mi trovato benissimo. Il servizio clienti è impeccabile e sono molto ""umani"".",Durton24,reddit,https://www.reddit.com/r/ItaliaPersonalFinance/comments/1swx/comment/abc123,2025-08-12,thread su confronto fornitori energia 2025

═══════════════════════════════════════════════════════
QUANTITÀ + PROFONDITÀ
═══════════════════════════════════════════════════════

TARGET PER FORNITORE: ≥ 30 recensioni VALIDE (post-filtro).
HARD FLOOR: 20. Sotto 20 → segnala in fondo al CSV con riga commento:
  # GAP: solo N recensioni trovate. Suggerimenti: <opzioni>

PROFONDITÀ:
  - Reddit: leggi thread completi, non solo top-comment. Includi reply rilevanti.
  - YouTube: leggi i primi 100-200 commenti per video di confronto.
  - Diversifica le fonti: non più del 50% delle recensioni di un fornitore deve
    venire dallo stesso thread/video.
  - Periodo: distribuisci nel tempo (non solo ultime 2 settimane). Cutoff
    minimo 2024-04-28.

DEDUP:
  - Skip recensioni quasi-identiche (stesso utente che dice la stessa cosa due
    volte, o copy-paste cross-platform).
  - Match su (text_normalized[:120], author).

═══════════════════════════════════════════════════════
OUTPUT FINALE — REPORT
═══════════════════════════════════════════════════════

Dopo aver finito tutti i 9 fornitori, scrivi:
  work/seo/recensioni-sentiment/external_scraping/REPORT.md

Contenuto:
  # Scraping esterno — {data} — {modello: kimi/deepseek}

  ## Volume per fornitore
  | Supplier | Reddit | YT | X | FB | IG | Totale | ≥20? |
  | ... | ... | ... | ... | ... | ... | ... | ... |

  ## Note qualità
  - Fornitori con bassa visibilità social (motivo)
  - Pagine FB private rilevate
  - Eventuali problemi con keyword (false match)

  ## Dedup applicato
  - N duplicati rimossi cross-platform

  ## Tempo totale + costo (se applicabile)

═══════════════════════════════════════════════════════
REGOLE INVIOLABILI
═══════════════════════════════════════════════════════

1. NON modificare `MAIN SCRAPING RECENSIONI.xlsx`. È append-only e gestito da
   Claude in fase successiva. Tu produci solo i CSV.
2. NON committare nulla. Lascia i CSV in `external_scraping/` (gitignored).
3. NON inventare commenti. Se non trovi → segnala il gap, non riempire.
4. NON tradurre commenti. Italiano originale, raw.
5. NON usare Trustpilot/Google Reviews/comparatori — fuori scope.
6. SE incontri commenti con dati personali identificabili (cognome+città+età)
   anonimizza il cognome ("Mario R.") ma mantieni l'username della piattaforma.

═══════════════════════════════════════════════════════
INIZIA QUI
═══════════════════════════════════════════════════════

1. Leggi i 4 file riferimento sopra.
2. Apri sheet OCTOPUS in MAIN per calibrare il livello qualità.
3. Lavora un fornitore alla volta. Inizia da `octopus` (per validare il
   processo) → poi `sorgenia` (alto volume atteso) → poi gli altri.
4. Salva i CSV man mano che produci. Non aspettare fine totale.
5. Quando hai finito, scrivi REPORT.md e segnala "DONE".
```

---

## Note operative (Alessandro)

- **Prima di lanciare**: assicurarsi che `external_scraping/` sia in `.gitignore` (i CSV possono contenere PII utenti). Se non c'è, aggiungere.
- **Dopo che Kimi/DeepSeek finiscono**: chiedere a Claude in questa chat di:
  1. Validare CSV (schema, dedup vs MAIN, lingua, cutoff)
  2. Generare `to_append.xlsx` candidato per Gate QA
  3. Append a MAIN dopo conferma riga-per-riga
- **Confronto Kimi vs DeepSeek**: lanciarli sugli stessi fornitori e poi unire risultati con dedup → maggior copertura.
