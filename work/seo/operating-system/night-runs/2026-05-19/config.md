# Night-run 2026-05-19 — entity alias enrichment

Task: arricchire `work/seo/entity/data/fornitori_aliases_overrides.yaml` con varianti
ortografiche dei fornitori (NER deterministico, no classification).

Trigger: ADR `vault/decisions/2026-05-19_entity-compara-cross-cluster-kg.md` D3.

Prompts: 54 fornitori (skip 54+ già curati in overrides).
Model: deepseek-v4-flash:cloud
Sample: madre body + 2 sottopagine, max 8000 char.

Launch:
```
cd /Users/alessandro.noto/Desktop/pursuance-hub/work/seo/operating-system/night-runs/2026-05-19
bash run_all.sh
```

Morning-after:
```
cd /Users/alessandro.noto/Desktop/pursuance-hub/work/seo/entity
python3 scripts/01d_alias_merge.py 2026-05-19
python3 scripts/01b_knowledge_graph.py   # rebuild KG con alias arricchiti
python3 scripts/03_viz.py                # rebuild viz
```
