# Local clipping harness

Pilot for MacBook Air M4 / 16 GB: authorized local video → timestamped transcript → grounded local selection → subtitled preview → human review → export. No automatic publishing, campaign submission or cloud model calls.

## What is ready

Python standard-library CLI, Ollama structured selection, bounded input/output, cached chunk checkpoints, local Whisper transcription, FFmpeg rendering, approval fingerprints, localhost review, advisor reports and contract tests. One heavy harness job at a time. The worker is invoked from CLI; it is not a continuously polling source watcher.

Real creator quality, payout economics and 24/7 remote operation require an authorized source, a campaign brief and human labels. Synthetic examples and technical tests cannot establish these.

## Setup on this Mac

Installed during implementation: Homebrew `ffmpeg`, `ffmpeg-full` (libass subtitles), `whisper.cpp`; Ollama `qwen3:8b`; Whisper multilingual base model under `.tmp/models/ggml-base.bin`. Existing models are unchanged. Homebrew full FFmpeg is selected by path without modifying shell configuration.

No Python packages or venv required. Runtime files stay in `.tmp/`; do not commit them. Models installed outside the repo are not synced to the other laptop.

From this directory:

```bash
python3 harness.py doctor
cp config.example.json config.local.json
python3 --version
```

Use `python3 harness.py --config config.local.json COMMAND ...` for your configuration. The global option precedes the command.

On another laptop, install FFmpeg with libass and whisper.cpp, pull a local model and obtain a multilingual Whisper GGML model. Run doctor before production. References: [Ollama chat](https://docs.ollama.com/api/chat), [Whisper.cpp](https://github.com/ggml-org/whisper.cpp), [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html).

## Run a real authorized video

Create a provenance JSON under `.tmp/`:

```json
{"title":"Authorized episode", "origin":"Creator-supplied file / permission reference", "authorized":true, "synthetic":false}
```

Only set authorization after checking your right to use the source. The tool records the assertion; it cannot verify a license itself.

```bash
python3 harness.py --config config.local.json ingest /absolute/path/video.mp4 .tmp/provenance.json
```

The output gives `run_id`. Then:

```bash
python3 harness.py --config config.local.json render RUN_ID /absolute/path/video.mp4
python3 harness.py serve
```

Open `http://127.0.0.1:8765`. Check context, opening/ending, subtitles and audio; label each rendered version. Export produces approved MP4s plus provenance manifest. It does not upload them.

Whisper is unloaded when its process exits; the selector unloads its own Ollama model. Media phases refuse to start while any Ollama model remains resident. Other applications and other Ollama clients are outside the harness's control. Close heavy applications yourself when running batches; the harness never kills them.

## Transcript-first workflow

Input contract:

```json
{
  "source":{"title":"Example","origin":"Permission reference","authorized":true,"synthetic":false},
  "segments":[{"id":"s01","start":0,"end":20,"text":"Actual spoken words."}]
}
```

Times are seconds, finite, ordered and nonoverlapping; IDs are unique. Empty/instruction-like input is flagged. Transcript content never becomes tool instructions. Selection can return zero clips.

```bash
python3 harness.py select fixtures/development.json
```

To render from an externally supplied transcript, explicitly confirm that its timings correspond to the video:

```bash
python3 harness.py attach-video /path/transcript.json /path/video.mp4 --timings-confirmed
python3 harness.py select .tmp/attached/PRINTED_HASH.json
python3 harness.py render RUN_ID /path/video.mp4
```

Binding stores a source hash and does not itself verify transcription accuracy. Render checks duration against the media; human review still checks alignment.

## Layout and limitations

Default is two horizontal videos stacked in a vertical canvas, filling each panel with a centered crop, without blurred padding. An authorized second source is required. Single layout uses a centered vertical crop at 720×1280, 30 fps, one render at a time. No face tracking or editorial vision model in v1. Captions are split into three-word groups with interpolated timing within speech segments. These are not word-aligned timings; labels should record failures before introducing finer alignment.

`render.layout` can be `split`; set an absolute `second_video` path and `second_authorized: true`. The second video loops silently below the original. Check that the campaign permits this format. Dimension/fps settings are validated before execution.

Render settings and source hashes create new fingerprints. Starting a render invalidates the currently exportable render index; a failed job requires rerendering. Old review rows remain in SQLite but do not approve new versions. Never manually edit artifacts; tampered preview/export hashes are detected or repaired.

## Memory, speed and disk

Start with 4096 context / 768 output tokens, one 8B model and one job. Inputs are conservatively bounded in UTF-8 bytes with room for prompt/output, avoiding silent truncation; oversized segments must be split first. A hard 7 GiB model-artifact guard protects this pilot, but artifact size is not runtime RAM.

Record Python peak RSS only as Python RSS. It excludes the model server, Whisper and FFmpeg. For actual machine behavior, observe Activity Monitor memory pressure and swap during a representative run. No real unified-memory peak or clips/day claim is made by this pilot.

`min_free_gib` defaults to 5. A phase refuses to run below it; no automatic deletion. This checks current free space, not a guarantee that a huge source will fit. Use short source files for initial tests.

Retention: inspect `.tmp/runs/`, `.tmp/transcripts/` and `.tmp/attached/` after exporting. Remove only selected harness runtime directories you no longer need. Source videos and external model files are never deleted by the harness. Keep export backups outside runtime folders before cleanup.

## Pause and restart

```bash
python3 harness.py pause
python3 harness.py resume
```

Pause takes effect between chunks/renders, not during a running subprocess. The dashboard has the same control. Re-run the original command to resume. Cached transcripts and completed chunk outputs are reused. Changing the model digest/prompt/selection settings creates a new run; changing rendering preserves transcription and selection.

The worker lock only covers this harness. Do not start independent inference applications while media phases run. A Mac that sleeps stops making progress; use mains power and macOS power settings during a batch. The review dashboard is currently managed by launchd (`com.pursuance.clipping-review`) in this login session, independently of the chat. Its plist/logs live in `.tmp/`. It restarts on failure; it is not installed as a login item for future sessions. Stop it with `launchctl bootout gui/$(id -u)/com.pursuance.clipping-review`. Heavy production jobs remain manual CLI commands.

## Private remote review

Dashboard binds only to localhost. For access from your phone, configure authenticated private-network access separately. With Tailscale already enrolled on Mac and phone, a possible proxy command is:

```bash
tailscale serve --bg http://127.0.0.1:8765
```

If the proxy forwards its tailnet hostname, start the server with `CLIPPING_REVIEW_HOST=your-device.your-tailnet.ts.net python3 harness.py serve`. Only whitelist your actual private hostname. Verify the URL and access controls using your installed Tailscale version. Never use public Funnel for this dashboard. It contains source media and a review token available to any permitted viewer, so restrict network access to your devices. Form mutations require a per-server token; video paths are resolved from known artifacts. Tailscale has not been installed or enrolled by this change. See [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve).

## Evaluate before scaling

```bash
python3 -m unittest discover -s tests -v
python3 harness.py select fixtures/development.json --fixture-response fixtures/response.json
python3 harness.py report RUN_ID
python3 harness.py compare RUN_A RUN_B
```

The fixture-response mode exercises contracts only and is clearly marked in reports. It never establishes model quality. Read `evals/README.md` before held-out evaluation. Human labels require a rendered version, so text-only selection reports show null acceptance rates.

`advisor-report.json` contains model/prompt identifiers, clip titles/ranges, warnings, human review and available runtime/token metrics. It intentionally excludes config, local paths, source media and transcript text. Review notes/titles can contain sensitive content; inspect them before sharing. Optional campaign credentials do not belong in config or notes.

For advisor reviews, provide the report plus specific examples you elect to share. A model score is not a calibrated prediction of virality. Revenue, paid views and campaign approvals are currently unmeasured.
