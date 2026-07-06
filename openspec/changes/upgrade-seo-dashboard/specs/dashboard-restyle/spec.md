## ADDED Requirements

### Requirement: Papernest brand tokens
The dashboard stylesheet SHALL be rebuilt on CSS custom properties sourced from `work/seo/design-system/design_tokens.css` (palette, typography scale, spacing), with Avenir + system fallback. The agent SHALL read `work/seo/design-system/CLAUDE.md` before writing HTML/CSS (project gate).

#### Scenario: Tokens drive components
- **WHEN** the restyle ships
- **THEN** tabs, KPI tiles, tables, chips, alerts and the palette use design-system color/typography variables, not hardcoded values

### Requirement: Dark and light themes
The dashboard SHALL support dark and light themes: default follows `prefers-color-scheme`, a manual toggle overrides it, and the choice persists in `localStorage`.

#### Scenario: Manual override persists
- **WHEN** the user toggles dark mode and reloads
- **THEN** dark mode is still active regardless of OS preference

### Requirement: Fluid transitions
Tab switches SHALL animate (CSS-only fade/slide ≤ 200ms), loading states SHALL use skeleton placeholders instead of blank panels, and the virtualized table mechanism SHALL keep working (row height stays a CSS variable read by JS).

#### Scenario: Tab switch feels fluid
- **WHEN** the user switches tab while data is loading
- **THEN** a skeleton renders immediately, content fades in when ready, no layout jump

#### Scenario: Virtual table unaffected
- **WHEN** the restyle changes row styling
- **THEN** 1000+ row tables still scroll smoothly with correct row alignment
