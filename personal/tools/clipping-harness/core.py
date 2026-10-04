"""Contracts, local model adapter and durable selection. Python standard library only."""
import contextlib
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import shutil
import sqlite3
import subprocess
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '.tmp'
PROMPT = ROOT / 'prompts/select.txt'
SCHEMA = {'type': 'object', 'required': ['clips'], 'additionalProperties': False, 'properties': {
    'clips': {'type': 'array', 'maxItems': 3, 'items': {'type': 'object',
        'required': ['start_id', 'end_id', 'title', 'reason'], 'additionalProperties': False,
        'properties': {key: {'type': 'string'} for key in ('start_id', 'end_id', 'title', 'reason')}}}}}
SUSPICIOUS = re.compile(r'ignore\s+(all\s+|previous\s+|prior\s+)?instructions|ignore\s+previous|\bsystem\s*:|\byou are\s+(?:an?\s+)?(?:assistant|agent|model|chatgpt)\b|ignora\s+(le\s+)?istruzioni', re.I)


def read_json(path):
    return json.loads(Path(path).read_text(), parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Non-finite JSON: ' + x)))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.part')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))
    tmp.replace(path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def numeric(x):
    return type(x) in (int, float) and math.isfinite(x)


def transcript(data):
    source = data.get('source', {})
    if source.get('authorized') is not True or not source.get('origin') or not source.get('title'):
        raise ValueError('Source requires title, origin and authorized=true')
    segments = data.get('segments')
    if not isinstance(segments, list) or not segments:
        raise ValueError('Empty or missing transcript segments')
    ids, last = set(), 0
    for s in segments:
        if not isinstance(s, dict) or not isinstance(s.get('id'), str) or not s['id'] or s['id'] in ids:
            raise ValueError('Segment IDs must be unique nonempty strings')
        if not numeric(s.get('start')) or not numeric(s.get('end')) or not 0 <= s['start'] < s['end'] or s['start'] < last:
            raise ValueError('Segment times must be finite, ordered and nonoverlapping')
        if not isinstance(s.get('text'), str) or not s['text'].strip():
            raise ValueError('Segment text must be nonempty')
        if SUSPICIOUS.search(s['text']):
            raise ValueError('Instruction-like transcript content flagged for human review: ' + s['id'])
        ids.add(s['id'])
        last = s['end']
    return data


def config(path=None):
    c = read_json(path or ROOT / 'config.example.json')
    for k, low, high in [('context_tokens', 2048, 8192), ('output_tokens', 128, 2048),
                         ('chunk_chars', 500, 8000), ('overlap_segments', 0, 10), ('max_clips', 1, 20)]:
        if type(c.get(k)) is not int or not low <= c[k] <= high:
            raise ValueError('Invalid configuration: ' + k)
    for k in ('min_duration', 'max_duration', 'timeout_seconds', 'min_free_gib'):
        if not numeric(c.get(k)) or c[k] <= 0:
            raise ValueError('Invalid configuration: ' + k)
    if c['min_duration'] > c['max_duration'] or c['max_duration'] > 180:
        raise ValueError('Invalid duration bounds')
    if not isinstance(c.get('model'), str) or ':cloud' in c['model']:
        raise ValueError('Local model required')
    if len(json.dumps(c.get('campaign', {}))) > 2000:
        raise ValueError('Campaign brief too large')
    profiles = c.get('duration_profiles', [])
    if not isinstance(profiles, list) or len(profiles) > 8:
        raise ValueError('Invalid duration profiles')
    ids = set()
    for profile in profiles:
        if not isinstance(profile, dict) or not isinstance(profile.get('id'), str) or profile['id'] in ids:
            raise ValueError('Invalid duration profile ID')
        ids.add(profile['id'])
        target = profile.get('target_seconds')
        low, high = profile.get('min_duration'), profile.get('max_duration')
        if any(not numeric(v) for v in (target, low, high)) or not 7 <= low <= target <= high <= 180:
            raise ValueError('Invalid duration profile bounds')
    return c


def chunks(segments, budget, overlap):
    i = 0
    while i < len(segments):
        j, size = i, 0
        while j < len(segments):
            n = len(json.dumps(segments[j], ensure_ascii=False).encode()) + 2
            if n > budget:
                raise ValueError('Segment exceeds chunk budget; split the transcript first')
            if size + n > budget:
                break
            size += n
            j += 1
        yield segments[i:j]
        if j == len(segments):
            break
        i = max(i + 1, j - overlap)


def fit_duration(block, first, last, c):
    target = c.get('target_duration')
    original_start, original_end = block[first]['start'], block[last]['end']
    if target is None:
        return first, last
    focal = (original_start + original_end) / 2
    choices = []
    for i in range(len(block)):
        if block[i]['start'] > focal:
            break
        for j in range(i, len(block)):
            start, end = block[i]['start'], block[j]['end']
            duration = end - start
            if duration > c['max_duration']:
                break
            if start <= focal <= end and c['min_duration'] <= duration <= c['max_duration']:
                overlap = max(0.0, min(end, original_end) - max(start, original_start))
                lost = (original_end - original_start) - overlap
                choices.append((abs(duration - target) * 4 + lost * 2, i, j))
    if not choices:
        raise ValueError('No contiguous transcript window meets the selected duration profile')
    _, i, j = min(choices)
    return i, j


def candidates(response, block, c, full_segments=None):
    if not isinstance(response, dict) or set(response) != {'clips'} or not isinstance(response['clips'], list) or len(response['clips']) > 3:
        raise ValueError('Expected clips array, max 3 items')
    lookup = {s['id']: i for i, s in enumerate(block)}
    result = []
    for item in response['clips']:
        if not isinstance(item, dict) or set(item) != {'start_id', 'end_id', 'title', 'reason'}:
            raise ValueError('Invalid clip fields')
        if any(not isinstance(item[k], str) for k in item):
            raise ValueError('Clip fields must be strings')
        if item['start_id'] not in lookup or item['end_id'] not in lookup:
            raise ValueError('Unknown segment ID')
        local_a, local_b = lookup[item['start_id']], lookup[item['end_id']]
        if local_a > local_b:
            raise ValueError('Reversed segment range')
        segments = full_segments if full_segments is not None else block
        global_lookup = {segment['id']: index for index, segment in enumerate(segments)}
        a, b = global_lookup[block[local_a]['id']], global_lookup[block[local_b]['id']]
        a, b = fit_duration(segments, a, b, c)
        start, end = segments[a]['start'], segments[b]['end']
        if not c['min_duration'] <= end - start <= c['max_duration']:
            raise ValueError('Duration outside campaign bounds')
        if not item['title'].strip() or len(item['title']) > 120 or not item['reason'].strip() or len(item['reason']) > 400:
            raise ValueError('Invalid title/reason length')
        result.append(dict(item, start=start, end=end, segment_ids=[s['id'] for s in segments[a:b + 1]]))
    return result


def dedupe(items, limit):
    result = []
    for item in items:
        if any(max(0, min(item['end'], x['end']) - max(item['start'], x['start'])) /
               min(item['end'] - item['start'], x['end'] - x['start']) >= .5 for x in result):
            continue
        result.append(item)
    return result[:limit]


def api(endpoint, body=None, timeout=15):
    request = urllib.request.Request('http://127.0.0.1:11434/api/' + endpoint,
        data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def local_model(c):
    resident = api('ps').get('models', [])
    if any(m['name'] != c['model'] for m in resident):
        raise ValueError('Another Ollama model is resident; stop it before the pilot')
    models = api('tags')['models']
    match = next((m for m in models if m['name'] == c['model']), None)
    if not match or match.get('remote_host') or not match.get('size'):
        raise ValueError('Configured model is not installed locally: ' + c['model'])
    if match['size'] > 7 * 1024 ** 3:
        raise ValueError('Model exceeds the 7 GiB artifact budget for this 16 GB pilot')
    return match['digest']


def infer(block, c, repair=None):
    instruction = PROMPT.read_text()
    payload = {'campaign': c['campaign'], 'min_duration': c['min_duration'], 'max_duration': c['max_duration'],
               'target_duration': c.get('target_duration'), 'segments': block}
    if repair:
        instruction += '\nPrevious output failed validation: ' + repair + '. Return a valid result or an empty clips list.'
    if len((instruction + json.dumps(payload, ensure_ascii=False)).encode()) + c['output_tokens'] + 256 > c['context_tokens']:
        raise ValueError('Prompt exceeds conservative context budget')
    reply = api('chat', {'model': c['model'], 'stream': False, 'think': False, 'keep_alive': '2m', 'format': SCHEMA,
        'messages': [{'role': 'system', 'content': instruction}, {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}],
        'options': {'num_ctx': c['context_tokens'], 'num_predict': c['output_tokens'], 'temperature': 0, 'seed': 42}}, c['timeout_seconds'])
    if reply.get('prompt_eval_count', 0) + c['output_tokens'] >= c['context_tokens']:
        raise ValueError('Prompt may have saturated model context')
    if reply.get('done_reason') == 'length':
        raise ValueError('Model output token budget exhausted')
    value = json.loads(reply['message']['content'])
    metrics = {k: reply.get(k) for k in ('prompt_eval_count', 'eval_count', 'total_duration', 'load_duration')}
    return value, metrics


def space(c):
    STATE.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(STATE).free < c['min_free_gib'] * 1024 ** 3:
        raise ValueError('Insufficient disk space; no files were removed')


@contextlib.contextmanager
def lock():
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / 'worker.lock').open('w') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another heavy job is running')
        yield


def check_pause():
    if (STATE / 'paused').exists():
        raise ValueError('Worker paused; resume from dashboard or remove .tmp/paused')


def database():
    STATE.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(STATE / 'state.sqlite')
    db.row_factory = sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS reviews (run TEXT, clip TEXT, fingerprint TEXT, decision TEXT, note TEXT, correction_seconds REAL, PRIMARY KEY(run,clip))')
    return db


def select(data, c, mock=None):
    data = transcript(data)
    model_digest = 'fixture' if mock is not None else local_model(c)
    identity = {'selector_version': 2, 'transcript': data, 'model': c['model'], 'model_digest': model_digest, 'prompt': PROMPT.read_text(),
                'settings': {k: c[k] for k in c if k not in ('render', 'whisper_model', 'min_free_gib')}, 'fixture': mock}
    run_id = digest(identity)[:24]
    run_dir = STATE / 'runs' / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest = run_dir / 'selection.json'
    if manifest.exists():
        return read_json(manifest)
    write_json(run_dir / 'transcript.json', data)
    items, metrics, warnings = [], [], []
    started = time.monotonic()
    try:
        overhead = len((PROMPT.read_text() + json.dumps({'campaign': c['campaign'], 'min_duration': c['min_duration'], 'max_duration': c['max_duration'],
            'target_duration': c.get('target_duration'), 'segments': []}, ensure_ascii=False)).encode()) + 512
        budget = min(c['chunk_chars'], c['context_tokens'] - c['output_tokens'] - overhead)
        if budget < 500:
            raise ValueError('Context budget leaves insufficient space for transcript')
        for n, block in enumerate(chunks(data['segments'], budget, c['overlap_segments'])):
            check_pause()
            space(c)
            checkpoint = run_dir / f'chunk-{n:04}.json'
            if checkpoint.exists():
                saved = read_json(checkpoint)
            else:
                saved = {'clips': [], 'metrics': [], 'warnings': []}
                for attempt in range(2):
                    try:
                        raw, metric = (mock, {}) if mock is not None else infer(block, c, saved['warnings'][-1] if saved['warnings'] else None)
                        saved['metrics'].append(metric)
                        saved['clips'] = candidates(raw, block, c, data['segments'])
                        break
                    except (ValueError, KeyError, TypeError) as error:
                        saved['warnings'].append(str(error))
                write_json(checkpoint, saved)
            items.extend(saved['clips'])
            metrics.extend(saved['metrics'])
            warnings.extend(saved['warnings'])
    finally:
        if mock is None:
            try:
                api('generate', {'model': c['model'], 'keep_alive': 0}, 30)
                if api('ps').get('models'):
                    raise ValueError('Model remains resident')
            except Exception:
                warnings.append('Model unload failed; use ollama stop ' + c['model'])
    clips = dedupe(items, c['max_clips'])
    for clip in clips:
        clip['id'] = digest(clip)[:16]
    result = {'run_id': run_id, 'source': data['source'], 'model': c['model'], 'model_digest': model_digest,
              'prompt_hash': digest(PROMPT.read_text()), 'synthetic': data['source'].get('synthetic', False),
              'fixture_model': mock is not None, 'clips': clips, 'warnings': warnings, 'metrics': metrics,
              'selection_seconds': round(time.monotonic() - started, 3),
              'python_peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              'resource_note': 'macOS Python process peak RSS only; excludes Ollama, Whisper and FFmpeg. Not unified memory peak.',
              'config': c}
    write_json(manifest, result)
    write_json(run_dir / 'checkpoint-summary.json', {'decisions': ['Grounded segment IDs', 'Sequential phases', 'Human review'],
               'data': ['Cached transcript', 'Selected clips'], 'warnings': warnings})
    return result


def run_dir(run_id):
    if not re.fullmatch(r'[a-f0-9]{24}', run_id):
        raise ValueError('Invalid run ID')
    path = STATE / 'runs' / run_id
    if not path.exists():
        raise ValueError('Unknown run')
    return path


def doctor(c):
    result = {'ffmpeg': shutil.which('ffmpeg'), 'ffprobe': shutil.which('ffprobe'), 'whisper': shutil.which('whisper-cli'),
              'free_disk_gib': round(shutil.disk_usage(ROOT).free / 1024 ** 3, 2), 'model': c['model']}
    try:
        result['model_digest'] = local_model(c)
    except Exception as error:
        result['model_error'] = str(error)
    model_path = Path(c['whisper_model'])
    if not model_path.is_absolute():
        model_path = ROOT / model_path
    result['whisper_model_available'] = model_path.is_file()
    result['ready_selection'] = 'model_error' not in result and result['free_disk_gib'] >= c['min_free_gib']
    from media import command
    try:
        result['subtitle_filter'] = ' subtitles ' in command(['ffmpeg', '-hide_banner', '-filters'], 30)
    except Exception as error:
        result['subtitle_filter'] = False
        result['ffmpeg_error'] = str(error)
    split = c['render'].get('layout') == 'split'
    result['second_video_ready'] = not split or (c['render'].get('second_authorized') is True and bool(c['render'].get('second_video')) and Path(c['render']['second_video']).is_file())
    result['ready_video'] = result['second_video_ready'] and result['subtitle_filter'] and result['ready_selection'] and all(result[k] for k in ('ffmpeg', 'ffprobe', 'whisper', 'whisper_model_available'))
    return result


def require_models_unloaded():
    try:
        resident = api('ps').get('models', [])
    except OSError as error:
        raise ValueError('Cannot verify Ollama memory state before media phase') from error
    if resident:
        raise ValueError('Unload Ollama models before transcription/rendering to preserve memory')
