# export-split

## ADDED Requirements

### Requirement: Split WP CSV export into per-page files
The system SHALL split the WP CSV export (columns `Title, wysiwyg-intro, Content, Permalink`) into one editor-source HTML file per non-empty page at `pages/<slug>.html`, where `<slug>` derives deterministically from the Permalink path. Re-running on the same CSV MUST produce byte-identical output.

#### Scenario: Standard split
- **WHEN** `00_split_export.py` runs on `nrj0export-09-06.csv` (4367 rows, 1017 non-empty `Content`)
- **THEN** exactly 1017 files exist under `pages/`, each containing the page's `Content` verbatim (editor-source, no rewriting), with `Title` and `Permalink` recorded in an index file `pages/_index.json`

#### Scenario: Empty pages skipped
- **WHEN** a row has empty or whitespace-only `Content`
- **THEN** no file is written for that row

#### Scenario: Slug collision
- **WHEN** two rows resolve to the same slug
- **THEN** the script exits non-zero naming both Permalinks (no silent overwrite)

### Requirement: Export and full split stay out of git
The repository SHALL gitignore the CSV export and the full `pages/` directory, while donor pages referenced by extracted components MUST be force-added (whitelisted) so the committed repo is self-sufficient for extraction review.

#### Scenario: Fresh clone
- **WHEN** the repo is cloned on the second laptop without the CSV
- **THEN** `components/` and committed donor pages are present; rebuilding the gallery (`build_library.py`) works without the CSV
