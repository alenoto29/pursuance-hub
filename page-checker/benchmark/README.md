# Page Checker Open Model Benchmark

Prompt set for running the same page-checker benchmark in Claude Code terminal across:

- Kimi 2.6
- v4pro
- GLM 5.1
- MiniMax 2.7

Use one fresh Claude Code session per mode to keep token metrics clean:

1. Open Claude Code terminal from `/Users/alessandro.noto/pursuance-hub` with the target model.
2. Open the model prompt in `page-checker/benchmark/prompts/`.
3. Copy the `NORMAL RUN PROMPT` block first. Let it finish.
4. Start a fresh session with the same model.
5. Copy the `CAVEMAN RUN PROMPT` block. Let it finish.
6. The caveman run creates/refreshes `page-checker/benchmark/runs/<model>/report.md`.

All runs use the same target URL by default:

`https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/`

The usage parser reads local Claude Code JSONL transcripts and records deltas for:

- input tokens
- output tokens
- cache read tokens
- cache creation tokens
- WebSearch/WebFetch request counts

If a model cannot access usage from transcript, it must write `UNAVAILABLE`, not estimates.
