# Project Index

Project details, cross-project dependencies, and setup. Referenced from CLAUDE.md.

## Projects — ALWAYS read the local CLAUDE.md before operating

| Project | Path | CLAUDE.md |
|---|---|---|
| scheda-offerta | `work/scheda-offerta/` | **Yes** |
| spec_offerte_ready | `work/spec_offerte_ready/` | **Yes** |
| sentiment_insta | `work/sentiment_insta/` | **Yes** |
| landing-risparmio | `work/landing-risparmio/` | **Yes** |
| lead-gen | `work/lead-gen/` | **Yes** |
| off-page | `work/off-page/` | **Yes** |
| design-system | `work/design-system/` | **Yes** (HTML/CSS gate) |
| seo-audit | `work/skills/seo-audit/` | **Yes** |
| audit | `work/audit/` | **Yes** |
| outreach-publishers | `work/outreach-publishers/` | **Yes** |
| outreach-engine | `work/outreach-engine/` | **Yes** |
| arera | `work/arera/` | **Yes** |
| x-or-y | `work/x or Y/` | **Yes** |
| papernest-blocks | `work/papernest-blocks/` | **Yes** |
| team-kit | `work/team-kit/` | **Yes** |
| 29 | `personal/29/` | **Yes** |
| tools-brainstorming | `work/tools-brainstorming/` | No (see README) |
| high-energy-funnel | `work/high-energy-funnel/` | No (see SPEC+README) |
| ai-seo-course | `work/ai-seo-course/` | No |
| study/python | `study/python/` | No (see PIANO.md) |
| study/architettura | `study/architettura/` | No (see PIANO.md) |

## Cross-project dependencies

- `work/off-page/` uses `work/spec_offerte_ready/references/link_pool.md` for internal links
- `work/spec_offerte_ready/` produces the Differentiation Report for offer pages
- `work/landing-risparmio/` reuses tools from `work/tools-brainstorming/` (06, 12, 14, 02)
- `work/team-kit/` contains portable copy of Design System and shared skills
- `work/skills/arera-comparator/` operates on snapshot data in `work/arera/`
- `work/outreach-publishers/` produces the publisher database → `work/outreach-engine/` uses it for qualification and outreach

## Setup

```bash
# Python 3.14+. Verify global dependencies:
python3 -c "import xlsxwriter, lxml, httpx, bs4, requests; print('OK')"
```

Project-specific dependencies → see local CLAUDE.md.
