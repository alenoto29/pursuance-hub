# Local clipping desk and harness

Pilot for MacBook Air M4 / 16 GB: authorized local video → timestamped transcript → grounded local selection → subtitled preview → human review → export. No automatic publishing, campaign submission or cloud model calls.

## What is ready

Python standard-library CLI, Ollama structured selection, bounded input/output, cached chunk checkpoints, local Whisper transcription, FFmpeg rendering, approval fingerprints, a localhost clip desk, persistent daily tasks/calendar/messages, macOS error notifications, advisor reports and contract tests. One heavy harness job at a time. Login-session LaunchAgents keep the desk available and poll an idle queue; only explicitly queued allowlisted video work runs, and it stops for human review.

Real creator quality, payout economics and 24/7 remote operation require an authorized source, a campaign brief and human labels. Synthetic examples and technical tests cannot establish these.

## Setup on this Mac

Installed during implementation: Homebrew `ffmpeg`, `ffmpeg-full` (libass subtitles), `whisper.cpp`; Ollama `qwen3:8b`; Whisper multilingual base model under `.tmp/models/ggml-base.bin`. Existing models are unchanged. Homebrew full FFmpeg is selected by path without modifying shell configuration.

Install or restart the dashboard and bounded video worker with `./install-services.sh`. This registers login-session LaunchAgents under `~/Library/LaunchAgents`; they restart after login and process exit. The worker stays idle when the queue is empty. An interrupted job resumes from saved transcript-selection checkpoints after worker restart. Stop it with `launchctl bootout gui/$(id -u)/com.pursuance.clipping-worker`. It runs only the fixed Love & Justice episode workflow after the dashboard's queue button is pressed; other tasks are not interpreted as executable shell commands. Keep the authorized source copy at `.tmp/campaigns/love-and-justice-ep1/source.mp4` so the login-session worker can read it.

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

Open `http://127.0.0.1:8765`. The dashboard contains rendered clips, the day's checklist, a calendar, an inbox for messages/approvals/errors, and review/export actions. Check context, opening/ending, subtitles and audio; label each rendered version. Export produces approved MP4s plus provenance manifest. It does not upload them.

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

### Duration profiles

`config.example.json` provides sequential `15s`, `20s`, `30s` and `60s` editorial targets, each with a ±3 second acceptance window. Select one with `python3 harness.py --config config.local.json select --profile 15s TRANSCRIPT.json`. The model identifies a meaningful moment in a bounded transcript chunk; deterministic fitting expands or trims at segment boundaries across the complete transcript while keeping the moment's midpoint. Candidates that cannot fit within the source video are rejected. Review every rendered version; this fitting does not guarantee a natural edit.

The clip desk can store views, qualified views, likes and payout received per preview. Love & Justice estimates payout as the lower of `$1 × qualified views / 1,000` and `$350` per video, based on the supplied campaign brief. Enter platform-verified values manually; analytics are not connected and the estimate is not a payout guarantee. Saved metrics are included in the local advisor report.

Retention: inspect `.tmp/runs/`, `.tmp/transcripts/` and `.tmp/attached/` after exporting. Remove only selected harness runtime directories you no longer need. Source videos and external model files are never deleted by the harness. Keep export backups outside runtime folders before cleanup.

## Pause and restart

```bash
python3 harness.py pause
python3 harness.py resume
```

Pause takes effect between chunks/renders, not during a running subprocess. The dashboard has the same control. Re-run the original command to resume. Cached transcripts and completed chunk outputs are reused. Changing the model digest/prompt/selection settings creates a new run; changing rendering preserves transcription and selection.

The worker lock only covers this harness. Do not start independent inference applications while media phases run. The dashboard and worker are managed by login-session LaunchAgents (`com.pursuance.clipping-review`, `com.pursuance.clipping-worker`). They restart after login and process failure. Stop either with `launchctl bootout gui/$(id -u)/LABEL`.

## Private remote review

The dashboard binds only to localhost. For access from your phone or work computer, configure authenticated private-network access separately. Tailscale is not installed or enrolled on this Mac. With Tailscale enrolled on Mac and device, a possible proxy command is:

```bash
tailscale serve --bg http://127.0.0.1:8765
```

If the proxy forwards its tailnet hostname, start the server with `CLIPPING_REVIEW_HOST=your-device.your-tailnet.ts.net python3 harness.py serve`. Only whitelist your actual private hostname. Verify the URL and access controls using your installed Tailscale version. Never use public Funnel for this dashboard. It contains source media and a review token available to any permitted viewer, so restrict network access to your devices. Form mutations require a per-server token; video paths are resolved from known artifacts. See [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve).

The dashboard and worker LaunchAgents run only in the logged-in user session. The installer wraps both in `caffeinate -s`, which prevents idle system sleep while connected to power; the display may sleep, but closing the MacBook lid or logging out can still stop remote access or work. The worker uses the local Ollama model and does not consume Codex cloud tokens. This is a bounded media worker, not an autonomous Codex agent for arbitrary roadmap tasks. The inbox cannot wake this chat or place phone calls. Errors raised by handled CLI jobs appear in the inbox and trigger a macOS notification. Phone calls and mobile push alerts require separate setup.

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
