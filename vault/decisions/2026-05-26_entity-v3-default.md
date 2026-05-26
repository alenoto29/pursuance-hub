# Entity v3 promoted to current default

**Data**: 2026-05-26
**Status**: accepted
**Supersedes**: nessuna ADR precedente (v2 era stato implicito current)
**Related**: `2026-05-26_grafo-sito-three-layer-split.md`, `2026-05-26_linking-db-derived-from-sf.md`

## Decisione

Pipeline `entity/` v3 è current default. Tutti i consumi downstream (skill, query, viz, report) devono usare artefatti `_v3.json`. v2 conservato come audit-only, NON cancellato.

## Cosa cambia in v3 rispetto a v2

1. **Scope esteso**: full domain papernest.it (1043 pagine indicizzate). v2 copriva solo `/luce-gas/` (688 pagine).
2. **Sorgente LINK**: Screaming Frog crawl (`sf.db`), ground truth `<a href>` renderizzati. v2 usava body text WP export (cieco a rendering).
3. **Sorgente MENTION**: invariato (CMS body text + alias YAML), unica sorgente disponibile per text-match.
4. **Topic cluster semantici**: nuovo layer. Embeddings `paraphrase-multilingual-MiniLM-L12-v2` + HDBSCAN. Cluster map v3 ha campo `topic_id` per pagina, ortogonale al cluster URL.
5. **KG entità validato**: ogni MENTION edge ha `confidence` (default 0.96, FP rate misurato 4% su sample 50/3305).
6. **Cross-cluster authority flow**: nuova heatmap in `entity_graph_v3.html` tab 1.

## Perché

- v2 era cieco al rendering (plugin, JS, lazy load possono divergere da body WP)
- v2 escludeva ~370 pagine fuori `/luce-gas/` (assicurazioni, telefonia, ecc.) — perdita di cross-vertical authority signal
- MENTION extraction senza validation = consumer downstream non sapeva quanto fidarsi
- Topic cluster URL-based era rigido (pagina su "bolletta contatore" forzata in un cluster solo)

## Alternative considerate

- **Tenere v2 current + v3 sperimentale**: rifiutato. v3 è strettamente superset (più dati, più qualità). Doppia maintenance senza beneficio.
- **Sostituire v2 e cancellare**: rifiutato. v2 utile come audit retroattivo (1 mese osservazione). Cancelleremo solo se v3 stabile + nessuna regressione consumer.
- **v3 senza Screaming Frog (solo WP export full domain)**: rifiutato. Cieco a rendering = stesso bug strutturale di v2.

## Conseguenze

- Skill consumer (es. `internal-linking` module, `xy-page-builder`, ecc.) devono puntare a `_v3.json`. Pilot `internal-linking/query.py` già a `internal-linking-database.md` rigenerato (vedi ADR 2026-05-26 separata).
- Pipeline `04→14b` è current. Pipeline v2 `00→03` resta per ri-eseguire confronti se necessario.
- Re-discutere quando: arriva 4ª sorgente (es. GSC URL inspection), o quando aggiorniamo embeddings model.

## Open issues riconosciuti

- Alias overreach: `ASM` (3 char) genera FP. Da pulire in `fornitori_aliases_overrides.yaml` (next iteration).
- CSS class artifacts in MENTION extraction (`11b_kg_entity_v3.py`): filtrare `<style>` e attributi `class=` prima di text-match.
- Confidence applicata uniformemente a tutte le MENTION. Future: per-entity confidence basato su FP per entity.
- Sample validation 50/3305 = 1.5% coverage. CI wide. Re-validation sample 200+ post extraction fixes.

## Cleanup raccomandato (non urgent)

- Dopo 1 mese di v3 stabile senza issue: muovere `*_v2.json` in `data/_archive/v2/` (non cancellare).
- Aggiornare `RECAP.md` con storia v3.
