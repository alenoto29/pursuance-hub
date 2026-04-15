---
type: community
cohesion: 0.21
members: 14
---

# SEO Audit & ARERA Data

**Cohesion:** 0.21 - loosely connected
**Members:** 14 nodes

## Members
- [[ARERA Data Warehouse (snapshot lucegas)]] - document - ./work/arera/CLAUDE.md
- [[ARERA Gotchas (encoding latin-1, delimiter variabile, prezzi zero)]] - document - ./work/arera/CLAUDE.md
- [[ARERA Snapshot Structure (XML + CSV per data)]] - document - ./work/arera/CLAUDE.md
- [[Audit Podi (8 Brief SEO WordPress)]] - document - ./work/audit/CLAUDE.md
- [[Audit SEO Pagine Comparatore Energia]] - document - ./work/audit/CLAUDE.md
- [[Costanti Updater Skill]] - skill - ./work/costanti/skills/costanti-updater/SKILL.md
- [[Costanti WP Pipeline (prezzi energia papernest.it)]] - document - ./work/costanti/CLAUDE.md
- [[Gate anomalie fuzzy match (0.75-0.85 richiede review umana)]] - document - ./work/costanti/skills/costanti-updater/SKILL.md
- [[Gotcha 1 Mai generare Title con PIVA (supplier name cascade)]] - document - ./work/costanti/CLAUDE.md
- [[Gotcha 2 simplify_supplier usa tokenize MAI .replace()]] - document - ./work/costanti/CLAUDE.md
- [[Gotcha 3 Naming ambigui — rigenera per nuovi added]] - document - ./work/costanti/CLAUDE.md
- [[Gotcha 4 Fuzzy match DEVE pre-filtrare per fornitore]] - document - ./work/costanti/CLAUDE.md
- [[Output Contract costanti-updater (report.json → 3 CSV output)]] - document - ./work/costanti/skills/costanti-updater/SKILL.md
- [[Schema CSV Costanti WP (20 colonne A-T)]] - document - ./work/costanti/CLAUDE.md

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/SEO_Audit_&_ARERA_Data
SORT file.name ASC
```

## Connections to other communities
- 1 edge to [[_COMMUNITY_Offerte Verticali & ARERA Pipeline]]
- 1 edge to [[_COMMUNITY_WP Components & Design Gates]]

## Top bridge nodes
- [[ARERA Data Warehouse (snapshot lucegas)]] - degree 6, connects to 1 community
- [[Audit SEO Pagine Comparatore Energia]] - degree 3, connects to 1 community