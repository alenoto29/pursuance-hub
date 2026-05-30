# CLAUDE.md — papers-references (report consultant engine)

Turnkey knowledge base + tool so that **given a topic (and optional angle), Claude
already knows what to do**: harvest the best recent scientific papers, then act as a
consultant and return a brief — **2 distinct angles + 10 feasible analyses** that
push a papernest energy report into the grey zone between press article and
scientific paper.

Vertical = **energy** (any sub-topic: prezzi, geopolitica, rinnovabili, appliance,
policy, riscaldamento). Reader target = **top-tier Italian outlets** (Il Sole 24 Ore,
Corriere, ANSA, QualEnergia...). Optimize content for *editorial pickup*, not academic
completeness.

**Trigger** (any session): `report-brief <topic> [| angle: <x>]` → read this file,
run the Workflow below, output `<TOPIC>/brief.md`. Example:
`report-brief caro-bollette estate 2026 | angle: condizionatori`.

> Distinct from siblings: `PR/` discovers the *journalists*; `outreach-publishers/`
> is the contacts DB. **This** shapes the *report content* they receive.

## The signature (what gives authority)

```
open-source raw data   x   paper-grade method   =   a number nobody else has
(GME, ARERA, ISTAT,        (event study, GARCH,      (own calc / branded index)
 Terna, GSE, Eurostat)      pass-through, index)
        └────────── papers give the METHOD, not the data ──────────┘
```

## Execution model

- **Opus = consultant.** All editorial judgment: picks angles, selects the 10
  analyses, scores pickup potential. Reads the references below + the papers digest.
- **Tool (`scripts/fetch_papers.py`) = deterministic harvest.** Free APIs →
  ranked `papers.json` + `.md` digest. No LLM, no key, zero deps.
- **arXiv = sidecar** (thin for energy-econ); OpenAlex + Semantic Scholar = backbone.

## Workflow (topic + optional angle → brief)

```
1  python3 scripts/fetch_papers.py "<topic query>" --since 2020 --limit 30 \
       --mailto notoalessandro01@gmail.com --out .tmp/papers
       → .tmp/papers.json + .tmp/papers.md   (ranked corpus)

2  Opus reads, in order:
     references/methods_toolkit.md      # which method fits the topic
     references/energy_data_sources.md  # which open feed makes it feasible
     references/top_tier_targets.md     # what makes an editor bite
     .tmp/papers.md                     # the actual harvested papers

3  Opus writes the brief per references/brief_template.md:
     2 distinct angles + 10 analyses (each = feed x method, scored, feasibility-checked)
     → <TOPIC>/brief.md

4  Run the brief's QA gates (brief_template.md). Drop infeasible analyses.

5  Alessandro picks 1 angle + 3-4 analyses → stage-3 report writer (LATER, not built).
```

## Structure

```
papers-references/
  CLAUDE.md                      # this entry point
  references/
    apis.md                      # OpenAlex/S2/arXiv/Crossref — endpoints, params
    energy_data_sources.md       # open IT/EU feeds (GME, ARERA, ISTAT, Terna...)
    methods_toolkit.md           # paper-grade methods + when to use each
    top_tier_targets.md          # IT top-tier outlets + what makes them bite
    brief_template.md            # OUTPUT CONTRACT: 2 angles + 10 analyses
  scripts/
    fetch_papers.py              # free APIs → ranked papers.json + digest
  examples/
    war-energy_brief.md          # worked canonical brief (the "guerra" report)
  <TOPIC>/                       # per-topic working dir
    brief.md                     # the deliverable
    .tmp/                        # papers.json/.md checkpoint (not committed)
```

## Iron rules

- **Never fabricate a number.** Suggest the *analysis*, never assert its result. A
  wrong stat in a top-tier outlet is a reputational fire.
- **Every analysis must be feasible** — name a real feed from `energy_data_sources.md`,
  else drop it (QA gate 2).
- **Every analysis maps to a method** in `methods_toolkit.md`.
- **2 angles must be genuinely distinct**, not rewordings.
- **Method in a box, number in the lede** — keep the readable papernest style; the
  rigor is the spine, not the surface (see top_tier_targets.md grey-zone formula).
- **Cite only real harvested papers** from the digest.

## Run / deps

Zero third-party deps — `fetch_papers.py` uses only stdlib (urllib + json + xml).
Stock `python3`. `.tmp/` is a checkpoint, not committed; re-run step 1 if missing.

## References

- Worked example: `examples/war-energy_brief.md`
- Sibling engines: `work/new-off-page/PR/`, `work/new-off-page/outreach-publishers/`
- Current report style baseline: papernest.it/report/ (energy vertical, data-driven)
```

## Stato

Scaffold done (2026-05-30). Tool + references + 1 worked example. Live dry-run on a
real topic not yet executed; stage-3 report writer not built.
