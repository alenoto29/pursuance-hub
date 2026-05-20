---
date: 2026-05-19
type: decision
project: entity
status: accepted
---

# Entity v2 — /compara/ cluster + cross-cluster knowledge graph

## Contesto

Il progetto `entity` mappa l'interlinking SEO di papernest.it (CLAUDE.md root §Progetti). Step 01 (`01_fornitori_subset.py`) supportava 2 cluster prefix-based: `fornitori-energia-elettrica/` e `operazioni/`. Manca:

1. Cluster `/compara/` (62 URL) — pagine di confronto fornitori + verticali compara + classifiche.
2. Visibilità cross-cluster: pagine `/compara/a2a-o-edison/` parlano di A2A (fornitore) ma il modello cluster-isolato non lo rappresenta. Visione utente: "neurone A2A si accende → si illuminano fornitori A2A + compara che parlano di A2A".

## Decisioni

### D1 — `/compara/` come singolo cluster con campo `compara_type`

Le 51 madri di `/compara/` sono semanticamente eterogenee:
- `xy` — Pagina x-or-y (`<a>-o-<b>` o `meglio-<a>-<b>`)
- `verticale` — Pagina verticale sotto `/compara/` (`offerte-*`)
- `special` — classifiche, simulatori, comparativi

**Scelto**: singolo cluster `compara` in `CLUSTERS` dict di `01_fornitori_subset.py`, con classifier rule-based che popola `madre_type` nel node. CONTEXT.md aggiornato con **Pagina compara** come termine ombrello.

**Alternativa scartata**: 3 cluster separati (`compara_xy`, `compara_verticale`, `compara_special`) con 3 prefix mapping diversi. Richiedeva prefix overlapping (`/compara/` + sotto-prefix) che il modello prefix-based non supporta nativamente; e moltiplicava infrastructure per zero guadagno (subset filter sui figli funziona già da campo `madre_type`).

### D2 — Cross-cluster edges separati per LINK e MENTION

Due segnali per "pagina X parla di entità Y":
- **LINK**: edge body URL→URL già nel `graph_v2.json` (hard signal, deterministico).
- **MENTION**: occorrenza alias entità nel body HTML (soft signal, weight = count).

**Scelto**: tenerli separati nel JSON output. Schema record `{page_id, entity_id, signal: "link"|"mention", count}`.

**Alternativa scartata**: fonderli in unico edge con score combinato. Perde la distinzione semantica (MENTION-senza-LINK = candidate interlinking gap SEO — informazione operativa). Frontend KG tab usa entrambi come filtri separati.

### D3 — Phase 1 statico ora, Phase 2 LLM dopo

Phase 1 (committed oggi):
- Catalogo entità chiuso: 112 Fornitori (auto-derive da slug + overrides yaml) + 14 Concetti energia (yaml curato).
- Detection deterministica regex word-boundary, longest-first.
- Zero costo LLM, riproducibile.
- Output: 126 entità → 1138 LINK + 2453 MENTION edges.

Phase 2 (notturna, separata):
- DeepSeek v4 Flash batch su body 622 pagine.
- Open-set NER: Persone, Eventi, Offerte (codice ARERA), entità non in catalogo.
- Output appended a `knowledge_graph_v2.json` con `phase: 2`.

**Alternativa scartata**: subito tutto-LLM. Rumoroso, non riproducibile, costo $5-10 immediato senza viz validata. Phase 1 dà già grafo significativo per validare UX KG tab prima di spendere su LLM.

### D4 — `01b_knowledge_graph.py` come step dedicato (no estensione di 01)

**Scelto**: nuovo step `01b_*` tra 01 e 02. Suffisso "b" per sotto-step senza rinumerare 02/03.

**Alternativa scartata**: estendere 01 con KG output. Viola SRP — 01 fa cluster subset, deve poter essere riesguito senza ricalcolare KG (e viceversa: tweak su `min_mention_count` o aliases non deve rilanciare cluster map).

## Conseguenze

- **CONTEXT.md**: aggiunto termine **Pagina compara**. **Pagina x-or-y** ora include pattern URL `/compara/<a>-o-<b>/` e `/compara/meglio-<a>-<b>/`.
- **Schema map JSON**: `*_map_v2.json` ora ha campo `madre_type` (nullable per fornitori/operazioni).
- **Nuovo file canonico**: `data/knowledge_graph_v2.json`. Schema versionato via `meta.phase`.
- **Cataloghi**: `data/fornitori_aliases_overrides.yaml`, `data/concetti_aliases.yaml`. Da estendere quando emergono casi non coperti (regex pattern stabile).
- **Viz**: `viz/entity_graph_v2.html` ora ha tab "Knowledge Graph" (force-directed cose layout, hover entity = highlight pagine collegate).
- **Phase 2 future**: il file `knowledge_graph_v2.json` deve mantenere schema stabile per consentire append da night-run DeepSeek senza rifare Phase 1.

## Open

- Hub `/compara/` ha pochi link verso le 51 madri (12 green / 39 red). Servirà `HUB_LINKED_MADRI` fallback come per fornitori, oppure verifica live link-grabber.
- Collision aliases: oggi first-wins con warning. Se nasce slug `eni` (oltre `eni-plenitude`) servirà rule esplicita (currently safe: nessuna collision rilevata su 112 fornitori).
- Phase 2 schema integration: definire prima del run notturno se entità open-set entrano in `entities` array con `type: open_*` oppure file separato.
