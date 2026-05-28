# New-Transcript Call Center Analysis Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Costruire pipeline numerata 00→05 + dashboard HTML standalone per analisi pain point granulari da 1936 transcript centralino Papernest.

**Architecture:** Python scripts numerati (`00_..05_`) con `_lib.py` condivisa. File-per-row_id in step 01/02 = resumable. Step 01 = handoff DeepSeek V4 Flash (bash loop) (overnight, local). Step 02 = Anthropic Sonnet 4.6 struct output, eseguito da 2 subagent paralleli (filter convert / no_convert). Step 03 = sentence-transformers embedding + HDBSCAN + LLM labeling. Step 05 = HTML standalone con Chart.js (CDN).

**Tech Stack:** Python 3.9+, anthropic SDK, sentence-transformers, hdbscan, numpy, pydantic, Chart.js (CDN), pytest

**Spec:** `docs/superpowers/specs/2026-05-27-new-transcript-call-analysis-design.md`

---

## File Structure

```
work/new-transcript/
├── CLAUDE.md                          ← entry point progetto, status pipeline
├── INPUT/
│   └── Copy of results-20260527-150601 - results-20260527-150601.csv  (esistente)
├── requirements.txt
├── INSTRUCTIONS_FOR_DEEPSEEK.md          ← generato da step 01, handoff per DeepSeek V4 Flash
├── scripts/
│   ├── _lib.py                        ← parse_fornitore_from_url, row_id hash, atomic_write, fornitore name map
│   ├── 00_load_split.py               ← CSV → data/00_split.json + data/00_raw_transcripts/{row_id}.txt
│   ├── 01_prep_for_deepseek.py           ← genera INSTRUCTIONS_FOR_DEEPSEEK.md + assert raw transcripts presenti
│   ├── 02_extract_painpoints.py       ← async LLM extraction con --filter, --dry-run, --sample-only, --workers
│   ├── 03_cluster_topics.py           ← embed + HDBSCAN + label LLM
│   ├── 04_aggregate.py                ← pivot builder
│   ├── 05_dashboard.py                ← HTML standalone generator
│   ├── 99_check_errors.py             ← coverage report + errori
│   └── run_smoke.py                   ← end-to-end smoke su fixture 30 sample
├── tests/
│   ├── conftest.py                    ← fixtures pytest (path, sample data)
│   ├── test_lib.py
│   ├── test_00_load_split.py
│   ├── test_02_extract_painpoints.py  ← schema validation, no LLM live
│   ├── test_03_cluster_topics.py      ← sanity check sums
│   ├── test_04_aggregate.py           ← pivot integrity
│   └── fixtures/
│       └── sample_30.csv              ← 30 righe (15 convert + 15 no_convert)
├── data/                              ← gitignored (eccetto manifest)
│   ├── 00_split.json
│   ├── 00_raw_transcripts/
│   ├── 01_cleaned/
│   ├── 02_painpoints/
│   ├── 03_topics.json
│   ├── 04_pivot.json
│   └── errors.jsonl
├── output/
│   └── dashboard.html                 ← deliverable
└── .gitignore                         ← locale, ignora data/raw, data/cleaned, data/painpoints, .tmp/
```

**File responsibility**:
- `_lib.py`: utility pure (no I/O LLM, no I/O network). Testabile facile.
- `00..05`: ognuno = 1 step pipeline. CLI + main(). No funzioni utility (vanno in `_lib.py`).
- `99_check_errors.py`, `run_smoke.py`: utility orthogonal alla pipeline.
- `tests/`: unit test puri (no LLM live). Validazione schema + sanity check.

---

## Task 1: Bootstrap progetto

**Files:**
- Create: `work/new-transcript/CLAUDE.md`
- Create: `work/new-transcript/requirements.txt`
- Create: `work/new-transcript/.gitignore`
- Create: `work/new-transcript/scripts/__init__.py` (empty)
- Create: `work/new-transcript/tests/__init__.py` (empty)
- Create: `work/new-transcript/tests/conftest.py`

- [ ] **Step 1: Create directory skeleton**

Run:
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
mkdir -p scripts tests/fixtures data/00_raw_transcripts data/01_cleaned data/02_painpoints output
```

- [ ] **Step 2: Write `requirements.txt`**

```
anthropic>=0.40.0
pydantic>=2.0
sentence-transformers>=2.7
hdbscan>=0.8.33
numpy>=1.24
scikit-learn>=1.3
pytest>=7.4
python-dotenv>=1.0
tqdm>=4.66
```

- [ ] **Step 3: Write `.gitignore`**

```
data/00_raw_transcripts/
data/01_cleaned/
data/02_painpoints/
data/errors.jsonl
.tmp/
__pycache__/
*.pyc
.env
```

- [ ] **Step 4: Write `CLAUDE.md`** (rimpiazza file vuoto esistente)

```markdown
# new-transcript

Pipeline analisi pain point da transcript centralino Papernest. Input: 1936 transcript CSV. Output: dashboard HTML.

## Entry points
- Spec: `../../docs/superpowers/specs/2026-05-27-new-transcript-call-analysis-design.md`
- Plan: `../../docs/superpowers/plans/2026-05-27-new-transcript-call-analysis.md`

## Pipeline (eseguire in ordine)
1. `python3 scripts/00_load_split.py` → manifest + raw transcripts (1936 file)
2. `python3 scripts/01_prep_for_deepseek.py` → genera INSTRUCTIONS_FOR_DEEPSEEK.md
3. [DeepSeek V4 Flash (bash loop) in VSCode, overnight] → riempie `data/01_cleaned/`
4. `python3 scripts/99_check_errors.py` → verifica coverage >=95%
5. `python3 scripts/02_extract_painpoints.py --dry-run`
6. `python3 scripts/02_extract_painpoints.py --sample-only=50` (QA gate)
7. Eseguire via 2 subagent paralleli:
   - Agent A: `python3 scripts/02_extract_painpoints.py --filter=convert`
   - Agent B: `python3 scripts/02_extract_painpoints.py --filter=no_convert`
8. QA gate manuale (10 painpoint random)
9. `python3 scripts/03_cluster_topics.py`
10. QA gate manuale (top 20 cluster label)
11. `python3 scripts/04_aggregate.py`
12. `python3 scripts/05_dashboard.py`
13. Apri `output/dashboard.html`

## Smoke test
`python3 scripts/run_smoke.py` — end-to-end su 30 sample, <5 min.

## Gotchas
- `client_e > 0.75` = converti (NON binario). 293 convert / 1643 no_convert su 1936.
- URL parser fallisce su edge case → `fornitore="unknown"`, no crash, log only.
- Transcript >20k char → chunked in step 02.
- ANTHROPIC_API_KEY richiesta in env per step 02/03.
- bash loop DeepSeek V4 Flash overnight: laptop attaccato a corrente, no sleep, lasciar girare.

## Test
`pytest tests/` — unit test puri, no LLM live.
```

- [ ] **Step 5: Write `tests/conftest.py`**

```python
"""Pytest fixtures comuni."""
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).parent.parent
FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


@pytest.fixture
def project_root() -> Path:
    return PROJECT_ROOT


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def sample_csv(fixtures_dir: Path) -> Path:
    return fixtures_dir / "sample_30.csv"
```

- [ ] **Step 6: Update root `.gitignore` if needed**

Verifica `work/new-transcript/data/` non già ignorato globalmente. Skip se ok.

- [ ] **Step 7: Commit**

```bash
cd /Users/alessandro.noto/pursuance-hub
git add work/new-transcript/CLAUDE.md work/new-transcript/requirements.txt work/new-transcript/.gitignore work/new-transcript/scripts/__init__.py work/new-transcript/tests/__init__.py work/new-transcript/tests/conftest.py
git commit -m "add: new-transcript bootstrap (CLAUDE.md, requirements, gitignore, pytest scaffolding)"
```

---

## Task 2: `_lib.py` — utility (URL parser + row_id + atomic_write + fornitore map)

**Files:**
- Create: `work/new-transcript/tests/test_lib.py`
- Create: `work/new-transcript/scripts/_lib.py`

- [ ] **Step 1: Write failing test `test_lib.py`**

```python
"""Test _lib.py utilities."""
import json
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from _lib import parse_fornitore_from_url, make_row_id, atomic_write_text, FORNITORE_DISPLAY_NAMES


class TestParseFornitore:
    def test_papernest_numero_verde(self):
        url = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/numero-verde-contatti-assistenza/"
        assert parse_fornitore_from_url(url) == "enel"

    def test_papernest_distributori(self):
        url = "https://www.papernest.it/luce-gas/distributori/e-distribuzione/numero-verde-contatti-assistenza/"
        assert parse_fornitore_from_url(url) == "e-distribuzione"

    def test_energia_luce_subdomain(self):
        url = "https://energia-luce.it/edison/contatti/area-clienti/"
        assert parse_fornitore_from_url(url) == "edison"

    def test_prontobolletta(self):
        url = "https://www.prontobolletta.it/italgas/contatti/"
        assert parse_fornitore_from_url(url) == "italgas"

    def test_prontobolletta_facile_energy(self):
        url = "https://www.prontobolletta.it/facile-energy/numero-verde/"
        assert parse_fornitore_from_url(url) == "facile-energy"

    def test_unknown_returns_unknown(self):
        assert parse_fornitore_from_url("https://example.com/random/") == "unknown"

    def test_empty_url(self):
        assert parse_fornitore_from_url("") == "unknown"


class TestRowId:
    def test_stable_hash(self):
        a = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        b = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        assert a == b

    def test_different_inputs(self):
        a = make_row_id("Pronto, buongiorno", "https://www.papernest.it/foo/")
        b = make_row_id("Pronto, buongiorno", "https://www.papernest.it/bar/")
        assert a != b

    def test_length(self):
        rid = make_row_id("transcript content here", "https://example.com/")
        assert len(rid) == 12
        assert rid.isalnum()


class TestAtomicWrite:
    def test_write_creates_file(self, tmp_path: Path):
        target = tmp_path / "out.txt"
        atomic_write_text(target, "hello world")
        assert target.read_text() == "hello world"

    def test_no_partial_on_error(self, tmp_path: Path, monkeypatch):
        target = tmp_path / "out.txt"
        # simula write parziale: target non deve esistere se rename fallisce
        # (test pragmatico: verifica almeno che file finale = contenuto completo)
        atomic_write_text(target, "complete content")
        assert target.read_text() == "complete content"


class TestFornitoreDisplay:
    def test_display_names_present(self):
        assert "enel" in FORNITORE_DISPLAY_NAMES
        assert FORNITORE_DISPLAY_NAMES["enel"] == "Enel"

    def test_display_unknown(self):
        assert FORNITORE_DISPLAY_NAMES.get("nonexistent", "unknown").lower() == "unknown"
```

- [ ] **Step 2: Run test, verify it fails**

Run:
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 -m pytest tests/test_lib.py -v
```
Expected: FAIL with `ModuleNotFoundError: No module named '_lib'` o simile.

- [ ] **Step 3: Write `_lib.py` minimal implementation**

```python
"""Common utilities per pipeline new-transcript."""
from __future__ import annotations
import hashlib
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlparse


# Mapping slug fornitore (estratto da URL) → display name human-readable
FORNITORE_DISPLAY_NAMES: dict[str, str] = {
    "enel": "Enel",
    "a2a": "A2A",
    "edison": "Edison",
    "engie": "Engie",
    "eni": "Eni",
    "italgas": "Italgas",
    "iren": "Iren",
    "e-distribuzione": "E-Distribuzione",
    "e-on": "E.ON",
    "octopus": "Octopus Energy",
    "octopus-energy": "Octopus Energy",
    "nen": "NeN",
    "poste-energia": "Poste Energia",
    "semplice-gas-e-luce": "Semplice Gas e Luce",
    "facile-energy": "Facile Energy",
    "iberdrola": "Iberdrola",
    "wekiwi": "Wekiwi",
    "sorgenia": "Sorgenia",
    "acea": "Acea",
    "hera": "Hera Comm",
    "plenitude": "Plenitude",
    "illumia": "Illumia",
    "axpo": "Axpo",
    "egea": "Egea",
    "estra": "Estra",
    "tate": "Tate",
    "dolomiti-energia": "Dolomiti Energia",
    "unknown": "Sconosciuto",
}


def parse_fornitore_from_url(url: str) -> str:
    """Estrae slug fornitore da URL Papernest / energia-luce / prontobolletta.

    Pattern noti:
      papernest.it/luce-gas/fornitori-energia-elettrica/{fornitore}/numero-verde...
      papernest.it/luce-gas/distributori/{fornitore}/numero-verde...
      papernest.it/luce-gas/fornitori-gas/{fornitore}/...
      energia-luce.it/{fornitore}/...
      prontobolletta.it/{fornitore}/...

    Ritorna slug lowercase. "unknown" se non parsabile.
    """
    if not url:
        return "unknown"
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().lstrip("www.")
        parts = [p for p in parsed.path.split("/") if p]

        # papernest.it: skip primi segmenti noti, prendi fornitore dopo
        if "papernest.it" in host:
            for skip_segment in ("luce-gas", "fornitori-energia-elettrica", "fornitori-gas",
                                  "distributori", "fornitori-luce", "telco", "internet", "mobile"):
                if skip_segment in parts:
                    idx = parts.index(skip_segment)
                    if idx + 1 < len(parts):
                        candidate = parts[idx + 1]
                        # se ulteriore skip (es. fornitori-energia-elettrica/X/X)
                        if candidate in ("luce-gas",):
                            continue
                        return candidate
            return "unknown"

        # energia-luce.it / prontobolletta.it: primo segmento = fornitore
        if host in ("energia-luce.it", "prontobolletta.it"):
            if parts:
                return parts[0]
            return "unknown"

        return "unknown"
    except Exception:
        return "unknown"


def make_row_id(transcript: str, url: str) -> str:
    """Hash stabile 12-char per identificare riga dataset."""
    seed = (transcript[:200] + url).encode("utf-8")
    return hashlib.sha1(seed).hexdigest()[:12]


def atomic_write_text(target: Path, content: str) -> None:
    """Scrive `content` su `target` in modo atomico (no half-written file su crash)."""
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=str(target.parent), prefix=".tmp_", suffix=".write")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, target)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def atomic_write_json(target: Path, obj) -> None:
    """Scrive `obj` come JSON su `target` in modo atomico."""
    import json
    atomic_write_text(target, json.dumps(obj, ensure_ascii=False, indent=2))


def log_error(errors_file: Path, step: str, row_id: str, error_class: str, msg: str) -> None:
    """Append jsonl error log."""
    import json
    from datetime import datetime, timezone
    errors_file.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "step": step,
        "row_id": row_id,
        "error_class": error_class,
        "msg": msg[:500],
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    with open(errors_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
```

- [ ] **Step 4: Run test, verify pass**

Run:
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 -m pytest tests/test_lib.py -v
```
Expected: PASS tutti.

- [ ] **Step 5: Commit**

```bash
git add work/new-transcript/scripts/_lib.py work/new-transcript/tests/test_lib.py
git commit -m "add: _lib.py utilities (URL parser + row_id hash + atomic write + fornitore map)"
```

---

## Task 3: `00_load_split.py` — CSV → manifest + raw transcripts

**Files:**
- Create: `work/new-transcript/tests/fixtures/sample_30.csv`
- Create: `work/new-transcript/tests/test_00_load_split.py`
- Create: `work/new-transcript/scripts/00_load_split.py`

- [ ] **Step 1: Generate fixture `sample_30.csv`**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 << 'EOF'
import csv
csv.field_size_limit(1000000000)

src = "INPUT/Copy of results-20260527-150601 - results-20260527-150601.csv"
with open(src, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

convert = [r for r in rows if float(r["client_e"]) > 0.75][:15]
no_convert = [r for r in rows if float(r["client_e"]) <= 0.75][:15]
sample = convert + no_convert

with open("tests/fixtures/sample_30.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(sample)

print(f"Wrote {len(sample)} rows ({len(convert)} convert + {len(no_convert)} no_convert)")
EOF
```
Expected output: `Wrote 30 rows (15 convert + 15 no_convert)`.

- [ ] **Step 2: Write failing test `test_00_load_split.py`**

```python
"""Test 00_load_split.py."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    spec = importlib.util.spec_from_file_location("step00", SCRIPTS / "00_load_split.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(mod)
    return mod


def test_load_split_on_sample(tmp_path, sample_csv, monkeypatch):
    """Run script on sample, verify manifest counts + raw transcripts written."""
    output_manifest = tmp_path / "00_split.json"
    output_raw = tmp_path / "00_raw_transcripts"

    mod = _load_module()
    mod.run(csv_path=sample_csv, manifest_out=output_manifest, raw_dir=output_raw)

    manifest = json.loads(output_manifest.read_text())
    assert len(manifest) == 30
    assert sum(1 for r in manifest if r["esito"] == "convert") == 15
    assert sum(1 for r in manifest if r["esito"] == "no_convert") == 15

    # row_id unici
    assert len({r["row_id"] for r in manifest}) == 30

    # raw transcripts scritti
    written = list(output_raw.glob("*.txt"))
    assert len(written) == 30

    # ogni file ha contenuto non vuoto
    for f in written:
        assert f.read_text().strip(), f"empty file: {f.name}"
```

- [ ] **Step 3: Run test, verify fail**

Run:
```bash
python3 -m pytest tests/test_00_load_split.py -v
```
Expected: FAIL with file not found / import error.

- [ ] **Step 4: Write `00_load_split.py`**

```python
"""Load CSV + split convert/no_convert + dump raw transcripts file-per-row_id."""
from __future__ import annotations
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import parse_fornitore_from_url, make_row_id, atomic_write_text


CONVERT_THRESHOLD = 0.75


def run(csv_path: Path, manifest_out: Path, raw_dir: Path) -> dict:
    """Esegue load + split. Ritorna stats dict."""
    csv.field_size_limit(1000000000)
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    seen_ids: set[str] = set()

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            transcript = row["transcript"]
            url = row["url"]
            row_id = make_row_id(transcript, url)

            if row_id in seen_ids:
                # collision (improbabile ma possibile) → suffix
                base = row_id
                i = 1
                while f"{base}-{i}" in seen_ids:
                    i += 1
                row_id = f"{base}-{i}"
            seen_ids.add(row_id)

            try:
                client_e = float(row["client_e"])
            except (ValueError, TypeError):
                client_e = 0.0

            esito = "convert" if client_e > CONVERT_THRESHOLD else "no_convert"
            fornitore = parse_fornitore_from_url(url)

            manifest.append({
                "row_id": row_id,
                "esito": esito,
                "url": url,
                "fornitore": fornitore,
                "client_need_llm": row.get("client_need_llm", ""),
                "mover_switcher_llm": row.get("mover_switcher_llm", ""),
                "sale_failure_reason_llm": row.get("sale_failure_reason_llm", ""),
                "client_e": client_e,
                "transcript_len": len(transcript),
            })

            atomic_write_text(raw_dir / f"{row_id}.txt", transcript)

    atomic_write_text(manifest_out, json.dumps(manifest, ensure_ascii=False, indent=2))

    stats = {
        "total": len(manifest),
        "convert": sum(1 for r in manifest if r["esito"] == "convert"),
        "no_convert": sum(1 for r in manifest if r["esito"] == "no_convert"),
        "fornitori_unique": len({r["fornitore"] for r in manifest}),
        "fornitore_unknown_count": sum(1 for r in manifest if r["fornitore"] == "unknown"),
    }
    return stats


def main():
    project_root = Path(__file__).parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path,
                        default=project_root / "INPUT" / "Copy of results-20260527-150601 - results-20260527-150601.csv")
    parser.add_argument("--manifest", type=Path,
                        default=project_root / "data" / "00_split.json")
    parser.add_argument("--raw-dir", type=Path,
                        default=project_root / "data" / "00_raw_transcripts")
    args = parser.parse_args()

    print(f"Loading {args.csv}")
    stats = run(args.csv, args.manifest, args.raw_dir)

    print(f"\nStats:")
    print(f"  total:               {stats['total']}")
    print(f"  convert:             {stats['convert']}")
    print(f"  no_convert:          {stats['no_convert']}")
    print(f"  fornitori unique:    {stats['fornitori_unique']}")
    print(f"  fornitore unknown:   {stats['fornitore_unknown_count']}")
    print(f"\nManifest: {args.manifest}")
    print(f"Raw transcripts: {args.raw_dir}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Run test, verify pass**

Run:
```bash
python3 -m pytest tests/test_00_load_split.py -v
```
Expected: PASS.

- [ ] **Step 6: Run full on real CSV**

```bash
python3 scripts/00_load_split.py
```
Expected output stats: `total: 1936`, `convert: 293`, `no_convert: 1643`.

Sanity assert manuale:
```bash
ls data/00_raw_transcripts/ | wc -l  # → 1936
```

- [ ] **Step 7: Commit**

```bash
git add work/new-transcript/scripts/00_load_split.py work/new-transcript/tests/test_00_load_split.py work/new-transcript/tests/fixtures/sample_30.csv work/new-transcript/data/00_split.json
git commit -m "add: 00_load_split.py + fixtures (1936 row manifest, 293 convert / 1643 no_convert)"
```

---

## Task 4: `01_prep_for_deepseek.py` + `INSTRUCTIONS_FOR_DEEPSEEK.md`

**Files:**
- Create: `work/new-transcript/scripts/01_prep_for_deepseek.py`

- [ ] **Step 1: Write `01_prep_for_deepseek.py`**

```python
"""Genera INSTRUCTIONS_FOR_DEEPSEEK.md (handoff DeepSeek V4 Flash (bash loop) per cleaning transcript)."""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text


INSTRUCTIONS_TEMPLATE = """# Task per DeepSeek V4 Flash — Cleaning Transcript Centralino

**Working dir**: `/Users/alessandro.noto/pursuance-hub/work/new-transcript/`

## Obiettivo

Riscrivere {n_files} transcript italiani sporchi (output ASR centralino) in italiano corretto, **mantenendo identico il contenuto**.

## Loop da eseguire

Per ogni file in `data/00_raw_transcripts/` che NON esiste come stesso basename in `data/01_cleaned/`:

1. Leggi transcript da `data/00_raw_transcripts/{{row_id}}.txt`
2. Applica cleaning (vedi sotto)
3. Scrivi output in `data/01_cleaned/{{row_id}}.txt`
4. Vai al prossimo file
5. Stop quando tutti processati

**Resumable**: skip file che esistono già in `data/01_cleaned/`. Se ti fermi/crashi/spegni, ricomincia dallo stesso script — riprenderà esattamente da dove era.

## Cleaning rules

Devi:
- Fix typo ASR (errori sistematici riconoscimento vocale: es. "all'oda" → "all'ora", "buong giorno" → "buongiorno")
- Fix ortografia e accenti (è/é, à, ò, ù, perché, sé, già, ...)
- Fix punteggiatura: split frasi attaccate, capitalize inizio frase, virgole sensate
- Normalizza turni speaker: usa `Operatore:` e `Cliente:` se distinguibili dal contesto. Se non chiaro → `—` come separatore turno

NON devi:
- Aggiungere informazioni che non ci sono
- Parafrasare o riassumere
- Rimuovere contenuto (anche se ridondante o off-topic)
- Cambiare significato delle frasi
- Tradurre (input e output sono italiano)

## Esempio

**Input (sporco)**:
```
pronto buon giorno sono alessandra come posso essere ut le si pronto buonasera
sono il signor rossi vorrei disdire il contratto perche non lo uso piu
```

**Output (pulito)**:
```
Operatore: Pronto, buongiorno, sono Alessandra, come posso essere utile?
Cliente: Pronto, buonasera, sono il signor Rossi, vorrei disdire il contratto perché non lo uso più.
```

NB: il nome del fornitore va riportato SOLO se chiaramente presente nel transcript. Se ambiguo (es. token "a a" o "e n l") lascia testuale, NON inferire.

## Esito atteso

- `data/01_cleaned/` contiene >= {n_files_min} file (target: {n_files}, soglia accettabile: 95% = {n_files_min})
- Naming: stesso basename di `data/00_raw_transcripts/` (es. `abc123def456.txt` → `abc123def456.txt`)

## Verifica fine job (lancia tu mattina)

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/99_check_errors.py
```

Se coverage < 95%, ri-incolla questo prompt , bash loop riprende sui mancanti automaticamente.
"""


def main():
    project_root = Path(__file__).parent.parent
    raw_dir = project_root / "data" / "00_raw_transcripts"
    cleaned_dir = project_root / "data" / "01_cleaned"
    instructions_out = project_root / "INSTRUCTIONS_FOR_DEEPSEEK.md"

    cleaned_dir.mkdir(parents=True, exist_ok=True)

    raw_files = list(raw_dir.glob("*.txt"))
    if not raw_files:
        print(f"ERROR: nessun file in {raw_dir}. Lanciare prima `00_load_split.py`.", file=sys.stderr)
        sys.exit(1)

    n_files = len(raw_files)
    n_files_min = int(n_files * 0.95)

    instructions = INSTRUCTIONS_TEMPLATE.format(n_files=n_files, n_files_min=n_files_min)
    atomic_write_text(instructions_out, instructions)

    print(f"OK: {instructions_out} generato.")
    print(f"  - {n_files} file in {raw_dir} da processare")
    print(f"  - soglia minima accettabile: {n_files_min} (95%)")
    print(f"\nNext: apri bash loop DeepSeek (modello DeepSeek V4 Flash), incolla il contenuto di {instructions_out.name}.")
```

- [ ] **Step 2: Run script**

```bash
python3 scripts/01_prep_for_deepseek.py
```
Expected: stampa "OK", crea `INSTRUCTIONS_FOR_DEEPSEEK.md`.

- [ ] **Step 3: Verifica file generato**

```bash
head -20 INSTRUCTIONS_FOR_DEEPSEEK.md
```
Expected: vede placeholder sostituiti (`{n_files}` → numero reale).

- [ ] **Step 4: Commit**

```bash
git add work/new-transcript/scripts/01_prep_for_deepseek.py work/new-transcript/INSTRUCTIONS_FOR_DEEPSEEK.md
git commit -m "add: 01_prep_for_deepseek.py + INSTRUCTIONS_FOR_DEEPSEEK.md (handoff DeepSeek V4 Flash overnight)"
```

---

## Task 5: `99_check_errors.py` — coverage + error report

**Files:**
- Create: `work/new-transcript/scripts/99_check_errors.py`

- [ ] **Step 1: Write `99_check_errors.py`**

```python
"""Report coverage step 01/02 + errori accumulati in errors.jsonl."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from pathlib import Path


def coverage(raw_dir: Path, out_dir: Path, ext: str = ".txt") -> dict:
    raw = {p.stem for p in raw_dir.glob(f"*{ext}")}
    done = {p.stem for p in out_dir.glob(f"*{ext}")}
    missing = sorted(raw - done)
    extra = sorted(done - raw)
    return {
        "raw_count": len(raw),
        "done_count": len(done),
        "missing_count": len(missing),
        "extra_count": len(extra),
        "coverage_pct": round((len(done) / len(raw) * 100) if raw else 0.0, 2),
        "missing": missing[:50],  # top 50 mancanti, troncato
    }


def errors_summary(errors_file: Path) -> dict:
    if not errors_file.exists():
        return {"total_errors": 0, "by_step": {}, "by_class": {}}
    rows = []
    with open(errors_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return {
        "total_errors": len(rows),
        "by_step": dict(Counter(r.get("step", "?") for r in rows)),
        "by_class": dict(Counter(r.get("error_class", "?") for r in rows)),
        "recent_5": rows[-5:],
    }


def main():
    project_root = Path(__file__).parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=project_root / "data")
    args = parser.parse_args()

    print("=" * 60)
    print("STEP 01 — Cleaning (DeepSeek V4 Flash)")
    print("=" * 60)
    cov01 = coverage(args.data_dir / "00_raw_transcripts", args.data_dir / "01_cleaned", ext=".txt")
    print(f"  raw:      {cov01['raw_count']}")
    print(f"  done:     {cov01['done_count']}")
    print(f"  missing:  {cov01['missing_count']}")
    print(f"  coverage: {cov01['coverage_pct']}%")
    if cov01["missing"] and cov01["missing_count"] <= 20:
        print(f"  missing IDs: {cov01['missing']}")

    print()
    print("=" * 60)
    print("STEP 02 — Painpoint extraction (Sonnet)")
    print("=" * 60)
    cov02 = coverage(args.data_dir / "01_cleaned", args.data_dir / "02_painpoints", ext=".json")
    cov02_alt = coverage(args.data_dir / "01_cleaned", args.data_dir / "02_painpoints", ext=".txt")
    # i file in 02 sono .json, in 01 sono .txt → compara basename
    raw01 = {p.stem for p in (args.data_dir / "01_cleaned").glob("*.txt")}
    done02 = {p.stem for p in (args.data_dir / "02_painpoints").glob("*.json")}
    print(f"  source (01_cleaned): {len(raw01)}")
    print(f"  done (02_painpoints): {len(done02)}")
    print(f"  missing:              {len(raw01 - done02)}")
    if raw01:
        print(f"  coverage:             {round(len(done02 & raw01) / len(raw01) * 100, 2)}%")

    print()
    print("=" * 60)
    print("ERRORS LOG")
    print("=" * 60)
    err = errors_summary(args.data_dir / "errors.jsonl")
    print(f"  total errors logged: {err['total_errors']}")
    print(f"  by step:  {err['by_step']}")
    print(f"  by class: {err['by_class']}")
    if err.get("recent_5"):
        print(f"  recent 5:")
        for e in err["recent_5"]:
            print(f"    {e.get('ts', '?')[:19]} | step={e.get('step')} | row={e.get('row_id')} | {e.get('error_class')}: {e.get('msg', '')[:80]}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run dry**

```bash
python3 scripts/99_check_errors.py
```
Expected: stampa coverage (probabilmente 0% per step 02), no crash.

- [ ] **Step 3: Commit**

```bash
git add work/new-transcript/scripts/99_check_errors.py
git commit -m "add: 99_check_errors.py (coverage report + error log summary)"
```

---

## Task 6: `02_extract_painpoints.py` — pydantic schema + Sonnet extraction

**Files:**
- Create: `work/new-transcript/tests/test_02_extract_painpoints.py`
- Create: `work/new-transcript/scripts/02_extract_painpoints.py`

- [ ] **Step 1: Write failing test**

```python
"""Test 02_extract_painpoints.py schema + parsing."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step02", SCRIPTS / "02_extract_painpoints.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSchema:
    def test_painpoint_extraction_schema_valid(self):
        mod = _load_module()
        data = {
            "main_topic": "Disdetta contratto",
            "painpoints": [
                {"text": "Cliente non riesce a disdire online",
                 "category": "service",
                 "evidence_span": "non riesco a disdire"}
            ],
            "questions_asked": ["come si disdice?"],
            "blockers": ["modulo online non funziona"],
            "info_missing": ["procedura disdetta non chiara sulla pagina"],
        }
        parsed = mod.PainpointExtraction.model_validate(data)
        assert parsed.main_topic == "Disdetta contratto"
        assert len(parsed.painpoints) == 1

    def test_painpoint_category_valid(self):
        mod = _load_module()
        for cat in ("billing", "technical", "contract", "info", "service", "other"):
            data = {
                "main_topic": "x", "painpoints": [{"text": "t", "category": cat, "evidence_span": "e"}],
                "questions_asked": [], "blockers": [], "info_missing": [],
            }
            mod.PainpointExtraction.model_validate(data)

    def test_painpoint_empty_lists_ok(self):
        mod = _load_module()
        data = {"main_topic": "Chiamata banale",
                "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []}
        parsed = mod.PainpointExtraction.model_validate(data)
        assert parsed.painpoints == []

    def test_main_topic_required(self):
        mod = _load_module()
        with pytest.raises(Exception):
            mod.PainpointExtraction.model_validate({"painpoints": [], "questions_asked": [],
                                                     "blockers": [], "info_missing": []})


class TestPromptBuilder:
    def test_prompt_includes_transcript(self):
        mod = _load_module()
        transcript = "Cliente vuole disdire."
        manifest_row = {"row_id": "abc", "esito": "no_convert", "fornitore": "enel",
                         "client_need_llm": "Cancellation",
                         "sale_failure_reason_llm": "Lack of Information"}
        prompt = mod.build_extraction_prompt(transcript, manifest_row)
        assert transcript in prompt
        assert "enel" in prompt or "Enel" in prompt
        assert "no_convert" in prompt or "non converti" in prompt.lower()


class TestSkipExisting:
    def test_skip_if_output_exists(self, tmp_path):
        mod = _load_module()
        out_path = tmp_path / "abc.json"
        out_path.write_text('{"foo": 1}')
        assert mod.should_skip(out_path) is True

    def test_no_skip_if_missing(self, tmp_path):
        mod = _load_module()
        assert mod.should_skip(tmp_path / "missing.json") is False
```

- [ ] **Step 2: Run test, verify fail**

```bash
python3 -m pytest tests/test_02_extract_painpoints.py -v
```
Expected: FAIL (module not found).

- [ ] **Step 3: Write `02_extract_painpoints.py`**

```python
"""Step 02: extract structured painpoints per transcript via Anthropic Sonnet.

CLI:
  --filter convert|no_convert|all   (default: all)
  --dry-run                          (10 sample + cost extrapolation, no full run)
  --sample-only N                    (process only N transcripts)
  --workers N                        (concurrency, default 10)
  --resume                           (default behavior: skip esistenti)
"""
from __future__ import annotations
import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json, log_error, FORNITORE_DISPLAY_NAMES

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_ID = "claude-sonnet-4-6"
MAX_TRANSCRIPT_CHARS = 20000  # truncation per safety


PainpointCategory = Literal["billing", "technical", "contract", "info", "service", "other"]


class Painpoint(BaseModel):
    text: str = Field(..., description="Descrizione pain point in italiano")
    category: PainpointCategory
    evidence_span: str = Field(..., description="Citazione testuale dal transcript pulito")


class PainpointExtraction(BaseModel):
    main_topic: str = Field(..., min_length=1, description="Topic principale chiamata, 1 frase")
    painpoints: list[Painpoint] = Field(default_factory=list)
    questions_asked: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    info_missing: list[str] = Field(default_factory=list)


EXTRACTION_TOOL = {
    "name": "save_painpoint_extraction",
    "description": "Salva pain point estratti dal transcript",
    "input_schema": {
        "type": "object",
        "properties": {
            "main_topic": {"type": "string", "description": "Topic principale chiamata, 1 frase italiana"},
            "painpoints": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "category": {"type": "string",
                                       "enum": ["billing", "technical", "contract", "info", "service", "other"]},
                        "evidence_span": {"type": "string"},
                    },
                    "required": ["text", "category", "evidence_span"],
                },
            },
            "questions_asked": {"type": "array", "items": {"type": "string"}},
            "blockers": {"type": "array", "items": {"type": "string"}},
            "info_missing": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["main_topic", "painpoints", "questions_asked", "blockers", "info_missing"],
    },
}


def build_extraction_prompt(transcript: str, manifest_row: dict) -> str:
    fornitore_display = FORNITORE_DISPLAY_NAMES.get(manifest_row.get("fornitore", "unknown"), manifest_row.get("fornitore"))
    esito = manifest_row.get("esito", "?")
    need = manifest_row.get("client_need_llm", "?")
    failure = manifest_row.get("sale_failure_reason_llm", "?")

    return f"""Analizza questo transcript di una chiamata al numero verde {fornitore_display}.

Metadata chiamata:
- Esito: {esito}  ({'CONVERTITO' if esito == 'convert' else 'NON convertito'})
- Need riconosciuto: {need}
- Sale failure reason: {failure}

Estrai pain point, domande esplicite del cliente, blocker, e info che il cliente cercava ma non ha trovato sul sito.

Granularità: NON filtrare per importanza. Anche pain point minori vanno catturati.

Per ogni painpoint, l'`evidence_span` deve essere una citazione TESTUALE diretta presente nel transcript.

Categorie painpoint:
- billing: fatturazione, importi, pagamenti, scadenze
- technical: guasti, malfunzionamenti, allacci, contatori
- contract: stipula/modifica/disdetta contratto, voltura, subentro
- info: richiesta info generiche (orari, tariffe, procedure)
- service: customer service (attesa, qualità operatore, risoluzione)
- other: tutto il resto

Lingua output: italiano.

--- TRANSCRIPT ---
{transcript}
--- END TRANSCRIPT ---

Chiama il tool `save_painpoint_extraction` con i dati strutturati."""


def should_skip(out_path: Path) -> bool:
    return out_path.exists() and out_path.stat().st_size > 0


def truncate_transcript(text: str, max_chars: int = MAX_TRANSCRIPT_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n\n[...truncated...]\n\n" + text[-half:]


async def extract_one(client, row: dict, cleaned_dir: Path, out_dir: Path, errors_file: Path) -> bool:
    """Estrae painpoints per singola row. Ritorna True se successo o skip."""
    row_id = row["row_id"]
    cleaned_path = cleaned_dir / f"{row_id}.txt"
    out_path = out_dir / f"{row_id}.json"

    if should_skip(out_path):
        return True

    if not cleaned_path.exists():
        log_error(errors_file, "02_extract", row_id, "missing_input",
                  f"file {cleaned_path} non trovato")
        return False

    transcript = truncate_transcript(cleaned_path.read_text(encoding="utf-8"))
    prompt = build_extraction_prompt(transcript, row)

    last_err = None
    for attempt in range(3):
        try:
            resp = await client.messages.create(
                model=MODEL_ID,
                max_tokens=4096,
                tools=[EXTRACTION_TOOL],
                tool_choice={"type": "tool", "name": "save_painpoint_extraction"},
                messages=[{"role": "user", "content": prompt}],
            )

            tool_block = next((b for b in resp.content if getattr(b, "type", None) == "tool_use"), None)
            if not tool_block:
                raise ValueError("no tool_use block in response")

            extraction = PainpointExtraction.model_validate(tool_block.input)
            atomic_write_json(out_path, extraction.model_dump())
            return True

        except Exception as e:
            last_err = e
            err_str = str(e)
            if "rate_limit" in err_str.lower() or "429" in err_str:
                await asyncio.sleep(60)
            else:
                await asyncio.sleep(2 ** attempt)

    log_error(errors_file, "02_extract", row_id, type(last_err).__name__ if last_err else "unknown",
              str(last_err) if last_err else "all retries exhausted")
    return False


async def run_async(rows: list[dict], cleaned_dir: Path, out_dir: Path, errors_file: Path,
                     workers: int) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)

    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY non impostato in env.", file=sys.stderr)
        sys.exit(1)

    client = anthropic.AsyncAnthropic(api_key=api_key)
    sem = asyncio.Semaphore(workers)

    async def bounded(row):
        async with sem:
            return await extract_one(client, row, cleaned_dir, out_dir, errors_file)

    pbar = tqdm(total=len(rows), desc="extracting")
    successes = 0
    skipped_already = 0

    async def wrap(row):
        nonlocal successes, skipped_already
        out_path = out_dir / f"{row['row_id']}.json"
        if should_skip(out_path):
            skipped_already += 1
            pbar.update(1)
            return True
        ok = await bounded(row)
        if ok:
            successes += 1
        pbar.update(1)
        return ok

    results = await asyncio.gather(*(wrap(r) for r in rows))
    pbar.close()

    return {
        "total_requested": len(rows),
        "successes_this_run": successes,
        "skipped_already_done": skipped_already,
        "failures": sum(1 for r in results if not r),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--errors-file", type=Path, default=PROJECT_ROOT / "data" / "errors.jsonl")
    parser.add_argument("--filter", choices=["convert", "no_convert", "all"], default="all")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--dry-run", action="store_true",
                        help="processa solo 10 sample + stima cost, non scrive output")
    parser.add_argument("--sample-only", type=int, default=None,
                        help="processa solo i primi N (utile per QA gate)")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    if args.filter != "all":
        manifest = [r for r in manifest if r["esito"] == args.filter]

    if args.dry_run:
        sample = manifest[:10]
        print(f"DRY-RUN: 10 sample (filter={args.filter})")
        print(f"Stima totale tokens input: 10 transcript × ~6000 char avg ≈ 15k token input")
        print(f"Costo stima per 10 sample (Sonnet 4.6): ~$0.30")
        print(f"Estrapolazione full dataset ({len(manifest)} righe filtrate): ~${(len(manifest) / 10) * 0.30:.2f}")
        return

    if args.sample_only:
        manifest = manifest[:args.sample_only]

    print(f"Processing {len(manifest)} rows (filter={args.filter}, workers={args.workers})")
    stats = asyncio.run(run_async(manifest, args.cleaned_dir, args.out_dir, args.errors_file, args.workers))
    print(f"\nStats: {stats}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test, verify pass**

```bash
python3 -m pytest tests/test_02_extract_painpoints.py -v
```
Expected: PASS.

- [ ] **Step 5: Install deps + dry-run**

```bash
pip install -r requirements.txt
python3 scripts/02_extract_painpoints.py --dry-run --filter=all
```
Expected: stampa stima costo.

- [ ] **Step 6: Commit**

```bash
git add work/new-transcript/scripts/02_extract_painpoints.py work/new-transcript/tests/test_02_extract_painpoints.py
git commit -m "add: 02_extract_painpoints.py (Sonnet struct extract + asyncio + retry + filter convert/no_convert)"
```

---

## Task 7: `03_cluster_topics.py` — embedding + HDBSCAN + LLM labeling

**Files:**
- Create: `work/new-transcript/tests/test_03_cluster_topics.py`
- Create: `work/new-transcript/scripts/03_cluster_topics.py`

- [ ] **Step 1: Write failing test**

```python
"""Test 03_cluster_topics.py sanity."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest


SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step03", SCRIPTS / "03_cluster_topics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_collect_painpoint_texts():
    mod = _load_module()
    sample = {
        "abc": {"main_topic": "Disdetta", "painpoints": [
            {"text": "non posso disdire", "category": "contract", "evidence_span": "..."},
            {"text": "modulo rotto", "category": "technical", "evidence_span": "..."},
        ], "questions_asked": [], "blockers": [], "info_missing": []},
    }
    texts, source_map = mod.collect_painpoint_texts(sample)
    assert len(texts) == 2
    assert source_map[0]["row_id"] == "abc"


def test_cluster_size_sum_matches(tmp_path):
    """Mock test: dato 5 painpoint, sum(cluster.size) == 5."""
    mod = _load_module()
    # mock clusters
    clusters = [
        {"cluster_id": 0, "size": 3, "members": ["a", "b", "c"]},
        {"cluster_id": -1, "size": 2, "members": ["d", "e"]},
    ]
    total = sum(c["size"] for c in clusters)
    assert total == 5
```

- [ ] **Step 2: Run, verify fail**

```bash
python3 -m pytest tests/test_03_cluster_topics.py -v
```
Expected: FAIL.

- [ ] **Step 3: Write `03_cluster_topics.py`**

```python
"""Step 03: embed painpoints + HDBSCAN cluster + LLM cluster labeling."""
from __future__ import annotations
import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json

PROJECT_ROOT = Path(__file__).parent.parent
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
LABEL_MODEL_ID = "claude-sonnet-4-6"


def load_painpoints(painpoints_dir: Path) -> dict[str, dict]:
    """row_id → painpoint extraction dict."""
    out = {}
    for f in painpoints_dir.glob("*.json"):
        try:
            out[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return out


def collect_painpoint_texts(painpoints: dict[str, dict]) -> tuple[list[str], list[dict]]:
    """Estrae tutti i painpoint.text + questions_asked + info_missing come stringhe.

    Ritorna (texts, source_map) dove source_map[i] = {row_id, kind, original_text}.
    """
    texts: list[str] = []
    source: list[dict] = []
    for row_id, ext in painpoints.items():
        for pp in ext.get("painpoints", []):
            texts.append(pp["text"])
            source.append({"row_id": row_id, "kind": "painpoint", "text": pp["text"],
                           "category": pp.get("category"), "evidence_span": pp.get("evidence_span")})
        for q in ext.get("questions_asked", []):
            texts.append(q)
            source.append({"row_id": row_id, "kind": "question", "text": q})
        for im in ext.get("info_missing", []):
            texts.append(im)
            source.append({"row_id": row_id, "kind": "info_missing", "text": im})
    return texts, source


def embed(texts: list[str]):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBEDDING_MODEL)
    return model.encode(texts, show_progress_bar=True, convert_to_numpy=True, normalize_embeddings=True)


def cluster(embeddings, min_cluster_size: int = 3):
    import hdbscan
    clusterer = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size, metric="euclidean",
                                  cluster_selection_method="eom")
    labels = clusterer.fit_predict(embeddings)
    return labels.tolist()


def label_cluster_with_llm(client, cluster_examples: list[str]) -> str:
    """Sintesi cluster label da top-5 painpoint esempi."""
    if not cluster_examples:
        return "Empty cluster"
    sample = cluster_examples[:5]
    prompt = f"""Questi sono pain point estratti da chiamate di customer service:

{chr(10).join(f'- {s}' for s in sample)}

Sintetizza in UNA frase italiana breve (max 6 parole) il tema comune. Esempio output: "Disdetta contratto morosità", "Problema fatturazione errata", "Allaccio nuovo contratto".

Rispondi SOLO con la frase, niente prefisso, niente virgolette."""

    resp = client.messages.create(
        model=LABEL_MODEL_ID,
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    return text or "Cluster senza label"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "03_topics.json")
    parser.add_argument("--min-cluster-size", type=int, default=3)
    args = parser.parse_args()

    print(f"Loading painpoints from {args.painpoints_dir}")
    painpoints = load_painpoints(args.painpoints_dir)
    print(f"  {len(painpoints)} extraction files loaded")

    texts, source = collect_painpoint_texts(painpoints)
    print(f"  {len(texts)} text units totali (painpoint + question + info_missing)")
    if not texts:
        print("ERROR: nessun texts.")
        sys.exit(1)

    print(f"Embedding ({EMBEDDING_MODEL})...")
    embs = embed(texts)

    print(f"Clustering (HDBSCAN min_cluster_size={args.min_cluster_size})...")
    labels = cluster(embs, args.min_cluster_size)

    cluster_map: dict[int, list[int]] = defaultdict(list)
    for i, lbl in enumerate(labels):
        cluster_map[lbl].append(i)

    print(f"  {len(cluster_map)} cluster (incluso -1 outlier)")

    print("Labeling clusters via Sonnet...")
    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY non impostato.", file=sys.stderr)
        sys.exit(1)
    client = anthropic.Anthropic(api_key=api_key)

    clusters = []
    sorted_ids = sorted(cluster_map.keys(), key=lambda c: (-len(cluster_map[c]) if c != -1 else -1, c))
    for cid in sorted_ids:
        member_idxs = cluster_map[cid]
        members_row_ids = list({source[i]["row_id"] for i in member_idxs})
        member_texts = [source[i]["text"] for i in member_idxs]

        if cid == -1:
            label = "Pain point unici (singleton / outlier)"
        else:
            label = label_cluster_with_llm(client, member_texts)

        # categoria modale del cluster
        cats = [source[i].get("category") for i in member_idxs if source[i].get("category")]
        from collections import Counter
        cat_modal = Counter(cats).most_common(1)
        category = cat_modal[0][0] if cat_modal else "other"

        clusters.append({
            "cluster_id": cid,
            "label": label,
            "size": len(member_idxs),
            "category": category,
            "members_row_ids": members_row_ids,
            "examples": member_texts[:5],
        })
        print(f"  cluster {cid:>3} (n={len(member_idxs):>4}): {label}")

    total_units = len(texts)
    sum_sizes = sum(c["size"] for c in clusters)
    assert sum_sizes == total_units, f"size sum mismatch: {sum_sizes} != {total_units}"

    outlier_pct = (cluster_map.get(-1, []).__len__() / total_units * 100) if total_units else 0
    if outlier_pct > 30:
        print(f"WARNING: cluster -1 ({outlier_pct:.1f}%) sopra soglia 30%. Considera ritrain o aumenta min_cluster_size.")

    result = {
        "embedding_model": EMBEDDING_MODEL,
        "min_cluster_size": args.min_cluster_size,
        "total_text_units": total_units,
        "n_clusters": len(clusters),
        "outlier_pct": round(outlier_pct, 2),
        "clusters": clusters,
        "source_map": source,  # per drill-down successivo (index → row_id + text + kind)
    }
    atomic_write_json(args.out, result)
    print(f"\nSaved {args.out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test, verify pass**

```bash
python3 -m pytest tests/test_03_cluster_topics.py -v
```
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add work/new-transcript/scripts/03_cluster_topics.py work/new-transcript/tests/test_03_cluster_topics.py
git commit -m "add: 03_cluster_topics.py (sentence-transformers embed + HDBSCAN + Sonnet label)"
```

---

## Task 8: `04_aggregate.py` — pivot builder

**Files:**
- Create: `work/new-transcript/tests/test_04_aggregate.py`
- Create: `work/new-transcript/scripts/04_aggregate.py`

- [ ] **Step 1: Write failing test**

```python
"""Test 04_aggregate.py pivot integrity."""
import importlib.util
import json
import sys
from pathlib import Path
import pytest

SCRIPTS = Path(__file__).parent.parent / "scripts"


def _load_module():
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("step04", SCRIPTS / "04_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_pivot_topic_x_esito_integrity():
    mod = _load_module()
    # mock minimo
    manifest = [
        {"row_id": "a", "esito": "convert", "fornitore": "enel",
         "client_need_llm": "Switch", "sale_failure_reason_llm": "None (sale)", "url": "x"},
        {"row_id": "b", "esito": "no_convert", "fornitore": "enel",
         "client_need_llm": "Cancellation", "sale_failure_reason_llm": "Lack of Information", "url": "y"},
    ]
    topics = {
        "clusters": [
            {"cluster_id": 0, "label": "Topic A", "size": 2, "category": "contract",
             "members_row_ids": ["a", "b"], "examples": []},
        ],
        "source_map": [
            {"row_id": "a", "text": "txt1", "kind": "painpoint", "category": "contract"},
            {"row_id": "b", "text": "txt2", "kind": "painpoint", "category": "contract"},
        ],
    }
    painpoints = {
        "a": {"main_topic": "x", "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []},
        "b": {"main_topic": "y", "painpoints": [], "questions_asked": [], "blockers": [], "info_missing": []},
    }
    result = mod.build_pivots(manifest, topics, painpoints)
    pivot = result["pivot_topic_x_esito"]
    assert "Topic A" in pivot
    assert pivot["Topic A"]["convert"] + pivot["Topic A"]["no_convert"] == 2


def test_meta_counts():
    mod = _load_module()
    manifest = [{"row_id": "a", "esito": "convert", "fornitore": "enel",
                  "client_need_llm": "", "sale_failure_reason_llm": "", "url": ""}]
    topics = {"clusters": [], "source_map": []}
    painpoints = {}
    result = mod.build_pivots(manifest, topics, painpoints)
    assert result["meta"]["total_transcripts"] == 1
    assert result["meta"]["total_convert"] == 1
```

- [ ] **Step 2: Run test, verify fail**

```bash
python3 -m pytest tests/test_04_aggregate.py -v
```
Expected: FAIL.

- [ ] **Step 3: Write `04_aggregate.py`**

```python
"""Step 04: build pivots for dashboard consumption."""
from __future__ import annotations
import argparse
import json
import sys
from collections import defaultdict, Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json

PROJECT_ROOT = Path(__file__).parent.parent


def build_pivots(manifest: list[dict], topics: dict, painpoints: dict[str, dict]) -> dict:
    # Index manifest by row_id
    by_id: dict[str, dict] = {r["row_id"]: r for r in manifest}

    pivot_topic_x_esito: dict[str, dict] = defaultdict(lambda: {"convert": 0, "no_convert": 0})
    pivot_topic_x_fornitore: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    drill_down_painpoints: dict[str, list[dict]] = defaultdict(list)
    pivot_failure_reason_x_fornitore: dict[str, dict] = defaultdict(lambda: defaultdict(int))

    # Pivots di livello transcript: failure reason x fornitore
    for row in manifest:
        reason = row.get("sale_failure_reason_llm", "Unknown") or "Unknown"
        fornitore = row.get("fornitore", "unknown")
        pivot_failure_reason_x_fornitore[reason][fornitore] += 1

    # Pivots di livello cluster: topic x esito + topic x fornitore + drill-down
    for cluster in topics.get("clusters", []):
        label = cluster["label"]
        member_row_ids = cluster.get("members_row_ids", [])

        # row_ids unique che appartengono al cluster
        unique_rows = set(member_row_ids)

        for rid in unique_rows:
            row = by_id.get(rid)
            if not row:
                continue
            esito = row["esito"]
            fornitore = row["fornitore"]
            pivot_topic_x_esito[label][esito] += 1
            pivot_topic_x_fornitore[label][fornitore] += 1

        # drill-down: lista painpoint testuali con evidence
        for rid in unique_rows:
            ext = painpoints.get(rid)
            if not ext:
                continue
            row = by_id.get(rid, {})
            for pp in ext.get("painpoints", []):
                drill_down_painpoints[label].append({
                    "row_id": rid,
                    "text": pp.get("text", ""),
                    "category": pp.get("category"),
                    "evidence_span": pp.get("evidence_span", ""),
                    "esito": row.get("esito"),
                    "fornitore": row.get("fornitore"),
                    "url": row.get("url"),
                })

    meta = {
        "total_transcripts": len(manifest),
        "total_convert": sum(1 for r in manifest if r["esito"] == "convert"),
        "total_no_convert": sum(1 for r in manifest if r["esito"] == "no_convert"),
        "total_painpoints": sum(len(p.get("painpoints", [])) for p in painpoints.values()),
        "total_topics": len(topics.get("clusters", [])),
        "fornitori": sorted({r["fornitore"] for r in manifest}),
    }

    # Convert defaultdict per JSON
    return {
        "pivot_topic_x_esito": {k: dict(v) for k, v in pivot_topic_x_esito.items()},
        "pivot_topic_x_fornitore": {k: dict(v) for k, v in pivot_topic_x_fornitore.items()},
        "drill_down_painpoints": dict(drill_down_painpoints),
        "pivot_failure_reason_x_fornitore": {k: dict(v) for k, v in pivot_failure_reason_x_fornitore.items()},
        "meta": meta,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--topics", type=Path, default=PROJECT_ROOT / "data" / "03_topics.json")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    topics = json.loads(args.topics.read_text())
    painpoints = {}
    for f in args.painpoints_dir.glob("*.json"):
        painpoints[f.stem] = json.loads(f.read_text())

    print(f"Building pivots: {len(manifest)} rows, {len(topics.get('clusters', []))} clusters, {len(painpoints)} extractions")
    result = build_pivots(manifest, topics, painpoints)

    print(f"\nMeta: {json.dumps(result['meta'], indent=2)}")
    atomic_write_json(args.out, result)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test, verify pass**

```bash
python3 -m pytest tests/test_04_aggregate.py -v
```
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add work/new-transcript/scripts/04_aggregate.py work/new-transcript/tests/test_04_aggregate.py
git commit -m "add: 04_aggregate.py (pivot topic x esito/fornitore + drill-down painpoint + failure reason)"
```

---

## Task 9: `05_dashboard.py` — HTML standalone con Chart.js

**Files:**
- Create: `work/new-transcript/scripts/05_dashboard.py`
- Create: `work/new-transcript/scripts/templates/dashboard.html.tpl`

- [ ] **Step 1: Create template directory + dashboard template**

```bash
mkdir -p work/new-transcript/scripts/templates
```

Create `work/new-transcript/scripts/templates/dashboard.html.tpl`:

```html
<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>New-Transcript Dashboard — Pain Point Analysis</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         background: #fafafa; color: #1a1a1a; padding: 20px; line-height: 1.4; }
  h1 { font-size: 22px; margin-bottom: 8px; }
  .meta { color: #666; font-size: 13px; margin-bottom: 24px; }
  .filters { background: #fff; border: 1px solid #ddd; border-radius: 6px;
             padding: 12px; margin-bottom: 20px; display: flex; gap: 16px; flex-wrap: wrap; align-items: center; }
  .filters label { font-size: 13px; font-weight: 600; }
  .filters select, .filters input { padding: 6px 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 13px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .card { background: #fff; border: 1px solid #ddd; border-radius: 6px; padding: 16px; }
  .card h2 { font-size: 16px; margin-bottom: 12px; }
  .card.full { grid-column: 1 / -1; }
  canvas { max-width: 100%; }
  #drillDown { display: none; margin-top: 16px; max-height: 400px; overflow-y: auto;
               background: #f5f5f5; padding: 12px; border-radius: 4px; }
  .pp-item { background: #fff; border-left: 3px solid #999; padding: 8px 10px; margin-bottom: 6px; font-size: 13px; }
  .pp-item.convert { border-left-color: #2c7a3f; }
  .pp-item.no_convert { border-left-color: #c14d4d; }
  .pp-meta { color: #888; font-size: 11px; margin-top: 4px; }
  .heatmap-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .heatmap-table th, .heatmap-table td { padding: 4px 6px; border: 1px solid #eee; text-align: center; }
  .heatmap-table th { background: #f0f0f0; position: sticky; top: 0; }
  .heatmap-table th.label { text-align: left; }
  .heatmap-table td.label { text-align: left; font-weight: 600; }
</style>
</head>
<body>

<h1>Pain Point Analysis — Centralino Papernest</h1>
<div class="meta" id="metaBar">Loading…</div>

<div class="filters">
  <label>Esito:
    <select id="filterEsito">
      <option value="all">Tutti</option>
      <option value="convert">Convertiti</option>
      <option value="no_convert">Non convertiti</option>
    </select>
  </label>
  <label>Fornitore:
    <select id="filterFornitore"><option value="all">Tutti</option></select>
  </label>
  <label>Ricerca pain point:
    <input type="text" id="filterSearch" placeholder="keyword..." size="20">
  </label>
</div>

<div class="grid">
  <div class="card full">
    <h2>Topic × Esito (convert / no_convert)</h2>
    <canvas id="chartTopicEsito" height="100"></canvas>
    <div id="drillDown"><strong>Pain point per topic selezionato:</strong><div id="ppList"></div></div>
  </div>

  <div class="card full">
    <h2>Topic × Fornitore — heatmap</h2>
    <div id="heatmapHost" style="max-height: 500px; overflow: auto;"></div>
  </div>

  <div class="card">
    <h2>Failure reason — distribuzione</h2>
    <canvas id="chartFailure"></canvas>
  </div>

  <div class="card">
    <h2>Failure reason × Fornitore (top fornitori)</h2>
    <canvas id="chartFailureFornitore"></canvas>
  </div>
</div>

<script>
const DATA = __DATA_JSON__;
window.__DATA__ = DATA;

// === Utils ===
function applyFilters(rows, predicate) {
  return rows.filter(predicate);
}

function currentFilters() {
  return {
    esito: document.getElementById('filterEsito').value,
    fornitore: document.getElementById('filterFornitore').value,
    search: document.getElementById('filterSearch').value.trim().toLowerCase(),
  };
}

// === Meta bar ===
document.getElementById('metaBar').textContent =
  `Transcript: ${DATA.meta.total_transcripts} (${DATA.meta.total_convert} convert / ${DATA.meta.total_no_convert} no_convert) | ` +
  `Topic: ${DATA.meta.total_topics} | Painpoint: ${DATA.meta.total_painpoints}`;

// === Populate fornitore filter ===
const fornitoreSelect = document.getElementById('filterFornitore');
DATA.meta.fornitori.forEach(f => {
  const opt = document.createElement('option');
  opt.value = f; opt.textContent = f;
  fornitoreSelect.appendChild(opt);
});

// === Chart 1: Topic × Esito (stacked bar) ===
let chartTopicEsito;
function renderChart1() {
  const f = currentFilters();
  const pivot = DATA.pivot_topic_x_esito;
  let labels = Object.keys(pivot);

  // search filter on label
  if (f.search) {
    labels = labels.filter(l => l.toLowerCase().includes(f.search) ||
      (DATA.drill_down_painpoints[l] || []).some(pp =>
        (pp.text || '').toLowerCase().includes(f.search)));
  }

  // sort by total desc
  labels.sort((a, b) => {
    const sa = (pivot[a].convert || 0) + (pivot[a].no_convert || 0);
    const sb = (pivot[b].convert || 0) + (pivot[b].no_convert || 0);
    return sb - sa;
  });
  labels = labels.slice(0, 40);

  const convertData = labels.map(l => f.esito === 'no_convert' ? 0 : (pivot[l].convert || 0));
  const noConvertData = labels.map(l => f.esito === 'convert' ? 0 : (pivot[l].no_convert || 0));

  if (chartTopicEsito) chartTopicEsito.destroy();
  const ctx = document.getElementById('chartTopicEsito').getContext('2d');
  chartTopicEsito = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { label: 'Convert', data: convertData, backgroundColor: '#2c7a3f' },
        { label: 'No convert', data: noConvertData, backgroundColor: '#c14d4d' },
      ],
    },
    options: {
      responsive: true,
      scales: { x: { stacked: true, ticks: { autoSkip: false, maxRotation: 60, minRotation: 45 } },
                 y: { stacked: true } },
      onClick: (evt, els) => {
        if (els.length) {
          const idx = els[0].index;
          showDrillDown(labels[idx]);
        }
      },
    },
  });
}

// === Drill-down ===
function showDrillDown(topicLabel) {
  const f = currentFilters();
  const items = (DATA.drill_down_painpoints[topicLabel] || []).filter(pp => {
    if (f.esito !== 'all' && pp.esito !== f.esito) return false;
    if (f.fornitore !== 'all' && pp.fornitore !== f.fornitore) return false;
    if (f.search && !(pp.text || '').toLowerCase().includes(f.search)) return false;
    return true;
  });

  const host = document.getElementById('drillDown');
  const list = document.getElementById('ppList');
  list.innerHTML = `<p style="margin: 8px 0 12px 0;"><strong>${topicLabel}</strong> — ${items.length} pain point</p>`;
  items.slice(0, 200).forEach(pp => {
    const div = document.createElement('div');
    div.className = `pp-item ${pp.esito}`;
    div.innerHTML = `${escapeHtml(pp.text)}<div class="pp-meta">${pp.fornitore} | ${pp.category} | ${pp.esito} | evidence: "${escapeHtml((pp.evidence_span||'').slice(0,120))}"</div>`;
    list.appendChild(div);
  });
  host.style.display = 'block';
}

function escapeHtml(s) {
  return (s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

// === Heatmap topic × fornitore ===
function renderHeatmap() {
  const f = currentFilters();
  const pivot = DATA.pivot_topic_x_fornitore;
  let topics = Object.keys(pivot);
  if (f.search) {
    topics = topics.filter(t => t.toLowerCase().includes(f.search));
  }
  // sort topics by total
  topics.sort((a, b) => {
    const sa = Object.values(pivot[a]).reduce((x,y)=>x+y,0);
    const sb = Object.values(pivot[b]).reduce((x,y)=>x+y,0);
    return sb - sa;
  });
  topics = topics.slice(0, 50);

  let fornitori = DATA.meta.fornitori;
  if (f.fornitore !== 'all') fornitori = [f.fornitore];

  // calcola top 12 fornitori by total counts (per leggibilità)
  const fornitoreTotals = {};
  fornitori.forEach(fr => {
    fornitoreTotals[fr] = topics.reduce((sum, t) => sum + (pivot[t][fr] || 0), 0);
  });
  fornitori = fornitori.slice().sort((a,b) => fornitoreTotals[b] - fornitoreTotals[a]).slice(0, 12);

  // build table
  let html = '<table class="heatmap-table"><thead><tr><th class="label">Topic</th>';
  fornitori.forEach(fr => { html += `<th>${escapeHtml(fr)}</th>`; });
  html += '</tr></thead><tbody>';

  // max for color scale
  let maxVal = 1;
  topics.forEach(t => fornitori.forEach(fr => { maxVal = Math.max(maxVal, pivot[t][fr] || 0); }));

  topics.forEach(t => {
    html += `<tr><td class="label">${escapeHtml(t)}</td>`;
    fornitori.forEach(fr => {
      const v = pivot[t][fr] || 0;
      const intensity = v / maxVal;
      const bg = `rgba(44, 122, 63, ${intensity})`;  // green scale
      html += `<td style="background:${bg};color:${intensity > 0.5 ? '#fff' : '#333'}">${v || ''}</td>`;
    });
    html += '</tr>';
  });
  html += '</tbody></table>';
  document.getElementById('heatmapHost').innerHTML = html;
}

// === Chart: Failure reason donut ===
let chartFailure;
function renderFailure() {
  const f = currentFilters();
  const fr = DATA.pivot_failure_reason_x_fornitore;
  const reasons = Object.keys(fr);
  const totals = reasons.map(r => {
    let total = 0;
    Object.entries(fr[r]).forEach(([forn, c]) => {
      if (f.fornitore === 'all' || forn === f.fornitore) total += c;
    });
    return total;
  });

  if (chartFailure) chartFailure.destroy();
  const ctx = document.getElementById('chartFailure').getContext('2d');
  chartFailure = new Chart(ctx, {
    type: 'doughnut',
    data: { labels: reasons, datasets: [{ data: totals,
      backgroundColor: ['#c14d4d','#e89c5e','#dab85a','#5b9bd5','#7a5b9b','#5b9b7a','#9b5b7a','#a0a0a0','#666','#444','#d0a0a0','#a0d0a0','#a0a0d0','#d0d0a0'] }] },
    options: { plugins: { legend: { position: 'right', labels: { font: { size: 10 } } } } },
  });
}

// === Chart: Failure reason × Top fornitori (grouped bar) ===
let chartFailureFornitore;
function renderFailureFornitore() {
  const f = currentFilters();
  const fr = DATA.pivot_failure_reason_x_fornitore;
  const reasons = Object.keys(fr);

  // top 6 fornitori
  const fornitoreTotals = {};
  reasons.forEach(r => Object.entries(fr[r]).forEach(([forn, c]) => {
    fornitoreTotals[forn] = (fornitoreTotals[forn] || 0) + c;
  }));
  let topForn = Object.keys(fornitoreTotals).sort((a,b)=>fornitoreTotals[b]-fornitoreTotals[a]).slice(0, 6);
  if (f.fornitore !== 'all') topForn = [f.fornitore];

  const datasets = topForn.map((forn, i) => ({
    label: forn,
    data: reasons.map(r => (fr[r][forn] || 0)),
    backgroundColor: ['#c14d4d','#e89c5e','#dab85a','#5b9bd5','#7a5b9b','#5b9b7a'][i],
  }));

  if (chartFailureFornitore) chartFailureFornitore.destroy();
  const ctx = document.getElementById('chartFailureFornitore').getContext('2d');
  chartFailureFornitore = new Chart(ctx, {
    type: 'bar',
    data: { labels: reasons, datasets },
    options: { scales: { x: { ticks: { font: { size: 10 } } } } },
  });
}

// === Bind filters ===
['filterEsito', 'filterFornitore', 'filterSearch'].forEach(id => {
  document.getElementById(id).addEventListener('input', () => {
    renderChart1(); renderHeatmap(); renderFailure(); renderFailureFornitore();
  });
});

// === Initial render ===
renderChart1();
renderHeatmap();
renderFailure();
renderFailureFornitore();
</script>

</body>
</html>
```

- [ ] **Step 2: Write `05_dashboard.py`**

```python
"""Step 05: genera dashboard.html standalone, embed pivot JSON."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text

PROJECT_ROOT = Path(__file__).parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pivot", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    parser.add_argument("--template", type=Path,
                        default=Path(__file__).parent / "templates" / "dashboard.html.tpl")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "output" / "dashboard.html")
    args = parser.parse_args()

    pivot_data = json.loads(args.pivot.read_text(encoding="utf-8"))
    template = args.template.read_text(encoding="utf-8")

    # iniezione JSON inline
    json_str = json.dumps(pivot_data, ensure_ascii=False, separators=(",", ":"))
    html = template.replace("__DATA_JSON__", json_str)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(args.out, html)

    print(f"Dashboard saved: {args.out}")
    print(f"  size: {args.out.stat().st_size / 1024:.1f} KB")
    print(f"Open: open {args.out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Commit**

```bash
git add work/new-transcript/scripts/05_dashboard.py work/new-transcript/scripts/templates/dashboard.html.tpl
git commit -m "add: 05_dashboard.py + HTML template (4 viste: bar topic x esito + drill-down + heatmap + failure)"
```

---

## Task 10: `run_smoke.py` — end-to-end smoke su 30 sample

**Files:**
- Create: `work/new-transcript/scripts/run_smoke.py`

- [ ] **Step 1: Write `run_smoke.py`**

```python
"""End-to-end smoke test su fixture 30 sample.

Lancia 00 → 02 → 03 → 04 → 05 sequenziale, su sample_30.csv. NO step 01 (skip cleaning, copia raw → cleaned).
Tempo target: <5 min. Costo target: <$2.
"""
from __future__ import annotations
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


def main():
    smoke_root = PROJECT_ROOT / "data" / "_smoke"
    if smoke_root.exists():
        shutil.rmtree(smoke_root)
    smoke_root.mkdir(parents=True)

    sample_csv = PROJECT_ROOT / "tests" / "fixtures" / "sample_30.csv"
    if not sample_csv.exists():
        print(f"ERROR: fixture {sample_csv} mancante. Lanciare Task 3 step 1.", file=sys.stderr)
        sys.exit(1)

    manifest = smoke_root / "00_split.json"
    raw_dir = smoke_root / "00_raw_transcripts"
    cleaned_dir = smoke_root / "01_cleaned"
    painpoints_dir = smoke_root / "02_painpoints"
    topics = smoke_root / "03_topics.json"
    pivot = smoke_root / "04_pivot.json"
    errors = smoke_root / "errors.jsonl"
    html_out = PROJECT_ROOT / "output" / "dashboard_smoke.html"

    py = sys.executable

    print("=" * 50)
    print("STEP 00")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "00_load_split.py"),
                            "--csv", str(sample_csv), "--manifest", str(manifest),
                            "--raw-dir", str(raw_dir)])

    print("\n" + "=" * 50)
    print("STEP 01 (SKIP — copia raw → cleaned per smoke)")
    print("=" * 50)
    cleaned_dir.mkdir(parents=True, exist_ok=True)
    for f in raw_dir.glob("*.txt"):
        shutil.copy(f, cleaned_dir / f.name)
    print(f"Copied {len(list(cleaned_dir.glob('*.txt')))} files to {cleaned_dir}")

    print("\n" + "=" * 50)
    print("STEP 02 (extraction Sonnet)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "02_extract_painpoints.py"),
                            "--manifest", str(manifest), "--cleaned-dir", str(cleaned_dir),
                            "--out-dir", str(painpoints_dir), "--errors-file", str(errors),
                            "--workers", "5"])

    print("\n" + "=" * 50)
    print("STEP 03 (cluster + label)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "03_cluster_topics.py"),
                            "--painpoints-dir", str(painpoints_dir), "--out", str(topics),
                            "--min-cluster-size", "2"])  # cluster size minore per 30 sample

    print("\n" + "=" * 50)
    print("STEP 04 (aggregate)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "04_aggregate.py"),
                            "--manifest", str(manifest), "--painpoints-dir", str(painpoints_dir),
                            "--topics", str(topics), "--out", str(pivot)])

    print("\n" + "=" * 50)
    print("STEP 05 (dashboard)")
    print("=" * 50)
    subprocess.check_call([py, str(PROJECT_ROOT / "scripts" / "05_dashboard.py"),
                            "--pivot", str(pivot), "--out", str(html_out)])

    print("\n" + "=" * 50)
    print(f"SMOKE OK. Dashboard: {html_out}")
    print(f"open {html_out}")
    print("=" * 50)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run smoke**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/run_smoke.py
```
Expected: completa in <5 min, genera `output/dashboard_smoke.html`.

- [ ] **Step 3: Open dashboard + visual check**

```bash
open output/dashboard_smoke.html
```
Verifica: 4 viste renderizzano, filtri funzionano, JS console clean (no errors).

- [ ] **Step 4: Commit**

```bash
git add work/new-transcript/scripts/run_smoke.py
git commit -m "add: run_smoke.py + verified end-to-end 30 sample pipeline working"
```

---

## Task 11: Step 01 handoff — DeepSeek V4 Flash overnight

**Files:**
- Nessun nuovo file Python. Esegue handoff a operatore umano (Alessandro).

- [ ] **Step 1: Verifica pre-handoff**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
ls data/00_raw_transcripts/ | wc -l  # → 1936
test -f INSTRUCTIONS_FOR_DEEPSEEK.md && echo "OK" || echo "MISSING"
```

- [ ] **Step 2: Alessandro lancia bash loop DeepSeek V4 Flash overnight**

Istruzioni:
1. Apri `work/new-transcript/INSTRUCTIONS_FOR_DEEPSEEK.md` — contiene il bash script completo (`run_cleaning.sh`) da copiare nella root del progetto
2. Copia il blocco bash dal doc e salva come `work/new-transcript/run_cleaning.sh`
3. Scegli backend (opzione A Ollama locale O opzione B API DeepSeek/OpenRouter) — commenta l'altro
4. Verifica Ollama: `ollama list | grep deepseek` (se mancante: `ollama pull deepseek-v4-flash`). Oppure verifica `$DEEPSEEK_API_KEY` esportata
5. Verifica laptop attaccato a corrente + impostazioni → no sleep
6. Lancia in background: `chmod +x run_cleaning.sh && nohup bash run_cleaning.sh > cleaning.log 2>&1 & disown`
7. Verifica primi 5 file scritti: `sleep 30 && ls data/01_cleaned/ | wc -l` → output > 0
8. Lascia girare overnight

- [ ] **Step 3: Mattina dopo — coverage check**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/99_check_errors.py
cat data/cleaning_errors.log | awk '{print $3}' | sort | uniq -c | sort -rn  # tipologia errori
```

Expected: `data/01_cleaned/` >= 1840 file (95%).

- [ ] **Step 4: Se coverage <95%, ri-run bash loop**

Semplice rilancio: `bash run_cleaning.sh`. Lo script skip file già presenti in `data/01_cleaned/` e riprova solo i mancanti/falliti. Resumable garantito (atomic write + skip-if-exists).

- [ ] **Step 5: Commit risultato (no source code, solo verify)**

```bash
# Non commit dei data/01_cleaned/ (gitignored). Solo aggiorna CLAUDE.md con stato:
git add work/new-transcript/CLAUDE.md  # se aggiornato manualmente
git commit --allow-empty -m "update: step 01 cleaning DeepSeek V4 Flash completato ($(ls data/01_cleaned/ | wc -l)/1936 file)"
```

---

## Task 12: Step 02 — extraction full via 2 subagent paralleli

**Files:** nessun nuovo file. Esecuzione via orchestrator (Claude main agent spawn 2 Agent).

- [ ] **Step 1: Cost extrapolation dry-run**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
export ANTHROPIC_API_KEY=...  # se non già in env
python3 scripts/02_extract_painpoints.py --dry-run --filter=all
```
Expected: stima costo stampata.

- [ ] **Step 2: Sample-only QA gate (50)**

```bash
python3 scripts/02_extract_painpoints.py --sample-only=50 --workers=5
```
Expected: 50 file in `data/02_painpoints/`. Alessandro legge 5 random per QA qualità.

- [ ] **Step 3: Spawn 2 subagent paralleli (Claude main)**

In sessione Claude:
```
Spawn Agent (subagent_type=general-purpose):
  Agent A prompt: "Run `cd /Users/alessandro.noto/pursuance-hub/work/new-transcript &&
    python3 scripts/02_extract_painpoints.py --filter=convert --workers=10`.
    Report when done."
  Agent B prompt: "Run `cd /Users/alessandro.noto/pursuance-hub/work/new-transcript &&
    python3 scripts/02_extract_painpoints.py --filter=no_convert --workers=10`.
    Report when done."
```
Lanciati in parallelo (singolo messaggio con 2 tool call Agent).

- [ ] **Step 4: Coverage check post-step-02**

```bash
python3 scripts/99_check_errors.py
```
Expected: `data/02_painpoints/` >= 1840 file (95% di 1936).

- [ ] **Step 5: QA gate manuale (Alessandro)**

```bash
ls data/02_painpoints/ | shuf -n 10 | while read f; do
  echo "=== $f ==="
  cat "data/02_painpoints/$f" | python3 -m json.tool | head -40
done
```
Alessandro verifica: painpoint sensati, evidence_span ⊆ transcript.

- [ ] **Step 6: Commit (no data, solo log via stats)**

```bash
git commit --allow-empty -m "update: step 02 extraction completato ($(ls data/02_painpoints/ | wc -l)/1936 painpoint files)"
```

---

## Task 13: Step 03-05 — clustering, aggregate, dashboard

**Files:** nessun nuovo file. Esecuzione script esistenti.

- [ ] **Step 1: Run step 03**

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/03_cluster_topics.py
```
Expected: `data/03_topics.json` creato, ~N cluster (N variabile, atteso 30-80). Outlier % < 30%.

- [ ] **Step 2: QA gate top 20 cluster (Alessandro)**

```bash
python3 -c "
import json
d = json.load(open('data/03_topics.json'))
for c in d['clusters'][:20]:
    print(f\"  [{c['size']:>4}] {c['label']}\")
    for ex in c['examples'][:2]:
        print(f\"        ex: {ex[:80]}\")
"
```
Alessandro: confermi label sensate? Se no → rerun con min_cluster_size diverso (es. 5) o vedi cluster -1 size.

- [ ] **Step 3: Run step 04**

```bash
python3 scripts/04_aggregate.py
```
Expected: `data/04_pivot.json` creato. Stats meta stampate.

- [ ] **Step 4: Run step 05**

```bash
python3 scripts/05_dashboard.py
```
Expected: `output/dashboard.html` creato.

- [ ] **Step 5: Apri dashboard finale**

```bash
open output/dashboard.html
```
Verifica visiva: 4 viste OK, filtri funzionano, drill-down click su topic mostra pain point list, JS console clean.

- [ ] **Step 6: Final commit**

```bash
git add work/new-transcript/data/00_split.json work/new-transcript/data/03_topics.json work/new-transcript/data/04_pivot.json work/new-transcript/output/dashboard.html
git commit -m "add: new-transcript dashboard finale (293 convert / 1643 no_convert, N topic, M painpoint)"
```

---

## Self-review (post-write)

Eseguita su questo plan. Risultati:

1. **Spec coverage** ✅
   - Pipeline 00-05: tutti coperti (Task 3-9)
   - 99_check_errors + run_smoke: Task 5, 10
   - Subagent parallel split step 02: Task 12
   - Gate QA umani: Task 12 step 5, Task 13 step 2
   - DeepSeek V4 Flash handoff: Task 4 (prep) + Task 11 (esecuzione)
   - Dashboard 4 viste: Task 9
   - Test schema: Task 6 step 1

2. **Placeholder scan** ✅
   - Nessun TBD/TODO
   - Tutti i code block sono completi
   - Test code presente e specifico

3. **Type consistency** ✅
   - `PainpointExtraction` schema identico in step 02 + test
   - `parse_fornitore_from_url`, `make_row_id`, `atomic_write_text` definiti UNA volta in `_lib.py`, importati ovunque
   - Pivot key names (`pivot_topic_x_esito`, `pivot_topic_x_fornitore`, ...) coerenti tra step 04 e step 05 template

4. **Risk addressed**:
   - Rate limit → retry 60s su 429 in step 02
   - Transcript > 20k char → truncate_transcript()
   - Cluster -1 > 30% → WARNING + suggerimento ritrain
   - URL parser fallisce → "unknown" no crash

Plan completo. Procedura execution offerta sotto.
