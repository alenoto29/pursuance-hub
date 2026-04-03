# CLAUDE.md — B2B Lead Generation Engine

This file overrides the root CLAUDE.md rules for everything related to `work/lead-gen/`.

## What is this project

Automated B2B lead generation system for Papernest. Given any product as input, the system finds target companies in Italy, extracts qualified leads with contacts, and prepares personalized messages for the sales team.

**Requester**: CMO Papernest (requested 2026-03-25)
**Business goal**: Generate qualified lead contacts for B2B sales
**Technical goal**: Reusable, deterministic, product-agnostic infrastructure

## Architecture: 3 Sequential Orchestrations

The system is a 3-phase pipeline. Each phase produces an output that is input for the next. Each phase has a human approval checkpoint.

```
INPUT (user) → [Orch 1: Input Composer] → .tmp/context_brief.md
                                            ↓ (approval)
               [Orch 2: Company Sourcer] → .tmp/companies.csv + .tmp/companies.md
                                            ↓ (approval)
               [Orch 3: Lead Extractor]  → output/leads_YYYYMMDD.xlsx
```

### Orchestration 1 — Input Composer
- **Skill**: `skills/input-composer/SKILL.md`
- **Input**: `input/product_spec.md` + `input/icp_definition.md` + `input/target_params.md`
- **Mandatory first step**: Validate input against `data/input_schema.md`. Missing fields → stop + specific error.
- **Output**: `.tmp/context_brief.md` — rich document that Phase 2 reads to know what to search for
- **What it does**: Analyzes product, builds deterministic ICP scoring rubric (`data/icp_scoring.json`), maps ATECO codes, compiles search queries from templates (`data/query_templates.json`)

### Orchestration 2 — Company Sourcer
- **Skill**: `skills/company-sourcer/SKILL.md`
- **Input**: `.tmp/context_brief.md`
- **Output**: `.tmp/companies.csv` (structured data) + `.tmp/companies.md` (readable report)
- **What it does**: Web search + scraping of Italian companies matching ICP, ATECO classification, deterministic scoring, deduplication (domain → VAT number → fuzzy name), filtering
- **Post-check**: If seed companies provided in `input/target_params.md`, verify they appear in results. If missing → report why.

### Orchestration 3 — Lead Extractor
- **Skill**: `skills/lead-extractor/SKILL.md`
- **Input**: `.tmp/companies.csv` + `.tmp/context_brief.md`
- **Output**: `output/leads_YYYYMMDD.xlsx`
- **What it does**: For each company → find decision maker → scrape contacts → qualify (deterministic BANT) → correlate to product → predict pain point (with evidence) → write personalized message
- **Internal checkpoint**: Writes progress to `.tmp/orch3_checkpoint.json` after each batch. On restart, resumes from where it left off.

## Absolute rules

1. **GDPR — Legitimate interest**: The legal basis is Art. 6(1)(f) GDPR. Read `references/gdpr_basis.md` BEFORE any data collection operation. Every generated message MUST include an opt-out line. Only emails with company domain. NEVER sensitive data. NEVER scraping with login.
2. **Input validation first**: Before any processing, validate inputs against `data/input_schema.md`. Missing fields → stop with specific error ("icp_definition.md missing: seniority range").
3. **API budget check**: Before every orchestration using external APIs, check remaining credits in `data/api_budget.json`. If credits < minimum threshold → stop + notify user. Update the file after each run.
4. **Human-in-the-loop**: Mandatory checkpoint between each orchestration. Never proceed to the next phase without explicit approval.
5. **Product-agnostic**: The system does not assume which product is being sold. Everything comes from `input/product_spec.md`. If context is missing, stop and ask.
6. **CRM-ready Excel output**: The final deliverable is an Excel with columns mapped to HubSpot/Salesforce standard + "import_instructions" sheet. Never just markdown.
7. **Prompt optimizer first**: EVERY prompt from Alessandro in this project must first be analyzed and optimized. If context is missing, ask questions before executing.
8. **Progressive with checkpoints**: If a phase fails, it can be restarted from that phase without redoing previous ones. Orch 3 has intra-orchestration checkpoints (`.tmp/orch3_checkpoint.json`).
9. **90%+ deterministic**: BANT scoring is rule-based (`data/icp_scoring.json` + `data/industry_product_affinity.json`). Need uses sector-product affinity matrix (deterministic); Claude intervenes only as fallback on companies not covered by the matrix (~10-15%). Search queries use fixed templates (`data/query_templates.json`). Every pain point has a `source` field.
10. **Mandatory logging**: Every orchestration writes a structured log to `.tmp/orch{N}_log.json` (sources searched, companies found per source, filtered with reason, errors, API calls made).

## Technical stack

| Layer | Tool | Notes |
|-------|------|-------|
| Company scraping | Apify MCP (Google Maps Actor, LinkedIn Company no-cookies) | Free tier — monitor credits in `data/api_budget.json` |
| Site scraping | Firecrawl MCP | Free tier |
| Email finding | Deterministic pattern (MX check + `data/email_patterns.json`) + Hunter.io free as bonus validation (25/month) | Free. Unverified email → flag "unverified". Hunter budget in `data/api_budget.json` |
| Web search | Claude Code built-in | Free |
| Classification | `data/ateco_codes.json` (ATECO 2025, versioned) | Static with last update date |
| Qualification | Rule-based scoring (`data/icp_scoring.json`) + Claude only for "Need" | Deterministic for 3/4 BANT criteria |
| Output | Python `openpyxl` → CRM-ready Excel | Free |
| Orchestration | Claude Code skill workflow | Already included |

## Required MCP Servers

1. **Apify MCP** — scraping Actors (LinkedIn no-cookies, Google Maps, sites)
2. **Firecrawl MCP** — structured data extraction from company websites

Setup:
```bash
# Apify
claude mcp add apify -- npx -y @apify/actors-mcp-server
# Firecrawl
claude mcp add firecrawl -- npx -y @firecrawl/mcp
```

## Folder structure

```
work/lead-gen/
├── CLAUDE.md              ← this file
├── SPEC.md                ← complete technical specification of the system
├── input/                 ← files provided by the user for each run
│   ├── product_spec.md    ← product sheet (what, to whom, why)
│   ├── icp_definition.md  ← ICP: role, seniority, sector, size
│   └── target_params.md   ← parameters: geo, ATECO, negative filters, seed list
├── data/                  ← persistent configs between runs
│   ├── input_schema.md    ← mandatory fields for each input file + validation rules
│   ├── ateco_codes.json   ← ATECO 2025 codes (versioned, with update date)
│   ├── icp_scoring.json   ← deterministic BANT scoring rules (if/then, no LLM)
│   ├── query_templates.json ← search query templates (fixed structure, variables compiled by Claude)
│   ├── email_patterns.json  ← common Italian company email patterns (name.surname@, n.surname@, etc.)
│   ├── industry_product_affinity.json ← sector-product affinity matrix for deterministic Need (compiled by Orch 1)
│   ├── api_budget.json    ← remaining credits per service + minimum thresholds
│   └── message_templates/ ← message templates by product/sector type
├── .tmp/                  ← intermediate outputs between orchestrations (gitignored)
│   ├── context_brief.md   ← Orch 1 output, Orch 2 input
│   ├── queries_used.json  ← queries compiled by Orch 1 (for reproducibility)
│   ├── companies.csv      ← Orch 2 output, Orch 3 input (schema: see SPEC.md §Phase 2)
│   ├── companies.md       ← readable report of found companies
│   ├── orch3_checkpoint.json ← Orch 3 progress (last processed company)
│   ├── orch1_log.json     ← Orch 1 execution log
│   ├── orch2_log.json     ← Orch 2 execution log
│   ├── orch3_log.json     ← Orch 3 execution log
│   └── errors_log.md      ← scraping/API errors for debugging (written by Orch 2 + Orch 3)
├── output/                ← final deliverables
│   └── leads_YYYYMMDD.xlsx  ← CRM-ready Excel (data sheet + import_instructions sheet)
├── skills/
│   ├── orchestrator/SKILL.md     ← entry point: manages the complete flow
│   ├── input-composer/SKILL.md   ← Phase 1: validation + product analysis → context brief
│   ├── company-sourcer/SKILL.md  ← Phase 2: scraping → dedup → scoring → company list
│   └── lead-extractor/SKILL.md   ← Phase 3: lead + contacts + qualification + pain point + message
├── dashboard/
│   ├── REPORT.md          ← dashboard architectural report (decisions, risks, roadmap)
│   └── preview.html       ← static preview with dummy data (Papernest style)
└── references/
    ├── gdpr_basis.md      ← legal basis, balancing test, opt-out, data retention
    └── (API docs, examples)
```

## Cross-project dependencies

- No inbound dependencies from other projects
- Apify pattern reusable from `work/sentiment_insta/tools/apify_tools.py`
- Pipeline structure inspired by `work/scheda-offerta/` (sequential tools 00-09)

## How to work on this project

1. ALWAYS read this CLAUDE.md before operating
2. Read `references/gdpr_basis.md` before any data collection
3. Read SPEC.md for the complete technical context
4. For each skill, read the corresponding SKILL.md before executing it
5. Any structural change → update this file
6. Any recurring failure → add to the Gotchas of the involved skill
7. After each run → update `data/api_budget.json` with consumed credits
