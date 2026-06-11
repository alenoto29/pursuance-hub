## ADDED Requirements

### Requirement: file:// data shim
The app's data loader SHALL fall back to preloaded globals (`window.__DATA[path]`) when `location.protocol === 'file:'`, keeping `fetch()` as the only path during dev. One codebase SHALL serve both modes.

#### Scenario: Dev unchanged
- **WHEN** the dashboard runs via `serve.sh`
- **THEN** data loads via fetch with lazy per-tab behavior, as today

#### Scenario: Bundle on file://
- **WHEN** the bundled `index.html` opens via double-click
- **THEN** all data resolves from `window.__DATA` and every non-iframe tab works without a server

### Requirement: Zip bundle build
`build_bundle.py` (stdlib only) SHALL produce `dist/seo-dashboard/` and `dist/seo-dashboard.zip` containing: `index.html` + assets, every `data/**/*.json` converted to `.js` files assigning into `window.__DATA`, and local copies of iframe targets (knowledge graph HTML, transcript dashboard) wired with relative paths. `dist/` SHALL be gitignored.

#### Scenario: Colleague opens the zip
- **WHEN** a teammate unzips and double-clicks `index.html` on a machine without the repo
- **THEN** all tabs — including Knowledge Graph and Transcript iframes — work offline

### Requirement: Single-file build
`build_bundle.py --single-file` SHALL emit one self-contained HTML with all JSON inlined in script blocks; the Knowledge Graph and Transcript tabs SHALL be replaced by a notice tile (iframe content cannot be inlined). The build SHALL print final file size and warn above 15MB.

#### Scenario: Single file sent via chat
- **WHEN** a teammate opens the single HTML file received via Slack
- **THEN** Overview, Content, Internal Linking, Screaming Frog, GSC and page profiles work; KG/Transcript show the notice
