# Run notes

URL: https://www.papernest.it/luce-gas/test-4/
Date: 2026-06-18

Downloaded HTML:
`page-checker/scratch/test-4-2026-06-18.html`

Extracted JSON:
`page-checker/scratch/test-4-2026-06-18.extract.json`

Automatic Stage A attempts with `--refs all`:

- `glm-5.1:cloud` -> HTTP 502 Bad Gateway
- `minimax-m3:cloud` -> HTTP 502 Bad Gateway
- `kimi-k2.6:cloud` -> HTTP 502 Bad Gateway

Each automatic attempt generated a full `prompt.txt` of about 98k estimated tokens under:

- `page-checker/split-audit/out-test-4-2026-06-18/glm-5.1-cloud/prompt.txt`
- `page-checker/split-audit/out-test-4-2026-06-18/minimax-m3-cloud/prompt.txt`
- `page-checker/split-audit/out-test-4-2026-06-18/kimi-k2.6-cloud/prompt.txt`

Manual completion used the same local reference set requested by `--refs all`:

- `spam-ai-detection.md`
- `internal-linking-rules.md`
- `italian-patterns.md`
- `verifica-claims.md`
- `italian-exemplars.md`
- `link_pool.json`

Local extraction result:

- 19 headings
- 9 sections
- 13 internal in-body links
- 909 words

Additional checks:

- Gulpease on extracted paragraphs: 57.2, target 55-70, OK
- Link status checks for pool misses: 1 real 404 (`energia-comune/numero-verde/`), 4 HTTP 200 but absent from `link_pool.json`
