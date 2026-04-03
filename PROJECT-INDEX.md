# Project Index

Dettaglio progetti, dipendenze cross-progetto, e setup. Referenziato da CLAUDE.md.

## Progetti — leggere SEMPRE il CLAUDE.md locale prima di operare

| Progetto | Path | CLAUDE.md |
|---|---|---|
| scheda-offerta | `work/scheda-offerta/` | **Sì** |
| spec_offerte_ready | `work/spec_offerte_ready/` | **Sì** |
| sentiment_insta | `work/sentiment_insta/` | **Sì** |
| landing-risparmio | `work/landing-risparmio/` | **Sì** |
| lead-gen | `work/lead-gen/` | **Sì** |
| off-page | `work/off-page/` | **Sì** |
| design-system | `work/design-system/` | **Sì** (gate HTML/CSS) |
| seo-audit | `work/skills/seo-audit/` | **Sì** |
| audit | `work/audit/` | **Sì** |
| outreach-publishers | `work/outreach-publishers/` | **Sì** |
| outreach-engine | `work/outreach-engine/` | **Sì** |
| arera | `work/arera/` | **Sì** |
| x-or-y | `work/x or Y/` | **Sì** |
| papernest-blocks | `work/papernest-blocks/` | **Sì** |
| team-kit | `work/team-kit/` | **Sì** |
| 29 | `personal/29/` | **Sì** |
| tools-brainstorming | `work/tools-brainstorming/` | No (vedi README) |
| high-energy-funnel | `work/high-energy-funnel/` | No (vedi SPEC+README) |
| ai-seo-course | `work/ai-seo-course/` | No |
| study/python | `study/python/` | No (vedi PIANO.md) |
| study/architettura | `study/architettura/` | No (vedi PIANO.md) |

## Dipendenze cross-progetto

- `work/off-page/` usa `work/spec_offerte_ready/references/link_pool.md` per i link interni
- `work/spec_offerte_ready/` produce il Differentiation Report per le schede offerta
- `work/landing-risparmio/` riusa tool da `work/tools-brainstorming/` (06, 12, 14, 02)
- `work/team-kit/` contiene copia portabile di Design System e skill condivise
- `work/skills/arera-comparator/` opera sui dati snapshot in `work/arera/`
- `work/outreach-publishers/` produce il database publisher → `work/outreach-engine/` lo usa per qualificazione e outreach

## Setup

```bash
# Python 3.14+. Verifica dipendenze globali:
python3 -c "import xlsxwriter, lxml, httpx, bs4, requests; print('OK')"
```

Dipendenze specifiche per progetto → vedi CLAUDE.md locale.
