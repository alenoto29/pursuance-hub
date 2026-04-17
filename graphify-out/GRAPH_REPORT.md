# Graph Report - .  (2026-04-17)

## Corpus Check
- Large corpus: 874 files · ~4,003,869 words. Semantic extraction will be expensive (many Claude tokens). Consider running on a subfolder, or use --no-semantic to run AST-only.

## Summary
- 447 nodes · 585 edges · 30 communities detected
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 72 edges (avg confidence: 0.81)
- Token cost: 1,200,000 input · 80,000 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Antirez AI Agents & Coding Philosophy|Antirez AI Agents & Coding Philosophy]]
- [[_COMMUNITY_Skill Anatomy & Spec-Driven System|Skill Anatomy & Spec-Driven System]]
- [[_COMMUNITY_ui-ux-pro-max Design System Script|ui-ux-pro-max Design System Script]]
- [[_COMMUNITY_Routing & Design System Gates|Routing & Design System Gates]]
- [[_COMMUNITY_ARERA Comparator Pipeline|ARERA Comparator Pipeline]]
- [[_COMMUNITY_L4 Orchestration Patterns|L4 Orchestration Patterns]]
- [[_COMMUNITY_Vertical Offers Template & WP Costanti|Vertical Offers Template & WP Costanti]]
- [[_COMMUNITY_Scheda Offerta & SEO Audit Chain|Scheda Offerta & SEO Audit Chain]]
- [[_COMMUNITY_BM25 Search Engine (ui-ux-pro-max)|BM25 Search Engine (ui-ux-pro-max)]]
- [[_COMMUNITY_Antirez Coding Agents Tactics|Antirez Coding Agents Tactics]]
- [[_COMMUNITY_Lead-Gen Agentic Orchestration|Lead-Gen Agentic Orchestration]]
- [[_COMMUNITY_Landing Risparmio Check-up Bollette|Landing Risparmio Check-up Bollette]]
- [[_COMMUNITY_Alessandro Profile & Growth Plan|Alessandro Profile & Growth Plan]]
- [[_COMMUNITY_Memory MCP Server|Memory MCP Server]]
- [[_COMMUNITY_Morning Coffee Briefing|Morning Coffee Briefing]]
- [[_COMMUNITY_Sentiment Pipelines (Insta+Energia)|Sentiment Pipelines (Insta+Energia)]]
- [[_COMMUNITY_Input Sanitizer Skill|Input Sanitizer Skill]]
- [[_COMMUNITY_Papernest Brand & WP Ecosystem|Papernest Brand & WP Ecosystem]]
- [[_COMMUNITY_Routing Contract Check|Routing Contract Check]]
- [[_COMMUNITY_Input Sanitizer Tests|Input Sanitizer Tests]]
- [[_COMMUNITY_Off-Page Link Pool & Teresa Monaco|Off-Page Link Pool & Teresa Monaco]]
- [[_COMMUNITY_UI-UX-Pro-Max CLI Output Formatter|UI-UX-Pro-Max CLI Output Formatter]]
- [[_COMMUNITY_Sanfilippo Transcript Fetcher|Sanfilippo Transcript Fetcher]]
- [[_COMMUNITY_Link Pool Contract Check|Link Pool Contract Check]]
- [[_COMMUNITY_Outreach Data Contract Check|Outreach Data Contract Check]]
- [[_COMMUNITY_Page Registry Contract Check|Page Registry Contract Check]]
- [[_COMMUNITY_Contract Checks Runner|Contract Checks Runner]]
- [[_COMMUNITY_ppn-design-system Canonical|ppn-design-system Canonical]]
- [[_COMMUNITY_prompt-optimizer Canonical|prompt-optimizer Canonical]]
- [[_COMMUNITY_arera-comparator Canonical|arera-comparator Canonical]]

## God Nodes (most connected - your core abstractions)
1. `Antirez YouTube Report (Part 1, 2026-04-03)` - 21 edges
2. `ROUTING.md — tabella 16 route` - 20 edges
3. `Antirez YouTube Report (Part 2, 2026-04-03)` - 20 edges
4. `The decisive trick for working with coding agents (antirez)` - 16 edges
5. `CLAUDE.md root — hub guidance` - 13 edges
6. `DesignSystemGenerator` - 11 edges
7. `Anatomia di una skill — 8 sezioni` - 11 edges
8. `Claude Code writes a C compiler (hvFVkPHfj60)` - 11 edges
9. `Skill Builder (meta-skill)` - 10 edges
10. `team-kit CLAUDE.md (copia portabile skill)` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Alessandro — contesto (v. 29, 16/3/2026)` --semantically_similar_to--> `Alessandro — profilo operativo`  [INFERRED] [semantically similar]
  personal/29/contesto_iniziale.md → contesto_iniziale.md
- `Skill Builder (cmo-onboarding copy)` --semantically_similar_to--> `Skill Builder (meta-skill)`  [INFERRED] [semantically similar]
  work/cmo-onboarding/skills/skill-builder/SKILL.md → personal/skills/skill-builder/SKILL.md
- `Exercise Reviewer (Python study)` --semantically_similar_to--> `Problem Solver (ontological analysis)`  [INFERRED] [semantically similar]
  study/python/skills/exercise-reviewer/SKILL.md → personal/skills/problem-solver/SKILL.md
- `Problem Solver (cmo-onboarding copy)` --semantically_similar_to--> `Problem Solver (ontological analysis)`  [INFERRED] [semantically similar]
  work/cmo-onboarding/skills/problem-solver/SKILL.md → personal/skills/problem-solver/SKILL.md
- `Claude Code Orchestrator (WAT)` --semantically_similar_to--> `Architettura spec-driven`  [INFERRED] [semantically similar]
  personal/29/claude_v2.md → CLAUDE.md

## Hyperedges (group relationships)
- **Struttura SKILL.md: 8 sezioni obbligatorie** — anatomia_intent, anatomia_gotchas, anatomia_runtime_rules, anatomia_test_prompt, anatomia_input, anatomia_workflow, anatomia_output_contract, anatomia_qa_gates [EXTRACTED 1.00]
- **Sistema 5 Layer (Input→Routing→Esecuzione→Qualità→Apprendimento)** — spiegazione_5_layer, routing_md, claudemd_orchestrazione_l4, claudemd_contract_check, anatomia_feedback_loop [EXTRACTED 1.00]
- **Fan-out parallelo morning-coffee (5 sub-skill)** — skill_morning_coffee, morning_seo_digest, morning_arch_digest, morning_ai_neuroscience, morning_ai_philosophy, morning_ai_breakthroughs [EXTRACTED 1.00]
- **L4 orchestration patterns trio** — concept:L4-pipeline, concept:L4-fanout, concept:L4-gate [INFERRED]
- **ML architecture and compression techniques (residuals, quant, ASR pipeline)** —  [INFERRED 0.82]
- **AI coding agents workflow (spec + feedback loop + CLAUDE.md memory)** —  [INFERRED 0.90]
- **Chinese open-weight models as geopolitical insurance** —  [INFERRED 0.88]
- **CMO Onboarding skill trio (copies of generic skills)** — skill:cmo-problem-solver, skill:cmo-prompt-optimizer, skill:cmo-skill-builder [INFERRED]
- **WP Page Modifier skill chain (modify -> ux review -> fe validate)** — skill:wp-page-modifier, skill:ppn-ux-reviewer, skill:ppn-fe-validator [INFERRED]
- **X-or-Y page generation pipeline (build → carousel → audit)** — xy_page_builder_skill, xy_review_carousel_skill, xy_prepub_audit_skill [EXTRACTED 0.95]
- **Landing risparmio publish pipeline (build → validate → proofread)** — wp_page_builder_skill, landing_validator_skill, italian_proofreader_skill_lr [EXTRACTED 0.95]
- **Lead-gen 3-phase pipeline (input composer → company sourcer → lead extractor)** — lead_gen_orch1_input_composer, lead_gen_orch2_company_sourcer, lead_gen_orch3_lead_extractor [EXTRACTED 1.00]
- **sentiment_insta 4-step pipeline** — skill-scraper-insta, skill-preprocessor-insta, skill-sentiment-insta, skill-reporter-insta [EXTRACTED 1.00]
- **offerte-vert build pipeline (spec+components+data->pages)** — offerte-vert-spec, offerte-vert-claude, assemble-page-skill, concept-provider-carousel-shared, sentiment-energia-claude [EXTRACTED 1.00]
- **WordPress embed gotchas cluster** — concept-wp-flavor-constraints, concept-wpautop-css-bug, concept-shadow-dom-closed, concept-radio-label-scroll-jump, concept-font-inherit-important [EXTRACTED 1.00]
- **** — skill-serp-analyzer, skill-page-analyzer, skill-data-analyzer, skill-gap-finder [EXTRACTED 1.00]
- **** — scheda-offerta-spec, skill-seo-scheda-offerta, skill-frontend-scheda-offerta [EXTRACTED 1.00]
- **** — tk-content-revamp, tk-ppn-design-system, tk-wp-page-builder, tk-italian-proofreader [INFERRED 0.80]

## Communities

### Community 0 - "Antirez AI Agents & Coding Philosophy"
Cohesion: 0.06
Nodes (51): 1h30 technique for programmer block, AI subscription pricing (monopoly vs democratization), Attention Residuals (Moonshot paper), Automatic programming fatigue / agent burnout, CLAUDE.md as persistent agent memory, Clean room reimplementation tradition, Observable feedback loop for coding agents, Fuzz / random testing (antirez approach) (+43 more)

### Community 1 - "Skill Anatomy & Spec-Driven System"
Cohesion: 0.05
Nodes (42): Feedback loop apprendimento (Layer 5), Sezione Gotchas (memoria errori), Sezione Input (fail-fast), Sezione Intent, Sezione Output / Output Contract, Sezione QA Gates (checklist binaria), Sezione Runtime Rules (max 8), Anatomia di una skill — 8 sezioni (+34 more)

### Community 2 - "ui-ux-pro-max Design System Script"
Cohesion: 0.07
Nodes (31): ansi_ljust(), DesignSystemGenerator, _detect_page_type(), format_ascii_box(), format_markdown(), format_master_md(), format_page_override_md(), generate_design_system() (+23 more)

### Community 3 - "Routing & Design System Gates"
Cohesion: 0.08
Nodes (27): CLAUDE.md — 29 workspace, Tabella progetti (entry point CLAUDE.md locali), Design tokens CAT (colori/font/spacing/radius/shadows), QA Gates ppn-design-system (8 check), ROUTING.md — tabella 16 route, Model tier routing (opus-xhigh/sonnet/haiku), skill chain: wp-page-modifier → ppn-ux-reviewer → ppn-fe-validator, skill: costanti-updater (+19 more)

### Community 4 - "ARERA Comparator Pipeline"
Cohesion: 0.14
Nodes (22): collect_arera_files(), compare_snapshots(), delta_html(), detect_price_type_text(), e(), extract_date(), fmt_price(), generate_html() (+14 more)

### Community 5 - "L4 Orchestration Patterns"
Cohesion: 0.11
Nodes (23): 5 Levels of Vibe Coding (Shapiro), L4 Pattern: Fan-out, L4 Pattern: Gate (human approval), L4 Pattern: Pipeline, Antirez behavioral testing philosophy, Gotchas-first failure loop, Output Contract, Spec-Driven approach (+15 more)

### Community 6 - "Vertical Offers Template & WP Costanti"
Cohesion: 0.1
Nodes (22): assemble-page SKILL (build components+data), 10-block verticali offerte template (5 commodities), WP costanti template $ita_nrj_{fornitore}_{...}$, font-family:inherit !important fix for WP theme override, Interactive tools as AI Overview moat, kWh estimation formula client-side, Custom mobile podium sibling (<768px) for ppn-podium, OpenAI Responses API chatbot (gpt-4.1-mini) (+14 more)

### Community 7 - "Scheda Offerta & SEO Audit Chain"
Cohesion: 0.13
Nodes (22): scheda-offerta CLAUDE.md (SEO pipeline energia), scheda-offerta SPEC.md (7 fasi, 10 tool, validation), seo-audit CLAUDE.md (orchestratore fan-out), data-analyzer SKILL (GSC+Ahrefs CSV, quick wins), frontend-scheda-offerta SKILL (HTML5 Orbit Glass Brutal), gap-finder SKILL (cross-reference + audit finale), page-analyzer SKILL (H-tag, CWV, schema, entita), seo-audit SKILL (orchestratore + 4 sub-skill) (+14 more)

### Community 8 - "BM25 Search Engine (ui-ux-pro-max)"
Cohesion: 0.15
Nodes (15): BM25, detect_domain(), _load_csv(), BM25 ranking algorithm for text search, Lowercase, split, remove punctuation, filter short words, Build BM25 index from documents, Score all documents against query, Load CSV and return list of dicts (+7 more)

### Community 9 - "Antirez Coding Agents Tactics"
Cohesion: 0.15
Nodes (20): Metaphor: blind tireless sculptor throwing stones at marble, Pre-composed Chain of Thoughts in prompts, Clean codebase as leverage for LLM quality, Clear specification for LLMs (with design intuitions), Coding Agents Feedback Loop (the silver bullet), Comments describing fundamental tensions of code, Human-written code nucleus when domain expertise exceeds LLM, Attempts must be informed by observation (not blind) (+12 more)

### Community 10 - "Lead-Gen Agentic Orchestration"
Cohesion: 0.14
Nodes (20): Agentic Design Patterns (Gulli) — Parallelization, Reflection, Exception Handling, Guardrails, BANT deterministic scoring (icp_scoring.json), GDPR legittimo interesse Art. 6(1)(f), Orch 1: Input Composer, Orch 2: Company Sourcer, Orch 3: Lead Extractor, lead-gen (B2B Lead Generation Engine), Lead-Gen SPEC (3-phase pipeline) (+12 more)

### Community 11 - "Landing Risparmio Check-up Bollette"
Cohesion: 0.16
Nodes (19): card-offerta skill, cta-simulatore skill (CTA 4-step handoff), input-sanitizer skill, italian-proofreader skill (landing-risparmio), Google Sheet (Offerte_DB, Fornitori, Config), landing-risparmio (Check-up Bollette), Landing Risparmio SPEC (single-file WP), WP Flavor constraints (radio gate, setTimeout, no plugin) (+11 more)

### Community 12 - "Alessandro Profile & Growth Plan"
Cohesion: 0.13
Nodes (16): Alessandro — contesto (v. 29, 16/3/2026), Alessandro — profilo operativo, Difetti noti (multitasking, perfezionismo last mile), Gap tecnici (Python/SQL/API), Piano basi tecniche 7 settimane, Riflessione strategica 29/3/2026 (orchestrazione commodity), Stack tecnico e ambiente, Rationale: accuratezza 90%+ — AI probabilistica (+8 more)

### Community 13 - "Memory MCP Server"
Cohesion: 0.2
Nodes (13): _body(), _load_memories(), memory_search(), _parse_frontmatter(), MCP Memory Search Server — read-only keyword search over Claude Code memories., Extract YAML-like frontmatter fields without pyyaml., Return everything after the frontmatter block., Load all memory files (excluding MEMORY.md) from MEMORY_DIR. (+5 more)

### Community 14 - "Morning Coffee Briefing"
Cohesion: 0.19
Nodes (13): sub-skill: ai-breakthroughs, sub-skill: ai-neuroscience, sub-skill: ai-philosophy, sub-skill: arch-digest, Delivery in 2 parti (Parte 1/Parte 2), sub-skill: seo-digest, Anthropic engineering blog, arXiv (cs.AI/cs.LG/cs.CL) (+5 more)

### Community 15 - "Sentiment Pipelines (Insta+Energia)"
Cohesion: 0.23
Nodes (13): Apify scraping Reddit+YouTube+X commenti IT, Creative briefs for Meta ads (top 5 pain points), 10 mutuelle themes (PRIX/REMBOURSEMENT/SERVICE_CLIENT...), 4-step pipeline scraper->preprocessor->sentiment->reporter, Pipeline 6-step scrape/clean/analyze/report energia, 9 themes taxonomy (PREZZO/CERTEZZA/RISPARMIO/VOLATILITA...), sentiment-energia CLAUDE (luce fisso vs variabile), sentiment_insta CLAUDE (mutuelle France) (+5 more)

### Community 16 - "Input Sanitizer Skill"
Cohesion: 0.24
Nodes (11): check_injection(), main(), Sanitize CSV content. Returns (cleaned, removals)., Sanitize a single file. Returns report dict., Check text for potential prompt injection patterns. Returns list of warnings., Sanitize HTML content. Returns (cleaned, removals)., Sanitize XML content. Returns (cleaned, removals)., sanitize_csv() (+3 more)

### Community 17 - "Papernest Brand & WP Ecosystem"
Cohesion: 0.27
Nodes (12): Mobile-first UX (65%+ traffico Papernest), WP Placeholders $IT_*$/$italy_*$, ppn-* WP web components, ARERA Data Warehouse, Audit SEO Papernest, Costanti Pipeline (WP prices updater), Design System CAT (Papernest), High Energy Funnel WP Plugin (+4 more)

### Community 18 - "Routing Contract Check"
Cohesion: 0.38
Nodes (6): check(), parse_routes(), Contract check: personal/skills/ROUTING.md — skill routing table.  Parses the ro, Yield (route_id, primary_path, extra_paths) for each real row.      primary_path, Return None if OK, error message otherwise., verify_path()

### Community 19 - "Input Sanitizer Tests"
Cohesion: 0.6
Nodes (4): main(), Run sanitize.py on a single sample, cleaned copy goes to out_dir., run_sanitize(), test_case()

### Community 20 - "Off-Page Link Pool & Teresa Monaco"
Cohesion: 0.5
Nodes (5): 500 words max body article constraint, link_pool.md (633+ papernest internal URLs), Teresa Monaco outreach wrapper (fixed persona), off-page CLAUDE.md, Off-Page Article Generator SKILL

### Community 21 - "UI-UX-Pro-Max CLI Output Formatter"
Cohesion: 0.67
Nodes (2): format_output(), Format results for Claude consumption (token-optimized)

### Community 22 - "Sanfilippo Transcript Fetcher"
Cohesion: 0.67
Nodes (2): fetch_transcript(), Try manual Italian, then auto-generated Italian.

### Community 23 - "Link Pool Contract Check"
Cohesion: 0.67
Nodes (1): Contract check: link_pool.md — used by off-page, spec_offerte_ready. Run before

### Community 24 - "Outreach Data Contract Check"
Cohesion: 0.67
Nodes (1): Contract check: outreach data.json — used by outreach-planner and outreach-engin

### Community 25 - "Page Registry Contract Check"
Cohesion: 0.67
Nodes (1): Contract check: page_registry.md — used by spec_offerte_ready to avoid cross-pag

### Community 26 - "Contract Checks Runner"
Cohesion: 1.0
Nodes (1): Run all contract checks. Exit 0 if all pass, exit 1 if any fail.

### Community 27 - "ppn-design-system Canonical"
Cohesion: 1.0
Nodes (1): Canonical skill: ppn-design-system (personal/skills/)

### Community 28 - "prompt-optimizer Canonical"
Cohesion: 1.0
Nodes (1): Canonical skill: prompt-optimizer (personal/skills/)

### Community 29 - "arera-comparator Canonical"
Cohesion: 1.0
Nodes (1): Skill: arera-comparator (ARERA snapshot diff + ranking)

## Ambiguous Edges - Review These
- `High Energy Funnel WP Plugin` → `ppn-* WP web components`  [AMBIGUOUS]
  work/high-energy-funnel/README.md · relation: conceptually_related_to

## Knowledge Gaps
- **177 isolated node(s):** `MCP Memory Search Server — read-only keyword search over Claude Code memories.`, `Extract YAML-like frontmatter fields without pyyaml.`, `Return everything after the frontmatter block.`, `Load all memory files (excluding MEMORY.md) from MEMORY_DIR.`, `Split into lowercase tokens, drop short words.` (+172 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Contract Checks Runner`** (2 nodes): `Run all contract checks. Exit 0 if all pass, exit 1 if any fail.`, `run_all.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `ppn-design-system Canonical`** (1 nodes): `Canonical skill: ppn-design-system (personal/skills/)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `prompt-optimizer Canonical`** (1 nodes): `Canonical skill: prompt-optimizer (personal/skills/)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `arera-comparator Canonical`** (1 nodes): `Skill: arera-comparator (ARERA snapshot diff + ranking)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `High Energy Funnel WP Plugin` and `ppn-* WP web components`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `ROUTING.md — tabella 16 route` connect `Routing & Design System Gates` to `Skill Anatomy & Spec-Driven System`, `Morning Coffee Briefing`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Why does `CLAUDE.md root — hub guidance` connect `Skill Anatomy & Spec-Driven System` to `Routing & Design System Gates`, `Alessandro Profile & Growth Plan`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `Sistema 42 skill — 4 pezzi (skill/tool/pipeline/gate)` connect `Skill Anatomy & Spec-Driven System` to `Alessandro Profile & Growth Plan`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **What connects `MCP Memory Search Server — read-only keyword search over Claude Code memories.`, `Extract YAML-like frontmatter fields without pyyaml.`, `Return everything after the frontmatter block.` to the rest of the system?**
  _177 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Antirez AI Agents & Coding Philosophy` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._
- **Should `Skill Anatomy & Spec-Driven System` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._