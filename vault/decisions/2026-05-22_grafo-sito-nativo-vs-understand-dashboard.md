# Mappatura interlinking papernest.it: Grafo-sito nativo (entity), non understand-dashboard

**Data**: 2026-05-22
**Status**: accepted
**Contesto**: work/entity — mappatura SEO interlinking di papernest.it

La mappatura del SITO (pagine + link interni + entità, "pagine non linkate", overview problemi) si fa col pipeline **nativo** del progetto `entity` (Grafo-sito: `graph_v2.json` + Cluster map + KG entità). **NON** si usa `understand-anything` / `/understand-dashboard` per il sito: understand mappa il CODICE sorgente (file/import), non le pagine web. Userebbe i file `.py` come nodi, non gli URL papernest.it.

## Alternative considerate

- **understand-dashboard sul sito** — richiederebbe un adapter Grafo-sito→schema understand da scrivere e mantenere, con doppia fonte di verità e schema drift. Rifiutata: combatte il tool, e tutto ciò che serve (orphan, broken link, depth-violation, gap interlinking) è già calcolato nativamente.
- **understand-dashboard sul codice (KG-codice)** — legittima ma risponde a una domanda diversa ("com'è fatta la pipeline"), non "salute interlinking del sito". `.understand-anything/` resta come KG-codice opzionale per comprensione/refactor del codice, non per il sito.
- **"più leggero con understand"** — falso: il Grafo-sito di papernest.it (688 pagine + migliaia di edge) sarebbe più grande, non più piccolo, nello schema understand.

## Conseguenze

- Overview dei problemi (orphan + broken + depth-violation + gap interlinking, su tutti i Cluster) vive in due artefatti nativi: tab "Overview" in `viz/entity_graph_v2.html` + report markdown in `reports/`.
- **Durable path (deferred)**: la viz inline è già ~1MB. Quando supera ~2MB, separare dati da template (`fetch()` di JSON esterni invece di inline, apertura via `03_viz.py --serve`). Per ora si resta inline (doppio-click).

## Link

- Terminologia: `CONTEXT.md` § "Lingua — Grafo-sito (entity)" (Grafo-sito vs KG-codice, Cluster map, KG entità).
- ADR precedente correlato: `vault/decisions/2026-05-19_entity-compara-cross-cluster-kg.md`.
