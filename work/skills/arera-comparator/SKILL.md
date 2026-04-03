---
name: arera-comparator
description: "Compares 2 ARERA snapshots (4+4 XML/CSV files) and generates: change report (offers added/removed/changed) + ranking of cheapest offers for electricity/gas ML/PLACET fixed/variable with CCV. Trigger: 'ARERA comparison', 'offer changes', 'energy offer ranking'"
---

# ARERA Comparator

Compares two ARERA Offer Portal snapshots and generates a comprehensive report of changes + cheapest offer rankings.

## Intent
- Goal: compare 8 ARERA files (4 per date) and produce a Markdown report with change report + ranking in <5 min
- Optimize for: data completeness and accuracy — no missed offers, no wrong prices
- Sacrifice: report aesthetics (functional Markdown, not pretty)
- Success: Alessandro reads the report and knows exactly what changed + which are the best offers per category
- Failure: missing offers, wrong prices, or rankings that include fictitious (zero) values as if they were real

## Gotchas
- **Zero values in fixed offers**: some fixed offers have price 0 — this is a fictitious/placeholder value, NOT a free offer. Always flag and push to bottom of rankings.
- **CSV delimiter**: Italian ARERA files may use `;` as delimiter, not `,`. The script auto-detects.
- **Encoding**: possible latin-1 or cp1252 on CSVs. The parser uses `errors="ignore"` for resilience.
- **XML namespace**: varies between E and G files. The parser auto-detects from root element.
- **Offer matching between dates**: use `id_offerta`/`COD_OFFERTA` as primary key. If absent, fallback to `nome_offerta|fornitore`.
- **Missing CCV**: not all files/formats have the CCV field. Report "N/A" if absent, don't invent values.
- **Non-standard CSV columns**: column names vary between exports. The parser has multiple aliases per field.
- To be populated after 3-5 real uses with additional gotchas.

## Runtime Rules
1. **ALWAYS run the Python script** — the comparison is deterministic, don't do it "by hand" by reading files
2. **Inspect files before running** — if the format is new/unexpected, adapt the parser BEFORE launching
3. **Zero = fictitious for fixed offers** — never rank a fixed offer with price 0 as "the cheapest"
4. **8 mandatory rankings** — Electricity ML fixed/var, Electricity PLACET fixed/var, Gas ML fixed/var, Gas PLACET fixed/var
5. **Every ranked offer must have**: offer name, supplier, price tiers, CCV
6. **Report in Italian** — code is in English, output is in Italian
7. **If a file can't be parsed** — STOP and notify Alessandro, don't proceed with partial data

## Test Prompt
1. "The Gas PLACET files have 3 fewer offers than before — does the report list all 3 as removed?"
2. "Is the fixed offer with F1=0.000000 at the bottom of the ranking with a ⚠️ flag, not at the top?"
3. Edge: "One CSV uses `;` as delimiter and the other uses `,` — are both parsed correctly?"

## Input
- **8 ARERA files** (4 per date, XML/CSV mix accepted):
  - `*E_MLIBERO*` — Electricity Free Market
  - `*E_PLACET*` — Electricity PLACET
  - `*G_MLIBERO*` — Gas Free Market
  - `*G_PLACET*` — Gas PLACET
- Files go in the skill's `input/` folder, organized in `before/` and `after/`
- If files don't follow ARERA naming convention, ask Alessandro which file is which

## Workflow

### Step 1 — Organize input
1. Receive files from Alessandro
2. Save in `work/skills/arera-comparator/input/before/` and `input/after/`
3. Verify: 4 files per folder, 4 categories covered

### Step 2 — Inspect files
1. For each file: verify format (XML/CSV), encoding, delimiter
2. Read the first 5 rows to confirm structure
3. If unexpected format → adapt parser → return to Step 2

### Step 3 — Run script
```bash
cd work/skills/arera-comparator
python3 scripts/arera_comparator.py \
  --before-dir input/before \
  --after-dir input/after \
  --top 20 \
  --output output/report.md
```

### Step 4 — Validate output
1. Verify all 4 categories have data in the change report
2. Verify all 8 rankings are present
3. Verify no offer with price 0 (fixed) is at the top of any ranking
4. If validation fails → fix and re-run

### Step 5 — Deliver
1. Present the report to Alessandro in chat
2. File saved in `output/report.md`

## Output
- `output/report.md` — Markdown report with:
  - **Part 1 — Change Report**: per category, tables of removed/added/changed offers + unchanged count
  - **Part 2 — Rankings**: 8 tables (electricity/gas x ML/PLACET x fixed/var), top 20 each, with name, supplier, prices, CCV, zero flag

## QA Gates
- [ ] All files parsed without errors (0 files skipped)
- [ ] 4 categories present in change report
- [ ] 8 rankings present in the ranking section
- [ ] No fixed offer with price 0 in the top 10 positions
- [ ] CCV reported where available
- [ ] Offer counts before/after are consistent (removed + unchanged + changed = before; added + unchanged + changed = after)

---
*v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.*
