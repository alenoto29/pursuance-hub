# Content Dedup Auto-Rewrite (Iren pilot) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an opt-in `--auto-rewrite` mode to `content-dedup-cluster-kit` that rewrites a fornitore's non-anchor pages (prose only) until every cross-page pair is below 0.15 Jaccard, with the rewriting done by the host agent (Claude/GPT/Gemini) via JSON handoff — scripts stay LLM-free.

**Architecture:** A deterministic Python referee (scoring, prose-node extraction/reinsertion, token-preservation validation, loop state, backup, report) hands off prose generation to the host agent through `.tmp/rewrite_task.json` / `.tmp/rewrite_response.json`. The SKILL.md drives the agent to loop `prepare → (rewrite) → apply` until each page reaches target or hits `max_iter`. Anchor page (chosen by SEO priority from config) is never touched.

**Tech Stack:** Python 3.9+ stdlib (`html.parser`, `re`, `json`, `pathlib`), PyYAML (already installed), reuse of existing `check_pvo_similarity.py` + `lexicon_suggester.py`. No new third-party deps, no LLM SDK.

**Spec:** `docs/superpowers/specs/2026-05-20-content-dedup-auto-rewrite-design.md`

**Conventions:**
- Kit root: `work/team-kit/skills/content-dedup-cluster-kit/` (referred below as `KIT/`).
- Tests are standalone (no pytest dependency), matching `work/skills/input-sanitizer/tests/run_tests.py`: each file has `test_*()` functions + a `__main__` runner printing `OK`/raising on failure.
- Run all script commands from repo root `/Users/alessandro.noto/pursuance-hub`.
- Commit prefixes: `add | update | fix | refactor | docs`.

---

## File Structure

**Create:**
- `KIT/scripts/protected_tokens.py` — regex DB of never-touch tokens + `tokens_preserved(before, after)`.
- `KIT/scripts/node_segmenter.py` — extract rewritable prose blocks from HTML (with stable ids + source spans), skip protected containers, splice replacements back.
- `KIT/scripts/auto_rewrite.py` — orchestrator: config, anchor pick, similarity scoring, `prepare`/`apply` subcommands, loop state, backup, report.
- `KIT/sub-skills/pvo/autorewrite-config.yaml` — pvo auto-rewrite config (threshold, max_iter, anchor_priority, backup_dir).
- `KIT/tests/test_protected_tokens.py`
- `KIT/tests/test_node_segmenter.py`
- `KIT/tests/test_auto_rewrite.py`
- `KIT/tests/run_tests.py` — aggregator.
- `KIT/tests/fixtures/sample_intro.html`, `KIT/tests/fixtures/sample_testo.html` — segmenter fixtures.

**Modify:**
- `KIT/scripts/run_content_dedup_cluster.py` — add `--auto-rewrite` flag that, after the normal audit, runs the first `prepare` and prints the handoff loop instructions.
- `KIT/SKILL.md` — document the auto-rewrite opt-in workflow + handoff loop.
- `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md` — addendum recording the opt-in LLM exception.

**Out of scope (per spec):** generalization beyond Iren, dashboard/schema/reviews rewriting, `site` cluster, new-page generation.

---

## Task 1: Protected-token DB

**Files:**
- Create: `KIT/scripts/protected_tokens.py`
- Test: `KIT/tests/test_protected_tokens.py`

- [ ] **Step 1: Write the failing test**

`KIT/tests/test_protected_tokens.py`:

```python
#!/usr/bin/env python3
"""Tests for protected_tokens: tokens that must never change during rewrite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import protected_tokens as pt


def test_extracts_prices_codes_cta_hrefs():
    text = (
        'Iren costa 0,25 €/kWh e 0,90 €/Smc. Codice ARERA PUN, fascia F1. '
        'Sconto 30% sul <a href="https://iren.it/luce">sito</a>. CTA $IT_NRJ_LUCE$.'
    )
    tokens = pt.extract_protected(text)
    assert "0,25 €/kWh" in tokens
    assert "0,90 €/Smc" in tokens
    assert "30%" in tokens
    assert "PUN" in tokens
    assert "F1" in tokens
    assert "$IT_NRJ_LUCE$" in tokens
    assert "https://iren.it/luce" in tokens
    assert "Iren" in tokens  # supplier proper noun whitelist


def test_tokens_preserved_true_when_all_present():
    before = 'Iren a 0,25 €/kWh, codice PUN, $IT_NRJ_LUCE$ su https://iren.it/x'
    after = 'Con Iren paghi 0,25 €/kWh (PUN). Vai su https://iren.it/x — $IT_NRJ_LUCE$'
    assert pt.tokens_preserved(before, after) == (True, [])


def test_tokens_preserved_false_when_price_dropped():
    before = 'Iren a 0,25 €/kWh, codice PUN'
    after = 'Iren conviene, codice PUN'  # price gone
    ok, missing = pt.tokens_preserved(before, after)
    assert ok is False
    assert "0,25 €/kWh" in missing


def test_supplier_whitelist_loaded():
    assert "Iren" in pt.SUPPLIER_NAMES
    assert "Enel" in pt.SUPPLIER_NAMES


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_protected_tokens.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'protected_tokens'`.

- [ ] **Step 3: Write minimal implementation**

`KIT/scripts/protected_tokens.py`:

```python
#!/usr/bin/env python3
"""DB of tokens that must survive a rewrite verbatim.

Reused by auto_rewrite to validate that the host agent did not drop or alter
prices, ARERA codes, CTA constants, link hrefs, or supplier proper nouns.
"""
from __future__ import annotations

import re

# Supplier proper nouns (whitelist — never reworded). Kept small/explicit for the
# Iren pilot; extend when generalizing to other fornitori.
SUPPLIER_NAMES = (
    "Iren", "Enel", "Eni", "A2A", "Edison", "Hera", "Sorgenia",
    "Acea", "Estra", "Dolomiti", "Iberdrola", "Plenitude",
)

_PATTERNS = (
    re.compile(r"\$IT_NRJ_[A-Z0-9_]+\$"),                       # CTA constants
    re.compile(r"https?://[^\s\"'<>)]+"),                       # link hrefs / urls
    re.compile(r"\d+(?:[.,]\d+)?\s?€/(?:kWh|Smc|mese|anno)"),   # unit prices
    re.compile(r"€\s?\d+(?:[.,]\d+)?"),                         # euro amounts
    re.compile(r"\d+(?:[.,]\d+)?\s?%"),                         # percentages
    re.compile(r"\b(?:PUN|PSV|CCV|PCV|F0|F1|F2|F3)\b"),         # ARERA codes
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),                 # dates
)


def extract_protected(text: str) -> set[str]:
    """Return the set of protected token strings found in `text`."""
    found: set[str] = set()
    for pattern in _PATTERNS:
        found.update(m.group(0) for m in pattern.finditer(text))
    for name in SUPPLIER_NAMES:
        if re.search(rf"\b{re.escape(name)}\b", text):
            found.add(name)
    return found


def tokens_preserved(before: str, after: str) -> tuple[bool, list[str]]:
    """True iff every protected token present in `before` is still in `after`.

    Returns (ok, missing_tokens). Counts multiplicity loosely (presence-based):
    SEO prose rarely needs duplicate prices, and presence is the safe invariant.
    """
    required = extract_protected(before)
    after_tokens = extract_protected(after)
    missing = sorted(tok for tok in required if tok not in after_tokens)
    return (not missing, missing)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_protected_tokens.py`
Expected: `PASS test_...` lines then `OK`.

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/protected_tokens.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_protected_tokens.py
git commit -m "add: protected-token DB for content-dedup auto-rewrite"
```

---

## Task 2: HTML node segmenter — extraction

**Files:**
- Create: `KIT/scripts/node_segmenter.py`
- Create: `KIT/tests/fixtures/sample_intro.html`
- Test: `KIT/tests/test_node_segmenter.py`

- [ ] **Step 1: Create the fixture**

`KIT/tests/fixtures/sample_intro.html`:

```html
<!-- wp:paragraph -->
<p>Su questa pagina trovi le offerte di <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/" rel="noopener">Iren</a> a prezzo variabile a 0,25 €/kWh.</p>
<!-- /wp:paragraph -->
<!-- wp:heading -->
<h2>Come funziona il prezzo variabile</h2>
<!-- /wp:heading -->
<div class="ppn-dashboard">
  <table><tr><td>Offerta A</td><td>0,90 €/Smc</td></tr></table>
</div>
<script type="application/ld+json">{"@type":"Product","name":"Iren"}</script>
<ul>
  <li>Attiva la <strong>voltura</strong> con $IT_NRJ_LUCE$ in pochi giorni.</li>
</ul>
```

- [ ] **Step 2: Write the failing test**

`KIT/tests/test_node_segmenter.py`:

```python
#!/usr/bin/env python3
"""Tests for node_segmenter: extract rewritable prose blocks, skip protected ones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import node_segmenter as ns

FIX = Path(__file__).resolve().parent / "fixtures"


def test_extracts_p_h2_li_not_protected():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    inners = [n.inner for n in nodes]
    # the intro <p>, the <h2>, and the <li> are rewritable
    assert any("Su questa pagina trovi" in t for t in inners)
    assert any("Come funziona il prezzo variabile" in t for t in inners)
    assert any("Attiva la" in t for t in inners)


def test_skips_table_and_schema():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    joined = " ".join(n.inner for n in nodes)
    assert "Offerta A" not in joined          # inside table/dashboard
    assert "@type" not in joined              # inside ld+json script


def test_node_ids_are_stable_and_unique():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    ids = [n.id for n in ns.segment(raw)]
    assert len(ids) == len(set(ids))
    # deterministic across calls
    assert ids == [n.id for n in ns.segment(raw)]


def test_inner_spans_match_raw():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    for n in ns.segment(raw):
        assert raw[n.start:n.end] == n.inner


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
```

- [ ] **Step 3: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'node_segmenter'`.

- [ ] **Step 4: Write minimal implementation (extraction only)**

`KIT/scripts/node_segmenter.py`:

```python
#!/usr/bin/env python3
"""Extract rewritable prose blocks from papernest HTML and splice replacements.

A "rewritable node" is the inner content of a <p>, <h2>, <h3>, or <li> that is
NOT inside a protected container (table/dashboard/reviews/schema/style/script).
A node MAY contain a CTA constant ($IT_NRJ_*$) — it is still extracted (so its
prose can be differentiated), and the CTA token is protected at apply-time by
protected_tokens.tokens_preserved (Task 7). Each node carries a stable id and
the exact source span [start, end) of its inner HTML, so replacements can be
spliced back byte-exactly.
"""
from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser

TARGET_TAGS = {"p", "h2", "h3", "li"}
PROTECTED_TAGS = {"script", "style", "noscript", "svg", "table", "thead",
                  "tbody", "tr", "td", "th"}
PROTECTED_CLASS_SUBSTR = ("dashboard", "offer", "review", "recension",
                          "cta", "schema", "table")
VOID_TAGS = {"br", "img", "hr", "input", "meta", "link", "source"}


@dataclass(frozen=True)
class Node:
    """A rewritable prose node. `start`/`end` are CHARACTER offsets into the
    same `str` passed to `segment()`. Callers MUST read/write the file as text
    with a consistent encoding (never byte-slice) so spans stay valid for
    multi-byte chars like €.
    """
    id: str
    tag: str
    inner: str
    start: int
    end: int


def _line_starts(raw: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(raw):
        if ch == "\n":
            starts.append(i + 1)
    return starts


class _Segmenter(HTMLParser):
    def __init__(self, raw: str) -> None:
        super().__init__(convert_charrefs=False)
        self.raw = raw
        self._ls = _line_starts(raw)
        self.stack: list[dict] = []
        self.protected_depth = 0
        self.nodes: list[Node] = []
        self._counter = 0

    def _abs(self) -> int:
        line, col = self.getpos()
        return self._ls[line - 1] + col

    def _content_start(self, tag_open_abs: int) -> int:
        # find the '>' that closes this start tag, skipping quoted attr values
        i = tag_open_abs
        quote = ""
        while i < len(self.raw):
            ch = self.raw[i]
            if quote:
                if ch == quote:
                    quote = ""
            elif ch in "\"'":
                quote = ch
            elif ch == ">":
                return i + 1
            i += 1
        return len(self.raw)

    @staticmethod
    def _is_protected_attrs(attrs) -> bool:
        for key, val in attrs:
            if key.lower() == "class" and val:
                low = val.lower()
                if any(sub in low for sub in PROTECTED_CLASS_SUBSTR):
                    return True
        return False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in VOID_TAGS:
            return
        protected = tag in PROTECTED_TAGS or self._is_protected_attrs(attrs)
        open_abs = self._abs()
        frame = {
            "tag": tag,
            "protected": protected,
            "is_target": tag in TARGET_TAGS,
            "content_start": self._content_start(open_abs),
        }
        if protected:
            self.protected_depth += 1
        self.stack.append(frame)

    def handle_startendtag(self, tag, attrs):
        return  # self-closing → never a target with inner content

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in VOID_TAGS:
            return
        end_abs = self._abs()
        # pop until matching tag
        frame = None
        while self.stack:
            top = self.stack.pop()
            if top["protected"]:
                self.protected_depth -= 1
            if top["tag"] == tag:
                frame = top
                break
        if frame is None or not frame["is_target"]:
            return
        if frame["protected"]:
            return  # the target tag itself carries a protected class
        if self.protected_depth > 0:
            return  # nested inside a protected container
        inner = self.raw[frame["content_start"]:end_abs]
        if not inner.strip():
            return
        self._counter += 1
        self.nodes.append(
            Node(
                id=f"n{self._counter:04d}",
                tag=frame["tag"],
                inner=inner,
                start=frame["content_start"],
                end=end_abs,
            )
        )


def segment(raw: str) -> list[Node]:
    parser = _Segmenter(raw)
    parser.feed(raw)
    parser.close()
    return parser.nodes
```

- [ ] **Step 5: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py`
Expected: `PASS test_...` lines then `OK`.

- [ ] **Step 6: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/node_segmenter.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/fixtures/sample_intro.html
git commit -m "add: HTML prose-node segmenter (extraction)"
```

---

## Task 3: Node segmenter — splice replacements back

**Files:**
- Modify: `KIT/scripts/node_segmenter.py` (add `apply_replacements`)
- Test: `KIT/tests/test_node_segmenter.py` (add cases)

- [ ] **Step 1: Write the failing test (append to test file)**

Add these functions to `KIT/tests/test_node_segmenter.py` (above the `__main__` block):

```python
def test_apply_replacements_roundtrip_identity():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    same = {n.id: n.inner for n in nodes}
    assert ns.apply_replacements(raw, nodes, same) == raw


def test_apply_replacements_swaps_only_targeted():
    raw = (FIX / "sample_intro.html").read_text(encoding="utf-8")
    nodes = ns.segment(raw)
    h2 = next(n for n in nodes if n.tag == "h2")
    out = ns.apply_replacements(raw, nodes, {h2.id: "Prezzo variabile spiegato"})
    assert "Prezzo variabile spiegato" in out
    assert "Come funziona il prezzo variabile" not in out
    assert "Offerta A" in out          # protected content untouched
    assert "0,25 €/kWh" in out         # other nodes untouched
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py`
Expected: FAIL with `AttributeError: module 'node_segmenter' has no attribute 'apply_replacements'`.

- [ ] **Step 3: Implement `apply_replacements`**

Append to `KIT/scripts/node_segmenter.py`:

```python
def apply_replacements(raw: str, nodes: list[Node], replacements: dict[str, str]) -> str:
    """Return `raw` with each node's inner span replaced by replacements[node.id].

    Nodes not present in `replacements` are left unchanged. Splices are applied
    right-to-left so earlier spans keep their original offsets.
    """
    by_start = sorted(nodes, key=lambda n: n.start, reverse=True)
    out = raw
    for node in by_start:
        if node.id not in replacements:
            continue
        new_inner = replacements[node.id]
        out = out[:node.start] + new_inner + out[node.end:]
    return out
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py`
Expected: all `PASS` then `OK`.

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/node_segmenter.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_node_segmenter.py
git commit -m "add: node_segmenter splice (apply_replacements)"
```

---

## Task 4: Config file + loader

**Files:**
- Create: `KIT/sub-skills/pvo/autorewrite-config.yaml`
- Create: `KIT/scripts/auto_rewrite.py` (config + paths only this task)
- Test: `KIT/tests/test_auto_rewrite.py`

- [ ] **Step 1: Create the config**

`KIT/sub-skills/pvo/autorewrite-config.yaml`:

```yaml
# Auto-rewrite config for the pvo cluster (fornitori-vert / offerte-vert).
threshold: 0.15            # Jaccard 4-gram target, aligned with kit QA gate
ngram: 4
max_iter: 4                # cap per page, then best-effort + WARN
anchor_priority:           # first present axis = anchor (kept intact)
  - luce
  - gas
  - prezzo-fisso
  - prezzo-variabile
backup_dir: .stash-backup/auto-rewrite   # gitignored (commit 61350f9)
```

- [ ] **Step 2: Write the failing test**

`KIT/tests/test_auto_rewrite.py`:

```python
#!/usr/bin/env python3
"""Tests for auto_rewrite orchestrator."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import auto_rewrite as ar


def test_load_config_defaults():
    cfg = ar.load_config("pvo")
    assert cfg["threshold"] == 0.15
    assert cfg["max_iter"] == 4
    assert cfg["ngram"] == 4
    assert cfg["anchor_priority"][0] == "luce"


def test_fornitore_dir_resolves():
    d = ar.fornitore_builds_dir("iren")
    assert d.as_posix().endswith("pag-verticali-offerte/fornitori-vert/iren/builds")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK")
```

- [ ] **Step 3: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'auto_rewrite'`.

- [ ] **Step 4: Write minimal implementation**

`KIT/scripts/auto_rewrite.py` (initial — config + path helpers):

```python
#!/usr/bin/env python3
"""Auto-rewrite orchestrator (agent-in-the-loop) for content-dedup-cluster-kit.

The host agent (Claude/GPT/Gemini) is the rewrite engine. This script is the
deterministic referee: it scores similarity, extracts/reinserts prose nodes,
validates protected tokens, manages the loop state, backs up originals, and
writes the report. It never calls an LLM.

Loop (driven by SKILL.md):
    auto_rewrite.py prepare --fornitore X  -> .tmp/rewrite_task.json
    [agent writes .tmp/rewrite_response.json]
    auto_rewrite.py apply   --fornitore X  -> stdout JSON {target_reached,...}
repeat until target_reached or iteration == max_iter for every non-anchor page.
"""
from __future__ import annotations

from pathlib import Path

import yaml

THIS = Path(__file__).resolve()
KIT = THIS.parents[1]
FORNITORI_VERT = Path("work/pag-verticali-offerte/fornitori-vert")


def _repo_root() -> Path:
    """Walk up until we find the repo root (contains 'work/pag-verticali-offerte')."""
    cur = THIS
    for parent in cur.parents:
        if (parent / "work" / "pag-verticali-offerte").exists():
            return parent
    raise RuntimeError("repo root not found (work/pag-verticali-offerte missing)")


def load_config(cluster: str) -> dict:
    path = KIT / "sub-skills" / cluster / "autorewrite-config.yaml"
    if not path.exists():
        raise FileNotFoundError(f"missing auto-rewrite config: {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def fornitore_builds_dir(fornitore: str) -> Path:
    return _repo_root() / FORNITORI_VERT / fornitore / "builds"
```

- [ ] **Step 5: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: `PASS test_load_config_defaults`, `PASS test_fornitore_dir_resolves`, `OK`.

- [ ] **Step 6: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/sub-skills/pvo/autorewrite-config.yaml \
        work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py
git commit -m "add: auto_rewrite config + loader"
```

---

## Task 5: Page similarity + anchor selection

**Files:**
- Modify: `KIT/scripts/auto_rewrite.py`
- Test: `KIT/tests/test_auto_rewrite.py`

- [ ] **Step 1: Write the failing test (append)**

Add to `KIT/tests/test_auto_rewrite.py` (above `__main__`):

```python
def test_axis_pages_discovers_intro_and_testo():
    pages = ar.axis_pages("iren")
    assert "luce" in pages
    intro, testo = pages["luce"]
    assert intro.name == "codice_intro.html"
    assert testo.name == "codice_testo.html"


def test_pick_anchor_uses_priority_order():
    cfg = ar.load_config("pvo")
    axes = ["prezzo-variabile", "gas", "luce"]   # unordered
    assert ar.pick_anchor(axes, cfg["anchor_priority"]) == "luce"


def test_page_similarity_identical_is_one():
    pages = ar.axis_pages("iren")
    luce = pages["luce"]
    sim = ar.page_similarity(luce, luce, ngram=4)
    assert sim > 0.99
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: FAIL with `AttributeError: module 'auto_rewrite' has no attribute 'axis_pages'`.

- [ ] **Step 3: Implement (append to `auto_rewrite.py`)**

Add imports near the top of `auto_rewrite.py` (after `import yaml`):

```python
import sys

sys.path.insert(0, str(KIT / "scripts"))
import check_pvo_similarity as cps  # noqa: E402
```

Append:

```python
INTRO_NAME = "codice_intro.html"
TESTO_NAME = "codice_testo.html"


def axis_pages(fornitore: str) -> dict[str, tuple[Path, Path]]:
    """Return {axis: (intro_path, testo_path)} for every axis with both files."""
    base = fornitore_builds_dir(fornitore)
    out: dict[str, tuple[Path, Path]] = {}
    if not base.exists():
        return out
    for axis_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        intro = axis_dir / INTRO_NAME
        testo = axis_dir / TESTO_NAME
        if intro.exists() and testo.exists():
            out[axis_dir.name] = (intro, testo)
    return out


def pick_anchor(axes: list[str], anchor_priority: list[str]) -> str:
    for candidate in anchor_priority:
        if candidate in axes:
            return candidate
    return sorted(axes)[0]  # deterministic fallback


def _unit(sources: tuple[Path, ...], ngram: int) -> cps.Unit:
    words = cps.make_words(cps.visible_text(sources))
    return cps.Unit(label="", sources=sources, words=words,
                    shingles=cps.make_shingles(words, ngram))


def page_similarity(a: tuple[Path, Path], b: tuple[Path, Path], ngram: int) -> float:
    """Jaccard 4-gram similarity of the combined intro+testo of two pages."""
    return cps.score_pair(_unit(a, ngram), _unit(b, ngram), show_overlap=0).similarity
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: all `PASS` then `OK`.

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py
git commit -m "add: page similarity + anchor selection in auto_rewrite"
```

---

## Task 6: `prepare` subcommand (build rewrite_task.json)

**Files:**
- Modify: `KIT/scripts/auto_rewrite.py`
- Test: `KIT/tests/test_auto_rewrite.py`

State model (`.tmp/auto_rewrite_state.json`, created by first `prepare`):

```json
{
  "fornitore": "iren",
  "cluster": "pvo",
  "anchor": "luce",
  "targets": ["gas", "prezzo-fisso", "prezzo-variabile"],
  "current_index": 0,
  "iteration": 0,
  "best": {"gas": {"sim": 1.0, "html_intro": null, "html_testo": null}},
  "done": []
}
```

- [ ] **Step 1: Write the failing test (append)**

```python
import json
import shutil


def _reset_tmp():
    tmp = ar.tmp_dir()
    if tmp.exists():
        shutil.rmtree(tmp)


def test_prepare_creates_task_with_nodes_and_anchor_ref():
    _reset_tmp()
    task = ar.prepare("iren")
    assert task["fornitore"] == "iren"
    assert task["target_page"] in ("gas", "prezzo-fisso", "prezzo-variabile")
    assert task["target_page"] != "luce"        # anchor never targeted
    assert isinstance(task["nodes"], dict) and task["nodes"]
    assert task["anchor_reference_text"].strip()
    assert isinstance(task["forbidden_ngrams"], list)
    # task file persisted
    assert json.loads(ar.task_path().read_text(encoding="utf-8"))["target_page"] == task["target_page"]
    _reset_tmp()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: FAIL with `AttributeError: module 'auto_rewrite' has no attribute 'tmp_dir'`.

- [ ] **Step 3: Implement (append to `auto_rewrite.py`)**

Add import at top (after the `check_pvo_similarity` import):

```python
import json  # noqa: E402

import lexicon_suggester as lx  # noqa: E402
import node_segmenter as nseg  # noqa: E402
```

Append:

```python
def tmp_dir() -> Path:
    d = KIT / ".tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


def state_path() -> Path:
    return tmp_dir() / "auto_rewrite_state.json"


def task_path() -> Path:
    return tmp_dir() / "rewrite_task.json"


def response_path() -> Path:
    return tmp_dir() / "rewrite_response.json"


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _init_state(fornitore: str, cfg: dict) -> dict:
    pages = axis_pages(fornitore)
    axes = list(pages.keys())
    anchor = pick_anchor(axes, cfg["anchor_priority"])
    targets = [a for a in cfg["anchor_priority"] if a in axes and a != anchor]
    targets += [a for a in sorted(axes) if a != anchor and a not in targets]
    return {
        "fornitore": fornitore,
        "cluster": "pvo",
        "anchor": anchor,
        "targets": targets,
        "current_index": 0,
        "iteration": 0,
        "done": [],
    }


def _visible(sources: tuple[Path, ...]) -> str:
    return cps.visible_text(sources)


def _forbidden_ngrams(target_sources, anchor_sources, ngram, top=12) -> list[str]:
    """Cross-page 4-grams shared between target and anchor = exactly what to break."""
    pages = {
        "target": "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in target_sources),
        "anchor": "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in anchor_sources),
    }
    lexicon = lx.load_lexicon(lx.default_lexicon_paths("pvo"))
    suggestions = lx.suggest(pages, lexicon, n=ngram, min_occurrences=2, min_distinct_pages=2)
    return [s["ngram"] for s in suggestions[:top]]


def prepare(fornitore: str) -> dict:
    cfg = load_config("pvo")
    if state_path().exists():
        state = _read_json(state_path())
    else:
        state = _init_state(fornitore, cfg)
        _write_json(state_path(), state)
    pages = axis_pages(fornitore)
    anchor_sources = pages[state["anchor"]]
    target_axis = state["targets"][state["current_index"]]
    target_sources = pages[target_axis]

    intro_raw = target_sources[0].read_text(encoding="utf-8")
    testo_raw = target_sources[1].read_text(encoding="utf-8")
    intro_nodes = nseg.segment(intro_raw)
    testo_nodes = nseg.segment(testo_raw)
    nodes = {f"intro::{n.id}": n.inner for n in intro_nodes}
    nodes.update({f"testo::{n.id}": n.inner for n in testo_nodes})

    task = {
        "fornitore": fornitore,
        "target_page": target_axis,
        "iteration": state["iteration"] + 1,
        "max_iter": cfg["max_iter"],
        "threshold": cfg["threshold"],
        "anchor_page": state["anchor"],
        "anchor_reference_text": _visible(anchor_sources),
        "forbidden_ngrams": _forbidden_ngrams(target_sources, anchor_sources, cfg["ngram"]),
        "nodes": nodes,
        "instructions": (
            "Riscrivi l'inner HTML di OGNI nodo in italiano (registro 'tu'), "
            "mantenendo prezzi, codici ARERA, $IT_NRJ_*$, href dei link e nomi "
            "fornitori invariati. Spezza i forbidden_ngrams. Diverdi dal testo "
            "anchor_reference_text. Conserva i tag inline (<strong>, <a href>). "
            "Scrivi la risposta in .tmp/rewrite_response.json come {node_key: nuovo_inner_html}."
        ),
    }
    _write_json(task_path(), task)
    return task
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: all `PASS` then `OK`.

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py
git commit -m "add: auto_rewrite prepare subcommand + loop state"
```

---

## Task 7: `apply` subcommand (validate + splice + score + advance)

**Files:**
- Modify: `KIT/scripts/auto_rewrite.py`
- Test: `KIT/tests/test_auto_rewrite.py`

- [ ] **Step 1: Write the failing test (append)**

```python
def test_apply_dryrun_identity_keeps_files_and_scores():
    """Response identical to task nodes => files unchanged, sim unchanged, advances iteration."""
    _reset_tmp()
    task = ar.prepare("iren")
    # echo response: every node unchanged
    ar.response_path().write_text(
        json.dumps(task["nodes"], ensure_ascii=False), encoding="utf-8"
    )
    target = task["target_page"]
    intro_before = (ar.fornitore_builds_dir("iren") / target / "codice_intro.html").read_text(encoding="utf-8")

    result = ar.apply("iren")

    intro_after = (ar.fornitore_builds_dir("iren") / target / "codice_intro.html").read_text(encoding="utf-8")
    assert intro_before == intro_after          # identity response => no real change
    assert result["target_page"] == target
    assert "sim_after" in result and result["sim_after"] > 0.15  # Iren pages start similar
    assert result["target_reached"] is False
    assert result["iteration"] == 1
    _reset_tmp()


def test_apply_rejects_response_dropping_protected_token():
    _reset_tmp()
    task = ar.prepare("iren")
    # corrupt one node: strip everything (drops prices/links)
    bad = dict(task["nodes"])
    first_key = next(iter(bad))
    bad[first_key] = "testo riscritto senza nulla di protetto"
    ar.response_path().write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    result = ar.apply("iren")
    assert any(first_key in w for w in result["warnings"])  # rejected node reported
    _reset_tmp()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: FAIL with `AttributeError: module 'auto_rewrite' has no attribute 'apply'`.

- [ ] **Step 3: Implement (append to `auto_rewrite.py`)**

Add import at top (after `import node_segmenter`):

```python
import datetime as dt  # noqa: E402

import protected_tokens as ptok  # noqa: E402
```

Append:

```python
def _split_keys(nodes: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    intro = {k.split("::", 1)[1]: v for k, v in nodes.items() if k.startswith("intro::")}
    testo = {k.split("::", 1)[1]: v for k, v in nodes.items() if k.startswith("testo::")}
    return intro, testo


def _validate_response(task_nodes: dict[str, str], response: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    """Keep only replacements that preserve protected tokens. Return (accepted, warnings)."""
    accepted: dict[str, str] = {}
    warnings: list[str] = []
    for key, original in task_nodes.items():
        if key not in response:
            continue
        new = response[key]
        ok, missing = ptok.tokens_preserved(original, new)
        if ok:
            accepted[key] = new
        else:
            warnings.append(f"rejected {key}: missing protected tokens {missing}")
    return accepted, warnings


def backup_page(fornitore: str, axis: str, cfg: dict) -> None:
    root = _repo_root()
    date = dt.date.today().isoformat()
    dest = root / cfg["backup_dir"] / date / fornitore / axis
    if dest.exists():
        return  # already backed up this run/day
    dest.mkdir(parents=True, exist_ok=True)
    src = fornitore_builds_dir(fornitore) / axis
    for name in (INTRO_NAME, TESTO_NAME):
        (dest / name).write_text((src / name).read_text(encoding="utf-8"), encoding="utf-8")


def apply(fornitore: str) -> dict:
    cfg = load_config("pvo")
    state = _read_json(state_path())
    task = _read_json(task_path())
    response = _read_json(response_path())
    target = task["target_page"]
    pages = axis_pages(fornitore)
    anchor_sources = pages[state["anchor"]]

    accepted, warnings = _validate_response(task["nodes"], response)
    intro_repl, testo_repl = _split_keys(accepted)

    intro_path, testo_path = pages[target]
    intro_raw = intro_path.read_text(encoding="utf-8")
    testo_raw = testo_path.read_text(encoding="utf-8")
    new_intro = nseg.apply_replacements(intro_raw, nseg.segment(intro_raw), intro_repl)
    new_testo = nseg.apply_replacements(testo_raw, nseg.segment(testo_raw), testo_repl)

    # score the candidate against anchor + already-rewritten pages, using temp content
    sim_after = _candidate_max_sim(target, new_intro, new_testo, state, pages, cfg["ngram"])

    state["iteration"] += 1
    target_reached = sim_after <= cfg["threshold"]
    will_write = target_reached or state["iteration"] >= cfg["max_iter"]

    if accepted and will_write:
        backup_page(fornitore, target, cfg)
        intro_path.write_text(new_intro, encoding="utf-8")
        testo_path.write_text(new_testo, encoding="utf-8")

    advanced = False
    if will_write:
        state["done"].append({"page": target, "iterations": state["iteration"],
                              "sim_after": sim_after, "target_reached": target_reached,
                              "warnings": warnings})
        state["current_index"] += 1
        state["iteration"] = 0
        advanced = True

    has_next = state["current_index"] < len(state["targets"])
    _write_json(state_path(), state)

    return {
        "fornitore": fornitore,
        "target_page": target,
        "iteration": task["iteration"],
        "sim_after": sim_after,
        "target_reached": target_reached,
        "written": bool(accepted and will_write),
        "advanced": advanced,
        "next": has_next,
        "warnings": warnings,
    }


def _candidate_max_sim(target, new_intro, new_testo, state, pages, ngram) -> float:
    """Max similarity of the candidate target vs anchor and already-done pages."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        ti = Path(td) / INTRO_NAME
        tt = Path(td) / TESTO_NAME
        ti.write_text(new_intro, encoding="utf-8")
        tt.write_text(new_testo, encoding="utf-8")
        candidate = (ti, tt)
        compare_axes = [state["anchor"]] + [d["page"] for d in state["done"]]
        sims = [page_similarity(candidate, pages[ax], ngram) for ax in compare_axes if ax in pages]
        return max(sims) if sims else 0.0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py`
Expected: all `PASS` then `OK`.

- [ ] **Step 5: Verify the identity-apply left Iren git-clean**

Run: `git status --short "work/pag-verticali-offerte/fornitori-vert/iren/"`
Expected: no output (the dry-run identity test restores/leaves files unchanged; `_reset_tmp` cleared state).
If any file shows modified: `git checkout -- work/pag-verticali-offerte/fornitori-vert/iren/` then re-run the test.

- [ ] **Step 6: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/test_auto_rewrite.py
git commit -m "add: auto_rewrite apply subcommand (validate + splice + score)"
```

---

## Task 8: CLI entrypoint + report + run_tests aggregator

**Files:**
- Modify: `KIT/scripts/auto_rewrite.py` (argparse `__main__` + report)
- Create: `KIT/tests/run_tests.py`

- [ ] **Step 1: Add the CLI + report (append to `auto_rewrite.py`)**

```python
def write_report(state: dict) -> Path:
    report_dir = KIT / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    date = dt.date.today().isoformat()
    out = report_dir / f"auto-rewrite-{state['fornitore']}-{date}.md"
    lines = [
        f"# Auto-Rewrite — {state['fornitore']} — {date}",
        "",
        f"- Anchor (intatta): `{state['anchor']}`",
        f"- Pagine target: {', '.join(f'`{t}`' for t in state['targets'])}",
        "",
        "## Esiti per pagina",
    ]
    for d in state.get("done", []):
        flag = "✅" if d["target_reached"] else "⚠️ WARN (best-effort)"
        lines.append(f"- `{d['page']}`: {flag} — sim_after {d['sim_after']:.3f}, "
                     f"{d['iterations']} iter")
        for w in d.get("warnings", []):
            lines.append(f"  - {w}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "apply", "report", "status"))
    parser.add_argument("--fornitore", required=True)
    args = parser.parse_args()

    if args.command == "prepare":
        task = prepare(args.fornitore)
        print(json.dumps({"target_page": task["target_page"], "iteration": task["iteration"],
                          "nodes": len(task["nodes"]), "task_file": str(task_path())},
                         ensure_ascii=False))
    elif args.command == "apply":
        result = apply(args.fornitore)
        print(json.dumps(result, ensure_ascii=False))
    elif args.command == "report":
        state = _read_json(state_path())
        print(str(write_report(state)))
    else:  # status
        state = _read_json(state_path()) if state_path().exists() else {}
        print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 2: Create the aggregator**

`KIT/tests/run_tests.py`:

```python
#!/usr/bin/env python3
"""Run all content-dedup-cluster-kit auto-rewrite tests."""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = ["test_protected_tokens.py", "test_node_segmenter.py", "test_auto_rewrite.py"]

if __name__ == "__main__":
    failed = False
    for t in TESTS:
        print(f"\n=== {t} ===")
        try:
            runpy.run_path(str(HERE / t), run_name="__main__")
        except Exception as exc:  # noqa: BLE001
            print(f"FAILED {t}: {exc}")
            failed = True
    sys.exit(1 if failed else 0)
```

- [ ] **Step 3: Run the aggregator**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/tests/run_tests.py`
Expected: each test file prints `OK`, exit 0.

- [ ] **Step 4: Smoke-test the CLI (dry-run, no agent)**

Run:
```bash
python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py prepare --fornitore iren
```
Expected: JSON with `target_page` (not `luce`), `nodes` > 0, `task_file` path.

Then echo-apply (identity) and confirm no file change:
```bash
python3 -c "import json,pathlib; t=json.loads(pathlib.Path('work/team-kit/skills/content-dedup-cluster-kit/.tmp/rewrite_task.json').read_text()); pathlib.Path('work/team-kit/skills/content-dedup-cluster-kit/.tmp/rewrite_response.json').write_text(json.dumps(t['nodes'],ensure_ascii=False))"
python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py apply --fornitore iren
git status --short work/pag-verticali-offerte/fornitori-vert/iren/
```
Expected: `apply` prints JSON `sim_after` > 0.15, `target_reached: false`; `git status` shows no Iren changes (identity response). Clean tmp afterwards: `rm -rf work/team-kit/skills/content-dedup-cluster-kit/.tmp`.

- [ ] **Step 5: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py \
        work/team-kit/skills/content-dedup-cluster-kit/tests/run_tests.py
git commit -m "add: auto_rewrite CLI entrypoint + report + test runner"
```

---

## Task 9: Router opt-in flag `--auto-rewrite`

**Files:**
- Modify: `KIT/scripts/run_content_dedup_cluster.py`

- [ ] **Step 1: Add the flag to `parse_args()`**

In `run_content_dedup_cluster.py` `parse_args()`, after the `--include-dirs` line, add:

```python
    parser.add_argument("--auto-rewrite", action="store_true",
                        help="Opt-in: dopo l'audit, avvia il loop auto-rewrite "
                             "(motore = agente host via handoff JSON). Default off.")
    parser.add_argument("--fornitore", default=None,
                        help="Fornitore target per --auto-rewrite (es. iren).")
```

- [ ] **Step 2: Trigger the first prepare after the audit**

In `run_content_dedup_cluster.py` `main()`, immediately before `fail = any(...)` near the end, add:

```python
    if args.auto_rewrite:
        if not args.fornitore:
            print("ERROR: --auto-rewrite richiede --fornitore", file=sys.stderr)
            return 2
        import auto_rewrite
        task = auto_rewrite.prepare(args.fornitore)
        print("\n[auto-rewrite] LOOP attivo — motore = questo agente host.", file=sys.stderr)
        print(f"[auto-rewrite] task pronto: {auto_rewrite.task_path()}", file=sys.stderr)
        print("[auto-rewrite] Passi (ripeti finché 'next' è false):", file=sys.stderr)
        print("  1. leggi .tmp/rewrite_task.json", file=sys.stderr)
        print("  2. scrivi .tmp/rewrite_response.json {node_key: nuovo_inner_html}", file=sys.stderr)
        print(f"  3. python3 {Path(__file__).parent / 'auto_rewrite.py'} apply --fornitore {args.fornitore}", file=sys.stderr)
        print("  4. se 'next' true e non target_reached → ri-esegui prepare e ripeti", file=sys.stderr)
        print(f"  primo target: {task['target_page']} ({len(task['nodes'])} nodi)", file=sys.stderr)
```

- [ ] **Step 3: Verify the flag is wired without mutating anything**

Run:
```bash
python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster pvo --path "work/pag-verticali-offerte/fornitori-vert/iren" \
  --auto-rewrite --fornitore iren --skip-languagetool 2>&1 | tail -12
git status --short work/pag-verticali-offerte/fornitori-vert/iren/
```
Expected: audit report path printed + `[auto-rewrite] LOOP attivo ...` instructions + first target; `git status` shows no Iren content changes (only `.tmp/` created, which is gitignored). Clean: `rm -rf work/team-kit/skills/content-dedup-cluster-kit/.tmp`.

- [ ] **Step 4: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py
git commit -m "add: --auto-rewrite opt-in flag on content-dedup router"
```

---

## Task 10: SKILL.md + ADR addendum

**Files:**
- Modify: `KIT/SKILL.md`
- Modify: `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md`

- [ ] **Step 1: Document the auto-rewrite workflow in `SKILL.md`**

After the `## Comandi` section's "Con URL live" block in `KIT/SKILL.md`, add:

````markdown
### Auto-rewrite (opt-in — motore = agente host)

Differenzia automaticamente le pagine di un fornitore finché ogni coppia scende
sotto soglia (0.15 Jaccard). Lo script è LLM-free: la prosa la scrive l'agente
host (Claude/GPT/Gemini) via handoff JSON. **Default OFF.**

```bash
# 1. avvia: audit + primo task
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster pvo --path "work/pag-verticali-offerte/fornitori-vert/iren" \
  --auto-rewrite --fornitore iren

# 2. LOOP (agente host): leggi .tmp/rewrite_task.json → scrivi .tmp/rewrite_response.json
#    → apply → ripeti finché "next": false
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py apply --fornitore iren
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py prepare --fornitore iren
# ... (apply/prepare alternati) ...

# 3. report finale
python3 skills/content-dedup-cluster-kit/scripts/auto_rewrite.py report --fornitore iren
```

**Regole per l'agente in `rewrite_response.json`** (una entry per `node_key`):
- Mantieni invariati: prezzi, `€/kWh`, `€/Smc`, `%`, codici ARERA, `$IT_NRJ_*$`, `href` dei link, nomi fornitori.
- Conserva i tag inline (`<strong>`, `<a href>`); riscrivi solo il testo.
- Spezza i `forbidden_ngrams`; diverdi da `anchor_reference_text`; registro "tu".
- Nodi che droppano un token protetto vengono **rifiutati** da `apply` (riprova all'iterazione dopo).

Anchor (pagina intatta) scelta per priorità SEO da `sub-skills/pvo/autorewrite-config.yaml`.
Backup originali in `.stash-backup/auto-rewrite/<data>/<fornitore>/<asse>/`. Cap `max_iter` poi best-effort + WARN.
````

- [ ] **Step 2: Add a Gotcha to `SKILL.md`**

In `KIT/SKILL.md` `## Gotchas`, add item 7:

```markdown
7. **Auto-rewrite muta i file sorgente** (a differenza dell'audit). Sempre opt-in via `--auto-rewrite`. Backup automatico in `.stash-backup/` prima di scrivere. L'audit puro (senza flag) resta read-only e zero-LLM.
```

- [ ] **Step 3: Append the ADR addendum**

Append to `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md`:

```markdown

## Addendum 2026-05-20 — Auto-rewrite opt-in (agent-in-the-loop)

Estensione: modalità `--auto-rewrite` (default OFF) che riscrive le pagine
non-anchor di un fornitore finché ogni coppia < 0.15 Jaccard.

- **Eccezione a "zero LLM call"**: vale solo per il path opt-in. L'audit-by-default
  resta zero-LLM. Lo script `auto_rewrite.py` NON chiama alcun LLM: la prosa la
  genera l'**agente host** (Claude/GPT/Gemini) via handoff `.tmp/rewrite_task.json`
  → `.tmp/rewrite_response.json`. Nessun SDK vendor, nessuna API key, nessun
  modello hardcoded → kit resta cross-platform.
- **Anchor + riscrivi le altre**: 1 pagina intatta (priorità SEO da config), le
  altre scese sotto soglia vs anchor E vs già-riscritte.
- **Loop control**: `max_iter` per pagina (default 4), poi best-effort + WARN.
- **Preservazione**: validatore token (prezzi/ARERA/CTA/href/nomi fornitori);
  nodi che droppano un token protetto rifiutati. Dashboard/schema/recensioni mai estratti.
- **Pilota**: solo Iren. Generalizzazione fornitori = follow-up.
- **Spec/Plan**: `docs/superpowers/specs/2026-05-20-content-dedup-auto-rewrite-design.md`,
  `docs/superpowers/plans/2026-05-20-content-dedup-auto-rewrite.md`.
```

- [ ] **Step 4: Commit**

```bash
git add work/team-kit/skills/content-dedup-cluster-kit/SKILL.md \
        vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md
git commit -m "docs: document auto-rewrite opt-in in SKILL + ADR addendum"
```

---

## Task 11: Golden run on Iren (the actual goal)

**Files:** (no new files; produces rewritten Iren pages + report)

This is the agent-in-the-loop execution. Run it as the final task once the machinery passes.

- [ ] **Step 1: Pre-check baseline similarity**

Run:
```bash
cd work/pag-verticali-offerte && python3 ../team-kit/skills/content-dedup-cluster-kit/scripts/check_pvo_similarity.py \
  --root . --mode page --threshold 0.15 --json --skip-proofread-output 2>/dev/null \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print([round(p['similarity'],3) for g in d['groups'] if g['name']=='page' for p in g['pairs'] if 'iren' in p['left'] and 'iren' in p['right']])"; cd -
```
Expected: list of 6 similarities, all > 0.15 (baseline ~0.557–0.647).

- [ ] **Step 2: Run the auto-rewrite loop**

```bash
python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster pvo --path "work/pag-verticali-offerte/fornitori-vert/iren" \
  --auto-rewrite --fornitore iren --skip-languagetool
```
Then, as the host agent, repeat until `apply` returns `"next": false`:
1. Read `work/team-kit/skills/content-dedup-cluster-kit/.tmp/rewrite_task.json`.
2. Write `work/team-kit/skills/content-dedup-cluster-kit/.tmp/rewrite_response.json` — one entry per `node_key`, rewriting the inner HTML per the rules (preserve protected tokens + inline tags, break `forbidden_ngrams`, diverge from `anchor_reference_text`, register "tu").
3. `python3 .../auto_rewrite.py apply --fornitore iren` — read `target_reached` / `next`.
4. If `next` true: `python3 .../auto_rewrite.py prepare --fornitore iren` and loop.

- [ ] **Step 3: Generate the report**

Run: `python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/auto_rewrite.py report --fornitore iren`
Expected: prints path to `reports/auto-rewrite-iren-<date>.md`.

- [ ] **Step 4: Verify all pairs now pass + tokens intact**

Run the same command as Step 1.
Expected: every value ≤ 0.15 (pages reaching target) — any page that hit `max_iter` shows a WARN in the report with its best similarity.

Then confirm protected data survived (no price/code/CTA lost) by re-running the audit:
```bash
python3 work/team-kit/skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster pvo --path "work/pag-verticali-offerte/fornitori-vert/iren" --skip-languagetool 2>&1 | tail -5
```
Expected: report written; proofreader QA PASS/WARN (no blocking). Spot-check one rewritten `codice_intro.html` retains its `€/kWh`, ARERA code, `$IT_NRJ_*$`, and Iren links.

- [ ] **Step 5: Commit the rewritten Iren pages**

```bash
rm -rf work/team-kit/skills/content-dedup-cluster-kit/.tmp
git add "work/pag-verticali-offerte/fornitori-vert/iren/builds/" \
        work/team-kit/skills/content-dedup-cluster-kit/reports/
git commit -m "update: differentiate Iren pages below 0.15 similarity (auto-rewrite)"
```

---

## Self-Review notes

- **Spec coverage:** threshold 0.15 (Task 4 config, Task 7 gate), extend-the-kit (Tasks 1–10 all in `KIT/`), host-agent engine via JSON handoff (Tasks 6/7/9, no SDK), anchor+rewrite-others (Tasks 5/6/7), anchor by SEO config (Task 5 `pick_anchor` + Task 4 config), max_iter best-effort+WARN (Task 7 `will_write`/`done` + Task 8 report), opt-in flag audit-by-default intact (Task 9), preservation contract (Task 1 + Task 2 protected containers + Task 7 `_validate_response`), backup (Task 7 `backup_page`), report + Output Contract (Task 8), Iren-only scope (Task 11 + Task 1 supplier list), tests incl. dry-run + golden (Tasks 1–3, 7, 11). No gaps found.
- **Placeholder scan:** none — every code/test step has full code.
- **Type consistency:** `Node(id,tag,inner,start,end)` used identically in Tasks 2/3/7; `segment`/`apply_replacements` signatures match; `load_config`/`axis_pages`/`pick_anchor`/`page_similarity`/`prepare`/`apply`/`tokens_preserved`/`extract_protected` names consistent across tasks.
- **Risk note:** the segmenter assumes well-formed papernest Gutenberg HTML (no unclosed target tags, attrs quoted). Task 2 fixture + Task 11 Step 4 audit catch malformed reinsertion. If a real Iren file has an unbalanced `<li>`, `apply` identity round-trip (Task 7 / Task 8 Step 4) would reveal a diff before any agent rewrite.
```
