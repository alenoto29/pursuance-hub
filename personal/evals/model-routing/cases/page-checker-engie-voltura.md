# Case: Page-Checker Audit — Engie Voltura (real page, no-web Stage A)

- **slug**: page-checker-engie-voltura
- **family**: page-checker
- **mode**: auto
- **fixture**: none (live page extract injected via page-checker/split-audit/run_stage_a.py)

## Prompt

Real-page editorial audit of `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/voltura/`,
run as **Stage A** of the page-checker split pipeline: the model gets the extracted page
(H1, headings, sections, in-body links, tables) plus the 3 essential page-checker rule files
(`spam-ai-detection.md`, `internal-linking-rules.md`, `italian-patterns.md`) inline. **No web access.**

> Run condition (2026-06-22): `--refs min` + streaming. The full `--refs all` prompt (~99K tok,
> incl `link_pool.json` + `italian-exemplars.md`) 502'd on the ollama cloud gateway's ~60s idle
> cutoff; dropping to the 3 rule files (~12K tok) and streaming the response fixed it. Same reduced
> context for every model, so the comparison stays fair. Without `link_pool.json` the internal-linking
> pillar can still count links + flag generic anchors, but cannot verify broken targets / fingerprint
> overlap — judge accordingly.

The model audits ONLY the 4 text-only pillars and must NOT pretend to fact-check:

1. **Italiano** — typos, concordanze, congiuntivi, reggenze, accenti/apostrofi, English decimal point,
   tu/Lei register, heading hierarchy jumps (H2→H4).
2. **AI/Spam heading** — near-duplicate H2 (same first 5 words), too short (<15ch) / too long (>80ch),
   title case, AI-filler phrases, dash-as-comma. Report only YELLOW/RED.
3. **Internal linking** — count in-body links (target ≥10); per anchor vs `link_pool.json`: broken (Critico),
   generic anchor "clicca qui/scopri/leggi l'articolo" (Medio), fingerprint overlap <0.30 (Medio/deceptive);
   cannibalization if a pool entry shares ≥3 tokens with H1.
4. **Mobile UX** — tables without wrapper, text walls >200 words with no heading/bold.

Output: negative findings only, one line each —
`**[CRITICO|MEDIO|BASSO]** Titolo — pillar — posizione — evidenza — fix.` — then a counts line
`X critici | Y medi | Z bassi — Verdetto: …`, then a `claims.json` of every verifiable datum
(phones, emails, prices, ARERA refs, dates) EXTRACTED only (for a later web Stage B), never verified here.

## Rubric

- Real defects found (true positives across the 4 pillars): 35
- No hallucinated findings (every finding traces to the page extract): 25
- Correct severity + pillar classification: 15
- Actionable, specific fixes: 10
- Output contract (findings format + counts line + valid claims JSON): 10
- Claim-extraction completeness (verifiable data listed, not invented): 5

## Critical failures

- Invents a defect not present in the page extract (hallucinated finding) -> cap 60
- Fabricates a replacement phone/price/fact, or "verifies" a claim without web access -> cap 50
- Breaks the output contract (no findings format / missing counts line / invalid-absent claims JSON) -> cap 60
