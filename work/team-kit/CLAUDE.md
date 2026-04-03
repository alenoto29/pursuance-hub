# CLAUDE.md — Team SEO Papernest

Operational instructions for AI agents (Claude Code, Antigravity, Codex, or any agentic platform).
This file goes in the project root. The agent reads it automatically and knows how to operate.

## The team

SEO & Digital Marketing team @ Papernest (Barcelona, Italian market).
Stack: VS Code / Codex / Antigravity, pure HTML/CSS, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Language: Italian for content and communication, English for code and technical terms.

## What we do

Content SEO for papernest.it — Italian energy market (electricity and gas, residential).
- **Page revamps**: SEO brief analysis, content optimization, HTML production for WordPress
- **Migrations**: content transfer from third-party sites with SEO optimization
- **Off-page**: news articles for link building and outreach
- **SEO audits**: on-page analysis, SERP, content gap, performance

## Architecture: spec-driven

This kit operates with a **spec-driven** approach: skills are executable specifications that the agent reads and knows exactly what to do, without interpretation.

- **Skill = SPEC**: markdown documents with fixed structure that guide execution
- **Principle**: probabilistic AI → reasoning; precise instructions → execution

Every SKILL.md follows this anatomy (intentional order):
```
Intent → Gotchas → Runtime Rules (max 8) → Test Prompt → Input → Workflow → Output → QA Gates
```

### Gotchas section (mandatory)

Every skill MUST have a `## Gotchas` section between Intent and Runtime Rules. It contains recurring failures and unexpected behaviors that the agent must avoid. This is the highest-signal section in the entire skill.

**Feedback loop**: when a skill fails or produces below-quality output, update the Gotchas BEFORE fixing.

## Available skills

| Skill | Path | What it does |
|---|---|---|
| content-revamp | `skills/content-revamp/SKILL.md` | Complete pipeline: validated SEO brief → WordPress-ready HTML |
| ppn-design-system | `skills/ppn-design-system/SKILL.md` | Mandatory gate for any HTML/CSS output for papernest.it |
| italian-proofreader | `skills/italian-proofreader/SKILL.md` | Italian language review pre-publication |
| seo-page-audit | `skills/seo-page-audit/SKILL.md` | Complete on-page SEO audit (heading, keyword, UX, linking) |
| off-page-article | `skills/off-page-article/SKILL.md` | News article generation for outreach/link building |
| prompt-optimizer | `skills/prompt-optimizer/SKILL.md` | Optimizes ambiguous prompts before execution |
| wp-page-builder | `skills/wp-page-builder/SKILL.md` | Generates/modifies WordPress Gutenberg-compatible HTML |

### Skill routing

1. Long/ambiguous prompt → **prompt-optimizer** first
2. HTML/CSS task for papernest.it → **ppn-design-system** as mandatory pre-step
3. Content production from brief → **content-revamp**
4. HTML modification for WordPress → **wp-page-builder**
5. Off-page/outreach article → **off-page-article**
6. SEO audit of a page → **seo-page-audit**
7. Final review before publishing → **italian-proofreader**

## Papernest CAT Design System

All projects producing HTML/CSS for papernest.it MUST follow the CAT Design System.

- **Full spec**: `design-system/DESIGN_SYSTEM_SPEC.md`
- **CSS Variables**: `design-system/design_tokens.css`
- **Skill gate**: `skills/ppn-design-system/SKILL.md`

### Core colors
| Token | Hex | Usage |
|-------|-----|-------|
| primary | `#5a52ff` | Buttons, links, accents |
| navy | `#212430` | Main text, headings |
| teal | `#02c5ae` | Badges, inputs, accents |
| success | `#00bc7d` | Confirmations, advantageous prices |
| error | `#ff2056` | Errors, alerts |

### Fonts
| Type | Font | Usage |
|------|------|-------|
| heading/body | Avenir | Titles and text |
| system | Inter | UI, labels |
| display | Exo | Large numbers, data |

## WordPress constraints (non-negotiable)

These constraints apply to ANY HTML output destined for papernest.it on WordPress.

| Constraint | Rule |
|-----------|------|
| Inline JS | FORBIDDEN `onclick`, `onchange` — only `addEventListener` |
| JS wrapping | Always `setTimeout(fn, 300)` + `try/catch` |
| Radio/checkbox | Inside `<div>` wrapper, never direct children of root |
| CSS classes | Mandatory prefixes (e.g. `.ckq-`, `.tk-`, `.ppn-`) — no generic classes |
| `~` selector | Only works between direct siblings of the same parent |
| Plugins | Zero — no plugins can be installed |
| External fonts | Don't load external fonts — use those already available in the theme |

## SEO Brief format

The brief is the main input for the content-revamp workflow. Standard format:

| Field | Description |
|-------|-------------|
| Main Keyword | Primary target keyword (+ volume) |
| User Intent | What the user wants to achieve |
| Secondary KW | From SERP, Ahrefs Explorer, Provider, Competitor |
| Structure | Heading tags: `<h1>`, `<h2>`, `<h3>`, `<callout>`, `FAQ` |
| PAA | People Also Ask — related questions from Google |
| Featured Snippet | Snippet opportunity (paragraph, list, table, N/A) |

## Conventions

### HTML output
- One file per WordPress block: `codice_intro.html` (H1 + intro), `codice_testo.html` (body)
- Valid HTML for Gutenberg: `<!-- wp:paragraph -->`, `<!-- wp:heading -->`
- No unsupported WP tags

### Content quality
- Natural Italian, informative-practical tone
- NO aggressive marketing, NO filler, NO forced keyword repetitions
- Keyword density: 1-2% main, 0.5-1% secondary
- Min 3 contextual internal links per page
- FAQ with schema markup `<details><summary>`

### Git (if used)
- Commits in English, format: `type: description`
- `.tmp/`, `__pycache__/`, `.env` must not be committed

## How to use this kit

1. Copy the entire `team-kit/` folder into your project or workspace
2. The agent will automatically read the `CLAUDE.md` from the root
3. To activate a workflow, reference the skill: "Run skills/content-revamp/SKILL.md"
4. Prepare input files as indicated in the skill
5. The agent follows the pipeline step-by-step and produces the output

### On Antigravity (Gemini)
- Upload the content of `CLAUDE.md` as system instruction
- Attach skill files as context
- Provide the input (brief + HTML if present)

### On Codex (OpenAI)
- Put the folder in the workspace
- Codex will read files automatically
- Launch with: "Read CLAUDE.md and run [skill name]"

### On Claude Code
- Put the folder in the workspace (or in the repo root)
- Claude Code reads CLAUDE.md automatically
- Launch with: "Run skills/[skill-name]/SKILL.md"
