# Adapter Map

Fonte canonica condivisa:

- `references/review-core.md`
- `references/caveman-token-policy.md`
- `references/papernest-editorial-guidelines.md`
- `references/human-writing-guidelines.md`
- `references/papernest-gold-italian-examples.xlsx`
- `scripts/extract_html_text.py`
- `scripts/extract_gold_examples.py`

Adapter:

- Codex: `SKILL.md` oppure `codex/SKILL.md`
- Claude: `claude/CLAUDE.md`
- Antigravity: `antigravity/AGENTS.md`

Regola di manutenzione: aggiorna le reference canoniche, non duplicare regole negli adapter salvo differenze operative della piattaforma.

Regola input: ogni revisione va in `output/<YYYY-MM-DD>__<slug>/`; fase 1 produce sempre `.preliminary-analysis.md`; solo dopo approvazione, HTML locale produce `.italian-final.html`, URL papernest produce `.italian-final.txt`, e il report finale va in `.report.md`.

Regola processo: estrazione e analisi preliminare oggettiva vengono prima di scegliere riferimenti estesi e prima di riscrivere. I riferimenti si aprono solo se attivati da trigger osservabili.

Regola approval gate: dopo l'analisi preliminare crea `<slug>.preliminary-analysis.md` con piano modifiche e `Grill me sulle modifiche`, poi fermati. La revisione finale parte solo dopo approvazione esplicita.

Regola report: dettagliato ma contenuto; spiega giudizio, modifiche e motivi, con esempi rappresentativi. Non elencare ogni micro-fix ripetuto.

Regola token: caricare solo riferimenti necessari e usare gli script; se risparmio token e qualità entrano in conflitto, vince la qualità.
