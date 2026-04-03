# CLAUDE.md — 29

SEO content workspace for papernest.it. Pure HTML/CSS for WordPress.

## Design System (mandatory gate)

**Before writing any HTML/CSS**: read `work/design-system/CLAUDE.md` (CAT Design System entry point).

Quick reference:
- `work/design-system/design_tokens.css` — ready-to-use CSS variables
- `work/design-system/DESIGN_SYSTEM_SPEC.md` — full spec (82KB Figma export)
- Skill gate: `personal/skills/ppn-design-system/SKILL.md`

Core colors: primary `#5a52ff`, navy `#212430`, teal `#02c5ae`, success `#00bc7d`, error `#ff2056`.
Fonts: Avenir (heading/body), Inter (system), Exo (display). Base radius: 8px.

## Tech Stack

- Pure HTML/CSS (flexbox > grid for WP compatibility)
- Custom WP components: `<ppn-deal>`, `<ppn-cta>`, `<ppn-callout>`
- CMS placeholders: `$IT_*$`, `$italy_*$` — never modify them

## Main tasks

- Create/modify energy comparison pages (WP-ready HTML)
- Output split into 2 blocks: INTRO (CSS/JS) + TEXT (content) — separate WP fields
- Review existing SEO content

## Related projects

- `work/landing-risparmio/` — landing pages with interactive tools
- `work/audit/` — existing page audits
- `work/x or Y/` — supplier comparisons
- `work/spec_offerte_ready/` — offer page generation

## Conventions

- Communication: Italian. Code and technical terms: English
- Production-ready quality on every output
