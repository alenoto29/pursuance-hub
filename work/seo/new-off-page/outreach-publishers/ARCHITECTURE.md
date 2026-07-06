# Come funziona il sistema outreach-publishers

Documento non-tecnico che spiega come è stato costruito il sistema, cosa fa ogni pezzo, e perché.

---

## Il problema

Abbiamo 18 fogli Excel (CSV) con migliaia di giornalisti in 3 mercati (Italia, Spagna, Francia). Ogni foglio ha colonne diverse, formati diversi, dati sparsi. Sappiamo i nomi e le email, ma non sappiamo **cosa scrivono** questi giornalisti — quali articoli pubblicano, quali topic coprono davvero, chi è collegato a chi.

Senza queste informazioni, l'outreach è cieco: mandiamo email a gente che magari non scrive di energia da anni.

## La soluzione: 3 step

### 1. Normalizzazione — "tutti i dati in un unico formato"

**File**: `tools/normalize_csv.py`

I 18 CSV hanno strutture diverse:
- 3 "General DB" (IT, ES, FR) — il database principale, più completo
- 15 CSV campagna (ARERA-Aprile, Guerra, Bono Social, Chauffage, ecc.) — liste usate per campagne specifiche

Lo script li parsa tutti, usando:
- **Parser posizionali** per i 3 General DB (colonne fisse, conosciute)
- **Parser header-based** per i CSV campagna (legge le intestazioni e mappa automaticamente i campi, così funziona anche se le colonne cambiano ordine)

Poi **deduplica per email**: se un giornalista appare sia nel General DB che in un CSV campagna, il General DB vince (dati più completi), ma il tag campagna viene aggiunto. Se è solo nel CSV campagna, viene aggiunto come nuovo.

**Risultato**: 2795 contatti unici, 1320 publisher, 14 campagne. Tutto in un JSON pulito.

### 2. Enrichment — "scoprire cosa scrivono davvero"

**File**: `tools/enrich_journalists.py`

Per ogni giornalista (partiamo dai top per DR):

1. **Scopre la author page**: prova URL comuni tipo `repubblica.it/autori/mario-rossi/`, `elpais.com/autor/juan-garcia/`, `lemonde.fr/auteur/pierre-dupont/`. Quando trova una pagina che risponde 200, la salva.

2. **Scrapa gli articoli**: apre la author page e cerca articoli con 3 strategie:
   - Tag `<article>` (il più comune nei CMS moderni)
   - Pattern heading + link (per siti meno strutturati)
   - Dati strutturati JSON-LD (per siti con schema.org)

3. **Inferisce i topic**: analizza i titoli degli articoli con keyword matching multilingua. Se un giornalista ha 10 articoli con "bollette", "energia", "tariffe" → i topic inferiti sono Bollette, Energia, Tariffe.

4. **Salva tutto** in `entities/{mercato}/{publisher}.json` — un file per testata, con tutti i giornalisti e i loro dati enriched.

**Risultato finora**: 162 giornalisti arricchiti, 1610 articoli trovati. Si può rieseguire con `--limit 100` per arricchirne di più.

### 3. Knowledge Graph — "vedere le connessioni"

**File**: `tools/build_knowledge_graph.py`

Prende tutti i dati (normalizzati + enriched) e costruisce un **grafo di conoscenza** — una rete dove:

- Ogni **nodo** è un'entità: giornalista, publisher, topic, campagna, regione
- Ogni **arco** è una relazione: "scrive per", "copre questo topic", "colleghi nella stessa testata", "publisher con topic in comune"

**Perché è utile**: 
- Cerchi "Energia" → vedi tutti i giornalisti che ne scrivono, in quali testate, con chi collaborano
- Cerchi "La Repubblica" → vedi tutti i giornalisti, i topic che coprono, le campagne in cui sono stati coinvolti, e quali altri publisher trattano gli stessi argomenti
- Vuoi raggiungere una testata nuova → il grafo ti mostra il percorso più corto attraverso giornalisti e topic che già conosci

**Stack tecnico**:
- **NetworkX** (Python) — libreria per grafi, calcola connessioni, percorsi, clustering
- **vis-network** (JavaScript) — visualizzazione interattiva nel browser
- Zero server, zero database: tutto gira sul tuo laptop

---

## La dashboard

Un singolo file HTML (`dashboard/index.html`) che apri nel browser. Nessun server, nessuna installazione.

**6 sezioni**:

| Tab | Cosa fa |
|---|---|
| **Home** | KPI globali: quanti publisher, giornalisti, contattati, campagne |
| **Database** | Tabella searchabile con filtri (DR, topic, campagna, email status). Click su riga → dettaglio completo |
| **Publishers** | Card per testata: quanti giornalisti, topic, campagne, report inviati |
| **Entità** | Giornalisti arricchiti con articoli e bio |
| **Knowledge Graph** | Grafo interattivo con 3 cluster (IT/ES/FR), filtri cumulativi, undo/reset |
| **Storico** | Cronologia di tutte le liste outreach generate |

**Layout Knowledge Graph** — 3 zone:
- **Centro**: il grafo interattivo (prende tutto lo spazio)
- **Destra**: pannello filtri (tutta l'altezza) — mercato, topic, testata, tipo
- **Sinistra basso**: dettaglio nodo (appare al click, floating)

**Come usare il Knowledge Graph**:
1. **Filtri** (pannello destra) — seleziona mercato, topic, testata. Più ne aggiungi, più il grafo si screma. Es: 🇮🇹 + "Energia" → solo giornalisti italiani che coprono energia + loro testate
2. **Cerca** nella barra in alto — giornalista, publisher, topic
3. **Clicca** su un nodo → pannello dettaglio appare in basso a sinistra con info + connessioni. Se ci sono tante connessioni, clicca "▾ Mostra altri N" per vedere tutte
4. **Clicca una connessione** nel pannello dettaglio → naviga a quel nodo nel grafo
5. **Double-click** su un nodo → zoom
6. **↩ Undo** (toolbar in alto) → torna all'azione precedente
7. **↻ Reset** (toolbar in alto) → ripristina vista iniziale con zoom fit
8. **Legenda** compatta in basso — colori: blu=IT, rosso=ES, verde=FR, giallo=Topic

---

## Come rieseguire tutto

```bash
# 1. Normalizza i CSV (se aggiunti nuovi CSV)
python3 tools/normalize_csv.py

# 2. Arricchisci giornalisti (aggiungere --limit per fare di più)
python3 tools/enrich_journalists.py --limit 100

# 3. Ricostruisci il grafo
python3 tools/build_knowledge_graph.py --enriched-only    # demo leggero (solo enriched)
python3 tools/build_knowledge_graph.py                     # grafo completo (pesante)

# 4. Apri la dashboard
open dashboard/index.html
```

## Come aggiungere nuovi CSV

1. Metti il CSV in `input/` con nome `DB Journalists - {flag} {nome campagna}.csv`
2. Esegui `python3 tools/normalize_csv.py` — il parser header-based lo gestisce automaticamente
3. Esegui `python3 tools/enrich_journalists.py` per arricchire i nuovi contatti
4. Esegui `python3 tools/build_knowledge_graph.py` per aggiornare il grafo

---

## Cosa manca / prossimi step

- **recordlinkage**: dedup fuzzy per trovare "stesso giornalista, spelling diverso" (libreria installata, non ancora integrata)
- **Più enrichment**: abbiamo arricchito ~160 su 2795. Rieseguire con `--limit 200` per coprirne di più
- **Skill scaffoldate**: orchestrator, scenario-router, lead-finder, lead-qualifier, dashboard-pusher — struttura pronta, logica da implementare
- **Grafo completo nella dashboard**: attualmente la demo mostra solo i giornalisti enriched per performance. Il grafo completo (1700+ nodi) è disponibile rimuovendo `--enriched-only`
