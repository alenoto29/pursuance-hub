# Graph Report - .  (2026-04-15)

## Corpus Check
- 91 files · ~110,473 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 272 nodes · 352 edges · 24 communities detected
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 41 edges (avg confidence: 0.8)
- Token cost: 47,000 input · 5,600 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Skill Routing & Design System|Skill Routing & Design System]]
- [[_COMMUNITY_Safety & Orchestration Patterns|Safety & Orchestration Patterns]]
- [[_COMMUNITY_Landing Risparmio & Lead Capture|Landing Risparmio & Lead Capture]]
- [[_COMMUNITY_Team Kit & Papernest Brand|Team Kit & Papernest Brand]]
- [[_COMMUNITY_Offerte Verticali & ARERA Pipeline|Offerte Verticali & ARERA Pipeline]]
- [[_COMMUNITY_Off-Page SEO & Outreach Engine|Off-Page SEO & Outreach Engine]]
- [[_COMMUNITY_Architecture Study & Rationale|Architecture Study & Rationale]]
- [[_COMMUNITY_SEO Audit & ARERA Data|SEO Audit & ARERA Data]]
- [[_COMMUNITY_WP Components & Design Gates|WP Components & Design Gates]]
- [[_COMMUNITY_User Profile & Context|User Profile & Context]]
- [[_COMMUNITY_B2B Lead Generation|B2B Lead Generation]]
- [[_COMMUNITY_Morning Coffee Briefing|Morning Coffee Briefing]]
- [[_COMMUNITY_CTA Analysis & High-Energy Funnel|CTA Analysis & High-Energy Funnel]]
- [[_COMMUNITY_Instagram Sentiment Pipeline|Instagram Sentiment Pipeline]]
- [[_COMMUNITY_SEO Audit Skill Chain|SEO Audit Skill Chain]]
- [[_COMMUNITY_Scheda Offerta Pipeline|Scheda Offerta Pipeline]]
- [[_COMMUNITY_Python Learning Path|Python Learning Path]]
- [[_COMMUNITY_Pipeline Execution Patterns|Pipeline Execution Patterns]]
- [[_COMMUNITY_Git Conventions|Git Conventions]]
- [[_COMMUNITY_Naming Conventions|Naming Conventions]]
- [[_COMMUNITY_Vault Conventions|Vault Conventions]]
- [[_COMMUNITY_Extra Notes|Extra Notes]]
- [[_COMMUNITY_SEO Mini Database|SEO Mini Database]]
- [[_COMMUNITY_Python Final Project|Python Final Project]]

## God Nodes (most connected - your core abstractions)
1. `ROUTING.md — 16-route Skill Routing Table` - 17 edges
2. `Root CLAUDE.md — Pursuance Hub` - 12 edges
3. `Morning Coffee SKILL.md (daily briefing orchestrator, 7 sections, 2-part delivery)` - 10 edges
4. `team-kit CLAUDE.md` - 10 edges
5. `Skill Builder SKILL.md (meta-skill: create/improve/review/challenge SKILL.md files)` - 9 edges
6. `Skill: outreach-planner` - 9 edges
7. `Contesto Iniziale — Alessandro Profile` - 8 edges
8. `Come Funziona il Mio Sistema (non-technical explanation of skill system)` - 8 edges
9. `Costanti Updater Skill` - 8 edges
10. `Check-up Bollette Landing Page` - 8 edges

## Surprising Connections (you probably didn't know these)
- `System 4 Components: Skills (recipes), Tools (utensils), Pipelines (assembly line), Gates (QA checkpoints)` --semantically_similar_to--> `Spec-Driven Architecture`  [INFERRED] [semantically similar]
  ./personal/come-funziona-il-mio-sistema.md → ./CLAUDE.md
- `Morning Coffee Sub-skill Fan-out (5 sub-skills in parallel: arch, seo, philosophy, neuroscience, breakthroughs)` --conceptually_related_to--> `Orchestration L4 Patterns (Pipeline / Fan-out / Gate)`  [INFERRED]
  ./personal/skills/morning-coffee/SKILL.md → ./CLAUDE.md
- `Skill Builder — L4 Orchestration Patterns (Pipeline / Fan-out / Gate)` --semantically_similar_to--> `Orchestration L4 Patterns (Pipeline / Fan-out / Gate)`  [INFERRED] [semantically similar]
  ./personal/skills/skill-builder/SKILL.md → ./CLAUDE.md
- `Morning Coffee Concept (daily briefing, 7 sections, ~14 min)` --references--> `Morning Coffee SKILL.md (daily briefing orchestrator, 7 sections, 2-part delivery)`  [INFERRED]
  ./personal/come-funziona-il-mio-sistema.md → ./personal/skills/morning-coffee/SKILL.md
- `GDPR Legittimo Interesse (Art. 6(1)(f))` --conceptually_related_to--> `link_pool.md (Internal Link Pool)`  [AMBIGUOUS]
  work/lead-gen/CLAUDE.md → work/off-page/CLAUDE.md

## Hyperedges (group relationships)
- **Morning Coffee Fan-out: orchestrator calls 5 sub-skills in parallel then assembles output** — skill_morning_coffee, skill_ai_breakthroughs, skill_ai_neuroscience, skill_ai_philosophy, skill_arch_digest, skill_seo_digest [EXTRACTED 1.00]
- **Spec-Driven System Core: CLAUDE.md + Skill Builder anatomy + ROUTING.md define and enforce the spec-driven architecture** — claudemd_spec_driven_arch, skill_builder_anatomy, routing_md, claudemd_skill_anatomy [EXTRACTED 0.95]
- **Agent Trust and Integrity Defense: input sanitization, CLAUDE.md integrity, memory anti-poisoning work together** — claudemd_input_sanitization, claudemd_claudemd_integrity, claudemd_memory_anti_poisoning, skill_builder_example_validation [INFERRED 0.85]
- **Audit Migliori Gas Skill Chain (wp-page-modifier → ppn-ux-reviewer → ppn-fe-validator)** — wp_page_modifier_skill, ppn_ux_reviewer_skill, ppn_fe_validator_skill [EXTRACTED 1.00]
- **Costanti WP Pipeline (ARERA snapshots → costanti-updater → 3 CSV output)** — arera_project, costanti_updater_skill, costanti_schema_csv [EXTRACTED 1.00]
- **Spec-Driven Core Pattern (skill-builder + anatomy + L4 patterns)** — cmo_skill_builder_skill, cmo_skill_builder_anatomy, cmo_skill_builder_l4_patterns [EXTRACTED 1.00]
- **Landing Risparmio Publish Pipeline (wp-page-builder → landing-validator → italian-proofreader → WP)** — skill_wp_page_builder, skill_landing_validator, skill_italian_proofreader_landing, landing_risparmio_checkup_bollette [EXTRACTED 1.00]
- **Outreach End-to-End Flow (Publishers DB → Engine → Planner → off-page articles)** — outreach_publishers_pipeline, outreach_engine_knowledge_graph, skill_outreach_planner, skill_off_page_article [EXTRACTED 0.90]
- **Lead Gen 3-Phase Pipeline (Input Composer → Company Sourcer → Lead Extractor)** — lead_gen_orch1_input_composer, lead_gen_orch2_company_sourcer, lead_gen_orch3_lead_extractor [EXTRACTED 1.00]
- **offerte-vert Assembly Pipeline: SPEC + assemble-page + sentiment-energia** — offerte_vert_spec, assemble_page_skill, sentiment_energia_claude [EXTRACTED 0.95]
- **sentiment_insta 4-Skill Pipeline: scraper → preprocessor → sentiment → reporter** — sentiment_insta_scraper, sentiment_insta_preprocessor, sentiment_insta_sentiment, sentiment_insta_reporter [EXTRACTED 1.00]
- **scheda-offerta Two-Agent Pipeline: SEO Agent + Frontend Agent + Reflection Gate** — seo_scheda_offerta_skill, frontend_scheda_offerta_skill, concept_reflection_gate [EXTRACTED 1.00]
- **SEO Audit Fan-out Pipeline (serp-analyzer + page-analyzer -> gap-finder)** — seo_audit_orchestrator, serp_analyzer_skill, page_analyzer_skill, gap_finder_skill [EXTRACTED 1.00]
- **spec_offerte_ready Gate Pipeline (pre-analisi -> human gate -> offerta)** — skill_pre_analisi, differentiation_report, skill_offerta [EXTRACTED 1.00]
- **X-or-Y Production Pipeline (page-builder + review-carousel + prepub-audit)** — xy_page_builder, xy_review_carousel, xy_prepub_audit [EXTRACTED 1.00]

## Communities

### Community 0 - "Skill Routing & Design System"
Cohesion: 0.07
Nodes (28): Skill Routing Table (16 routes), 29 Project CLAUDE.md (Papernest SEO HTML/CSS workspace), 29 Project — Design System Gate (mandatory before HTML/CSS), 29 Project Tech Stack (HTML/CSS, ppn-deal, ppn-cta, ppn-callout, CMS placeholders), ppn-design-system QA Gates (8 checks: colors, font, spacing, radius, shadow, CSS prefix, PPN conflict, responsive), PPN Design Tokens (primary #5a52ff, navy #212430, teal #02c5ae, Avenir/Inter/Exo, 8px radius), Prompt Optimizer Gap Checklist (what/why/input/output/constraints/context), Route 11: arera-comparator (arera / confronta snapshot) (+20 more)

### Community 1 - "Safety & Orchestration Patterns"
Cohesion: 0.1
Nodes (27): CLAUDE.md Integrity Rules (anti-poisoning), Contract Checks (run_all.py, check_link_pool, check_outreach_data, check_page_registry, check_routing), Cross-Project Dependencies, Input Sanitization (Agent Traps Defense), Context Navigation via Knowledge Graph (graphify-out/graph.json), Memory Anti-Poisoning Rules, Orchestration L4 Patterns (Pipeline / Fan-out / Gate), Output Validation Rules (antirez-inspired stress test) (+19 more)

### Community 2 - "Landing Risparmio & Lead Capture"
Cohesion: 0.12
Nodes (25): Fornitori-Vert README (Placeholder), calcEstimate() Formula (Landing), Check-up Bollette Landing Page, Landing Risparmio CLAUDE.md, CTA Simulatore (4-Step Compact Quiz), Google Sheet Database (Landing Risparmio), Offerte_DB Tab (Google Sheet), Quiz 5-Step Check-up Energia (+17 more)

### Community 3 - "Team Kit & Papernest Brand"
Cohesion: 0.14
Nodes (24): Papernest Design System CAT, reviews.json (10 Suppliers Real Reviews), team-kit CLAUDE.md, team-kit README, content-revamp Skill (team-kit), italian-proofreader Skill (team-kit), off-page-article Skill (team-kit), ppn-design-system Skill (team-kit) (+16 more)

### Community 4 - "Offerte Verticali & ARERA Pipeline"
Cohesion: 0.16
Nodes (22): ARERA Comparator Skill, assemble-page Skill, ARERA Data Source (XML/CSV Portale Offerte), JSON-LD Schema.org @graph, Multi-Offer Pipeline (offer_config.json), Orbit Glass Brutal Design System, ppn-* Shadow DOM Closed Components, CSS Class Prefix pvo-* (pag-verticali-offerte) (+14 more)

### Community 5 - "Off-Page SEO & Outreach Engine"
Cohesion: 0.15
Nodes (20): Off-Page CLAUDE.md, DOCX Output (Off-Page Article), link_pool.md (Internal Link Pool), Teresa Monaco (Outreach Author Persona), Outreach Engine CLAUDE.md, Topic-Publisher-Journalist Knowledge Graph, Outreach Strategy: Exclusivity, Outreach Strategy: Newsjacking (+12 more)

### Community 6 - "Architecture Study & Rationale"
Cohesion: 0.15
Nodes (17): Architect Checklist Deliverable (CHECKLIST.md), L4 Architecture Mastery Goal, Piano Architettura Spec-Driven — 4 Settimane, Rationale: Output Contracts come sinapsi tra skill, Rationale: Smontare prima di costruire (Week 1), CMO Onboarding Project, Rationale: Gotchas feedback loop (errore → Gotcha → fix → commit), Rationale: AI esegue specifiche scritte, non improvvisa (+9 more)

### Community 7 - "SEO Audit & ARERA Data"
Cohesion: 0.21
Nodes (14): ARERA Gotchas (encoding latin-1, delimiter variabile, prezzi zero), ARERA Data Warehouse (snapshot luce/gas), ARERA Snapshot Structure (XML + CSV per data), Audit Podi (8 Brief SEO WordPress), Audit SEO Pagine Comparatore Energia, Gotcha #3: Naming ambigui — rigenera per nuovi added, Gotcha #4: Fuzzy match DEVE pre-filtrare per fornitore, Gotcha #1: Mai generare Title con PIVA (supplier name cascade) (+6 more)

### Community 8 - "WP Components & Design Gates"
Cohesion: 0.21
Nodes (14): Regola: Placeholder $IT_*$ mai modificare, Audit Migliori Gas (Pipeline + 3 Skill Chain), Design System Palette (Primary/Secondary/Destructive/Success/Warning/Stone), PPN Components (ppn-deal, ppn-cta, ppn-callout, ppn-podium etc), Design System CAT — Papernest, Rationale: Design System Gate obbligatorio per HTML/CSS papernest, Design System Typography (Avenir HERO/Heading/Body scale), Rationale: WP reality vs HTML standards (inline styles validi) (+6 more)

### Community 9 - "User Profile & Context"
Cohesion: 0.17
Nodes (12): Telegram Remote Control (MCP plugin:telegram), Alessandro Collaboration Preferences (senior colleague, proactive, practical, direct), Contesto Iniziale — Alessandro Profile, Alessandro Objectives (short/medium/long term, strategic reflection 2026-03-29), Alessandro — SEO Intern Papernest (Barcelona, IT market), Alessandro Competence Map (strong: workflow architecture, SEO; gaps: software engineering, SQL, advanced agents), Alessandro Tech Stack (VS Code, Claude Code Max, HTML/CSS, WP, Ahrefs, GSC, Telegram MCP), Alessandro Work Style (analog-first brainstorm, root->constraints->arch->exec->validate, known defects) (+4 more)

### Community 10 - "B2B Lead Generation"
Cohesion: 0.22
Nodes (11): B2B Lead Generation Engine, BANT Scoring (Deterministic), Lead Gen CLAUDE.md, Cold Calling Script Generator, Excel CRM-Ready Output (Lead Gen), GDPR Legittimo Interesse (Art. 6(1)(f)), Orchestration 1: Input Composer, Orchestration 2: Company Sourcer (+3 more)

### Community 11 - "Morning Coffee Briefing"
Cohesion: 0.2
Nodes (10): Morning Coffee 2-part Delivery (Part1: report+arch+SEO, Part2: philosophy+neuro+AI+recap), Morning Coffee Intent (~14 min, 7 sections, depth over brevity), Morning Coffee Sub-skill Fan-out (5 sub-skills in parallel: arch, seo, philosophy, neuroscience, breakthroughs), Route 5: Morning Coffee (coffee / report / briefing trigger), AI Breakthroughs SKILL.md (sub-skill: AI discoveries, arXiv+labs, signal over hype), AI and Neuroscience SKILL.md (sub-skill: AI-neuroscience intersection, brain-inspired computing), AI and Philosophy SKILL.md (sub-skill: AI consciousness, alignment, ethics, Stanford HAI / Aeon sources), Arch Digest SKILL.md (sub-skill: spec-driven arch, agentic patterns, workflow applicability) (+2 more)

### Community 12 - "CTA Analysis & High-Energy Funnel"
Cohesion: 0.22
Nodes (10): 4 Tipi CTA (Tool/Call/X-or-Y/Landing Statica), 8 Pattern CTA Assignment per tipo pagina, CTA Analysis Project (ottimizzazione placement papernest.it), Intent Classification (4 livelli: Info/Nav/Comparativa/Trans), CTA Scoring Formula (PPs 35% TR 25% GA 25% CM3 15%), HEF Chatbot (OpenAI Responses API lato server + fallback locale), High Energy Funnel README, HEF Security (API key lato server, rate limit IP, nonce WP) (+2 more)

### Community 13 - "Instagram Sentiment Pipeline"
Cohesion: 0.31
Nodes (9): Apify Instagram Comment Scraping, Creative Briefs for Meta Ads, Sentiment Analysis Pipeline Pattern, sentiment_insta CLAUDE.md, sentiment_insta preprocessor Skill, sentiment_insta reporter Skill, sentiment_insta scraper Skill, sentiment_insta sentiment Skill (+1 more)

### Community 14 - "SEO Audit Skill Chain"
Cohesion: 0.28
Nodes (9): Audit Report Output (output/audit_*.md), Rationale: Gap Finder Sacrifices Completeness for Actionability, Gap Finder Skill, Page Analyzer Skill, Page Profile Output (.tmp/page_profile_*.md), SEO Audit Orchestrator Skill, SEO Audit .tmp/ Pipeline Pattern, SERP Analyzer Skill (+1 more)

### Community 15 - "Scheda Offerta Pipeline"
Cohesion: 0.38
Nodes (7): Differentiation Report (9-section Output Contract), page_registry.md (Cross-page Differentiation Source of Truth), skill_offerta (Offer Page Generator L4), skill_pre_analisi (Differentiation Report Generator), spec_offerte_ready Guardrails (no prices, no schema, no reused H2), spec_offerte_ready CLAUDE.md, spec_offerte_ready Gate Pipeline

### Community 16 - "Python Learning Path"
Cohesion: 0.4
Nodes (5): Exercise Reviewer Checkpoint Recap (multipli di 5), Gotcha: Dare direzione non soluzione (no code giveaway), Exercise Reviewer Skill, Regola Assoluta: Zero Claude per scrivere codice, Piano Basi Tecniche Python — 7 Settimane

### Community 17 - "Pipeline Execution Patterns"
Cohesion: 1.0
Nodes (2): Pipeline Checkpoint Anti-Fatigue (>5 step), Subagent Pattern for Long Pipelines

### Community 18 - "Git Conventions"
Cohesion: 1.0
Nodes (1): Git Commit Conventions (add|update|fix|refactor|remove|docs)

### Community 19 - "Naming Conventions"
Cohesion: 1.0
Nodes (1): Pipeline Script Numbering Convention (00_, 01_, ...)

### Community 20 - "Vault Conventions"
Cohesion: 1.0
Nodes (1): Vault Naming Convention (YYYY-MM-DD_name.md)

### Community 21 - "Extra Notes"
Cohesion: 1.0
Nodes (1): Extra Notes README (photo -> transcript -> structured markdown)

### Community 22 - "SEO Mini Database"
Cohesion: 1.0
Nodes (1): Mini DB SEO (3 tabelle keywords/pages/rankings)

### Community 23 - "Python Final Project"
Cohesion: 1.0
Nodes (1): Progetto Finale: CSV → SQLite → Flask API

## Ambiguous Edges - Review These
- `GDPR Legittimo Interesse (Art. 6(1)(f))` → `link_pool.md (Internal Link Pool)`  [AMBIGUOUS]
  work/lead-gen/CLAUDE.md · relation: conceptually_related_to

## Knowledge Gaps
- **112 isolated node(s):** `Skill Routing Table (16 routes)`, `Projects Registry Table`, `Cross-Project Dependencies`, `Git Commit Conventions (add|update|fix|refactor|remove|docs)`, `Pipeline Script Numbering Convention (00_, 01_, ...)` (+107 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Pipeline Execution Patterns`** (2 nodes): `Pipeline Checkpoint Anti-Fatigue (>5 step)`, `Subagent Pattern for Long Pipelines`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Git Conventions`** (1 nodes): `Git Commit Conventions (add|update|fix|refactor|remove|docs)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Naming Conventions`** (1 nodes): `Pipeline Script Numbering Convention (00_, 01_, ...)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Vault Conventions`** (1 nodes): `Vault Naming Convention (YYYY-MM-DD_name.md)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Extra Notes`** (1 nodes): `Extra Notes README (photo -> transcript -> structured markdown)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `SEO Mini Database`** (1 nodes): `Mini DB SEO (3 tabelle keywords/pages/rankings)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Python Final Project`** (1 nodes): `Progetto Finale: CSV → SQLite → Flask API`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `GDPR Legittimo Interesse (Art. 6(1)(f))` and `link_pool.md (Internal Link Pool)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `Root CLAUDE.md — Pursuance Hub` connect `Safety & Orchestration Patterns` to `Skill Routing & Design System`, `User Profile & Context`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Why does `ROUTING.md — 16-route Skill Routing Table` connect `Skill Routing & Design System` to `Safety & Orchestration Patterns`, `Morning Coffee Briefing`, `User Profile & Context`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Why does `ARERA Data Warehouse (snapshot luce/gas)` connect `SEO Audit & ARERA Data` to `Offerte Verticali & ARERA Pipeline`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **What connects `Skill Routing Table (16 routes)`, `Projects Registry Table`, `Cross-Project Dependencies` to the rest of the system?**
  _112 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Skill Routing & Design System` be split into smaller, more focused modules?**
  _Cohesion score 0.07 - nodes in this community are weakly interconnected._
- **Should `Safety & Orchestration Patterns` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._