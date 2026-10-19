"""Human labels, immutable approval fingerprints, and credential-free advisor reports."""
import json
import math
from pathlib import Path
import shutil

from core import database, digest, file_hash, numeric, read_json, run_dir, write_json
from media import current_artifact
from workspace import clip_metrics


def label(run_id, clip_id, decision, note='', seconds=0, fingerprint=None):
    if decision not in ('approved', 'rejected', 'needs_edit') or not numeric(seconds) or seconds < 0 or len(note) > 2000:
        raise ValueError('Invalid human review')
    artifact, _ = current_artifact(run_id, clip_id)
    if fingerprint != artifact['fingerprint']:
        raise ValueError('Preview version changed; refresh before submitting review')
    with database() as db:
        db.execute('INSERT OR REPLACE INTO reviews VALUES (?,?,?,?,?,?)',
                   (run_id, clip_id, fingerprint, decision, note, seconds))
    return {'decision': decision, 'fingerprint': fingerprint}


def report(run_id):
    directory = run_dir(run_id)
    selection = read_json(directory / 'selection.json')
    with database() as db:
        rows = {r['clip']: dict(r) for r in db.execute('SELECT * FROM reviews WHERE run=?', (run_id,))}
    clips = []
    for clip in selection['clips']:
        review = rows.get(clip['id'])
        try:
            artifact, _ = current_artifact(run_id, clip['id'])
            current = review is not None and review['fingerprint'] == artifact['fingerprint']
        except (ValueError, FileNotFoundError):
            current = False
        clips.append({'id': clip['id'], 'title': clip['title'], 'start': clip['start'], 'end': clip['end'],
                      'review': review if current else None, 'stale_review': review is not None and not current,
                      'metrics': clip_metrics(run_id,clip['id'])})
    labeled = [x['review'] for x in clips if x['review']]
    accepted = sum(x['decision'] == 'approved' for x in labeled)
    return {'run_id': run_id, 'model': selection['model'], 'model_digest': selection['model_digest'],
            'prompt_hash': selection['prompt_hash'], 'synthetic': selection['synthetic'], 'fixture_model': selection['fixture_model'],
            'selection_seconds': selection['selection_seconds'], 'metrics': selection['metrics'],
            'python_peak_rss_bytes': selection['python_peak_rss_bytes'], 'resource_note': selection['resource_note'],
            'warnings': selection['warnings'], 'clips': clips, 'labeled_clips': len(labeled),
            'acceptance_rate': accepted / len(labeled) if labeled else None,
            'correction_seconds': sum(x['correction_seconds'] for x in labeled),
            'unmeasured': ['unified memory peak', 'context fidelity unless manually labeled', 'views', 'paid views', 'revenue'],
            'evidence_note': 'Contract and synthetic tests do not prove editorial quality or revenue. Partial human labels may be biased.'}


def export(run_id):
    directory = run_dir(run_id)
    result = report(run_id)
    approved = [x for x in result['clips'] if x['review'] and x['review']['decision'] == 'approved']
    artifacts = [(x, *current_artifact(run_id, x['id'])) for x in approved]
    export_id = digest([item['fingerprint'] for _, item, _ in artifacts])[:16]
    target = directory / 'exports' / export_id
    target.mkdir(parents=True, exist_ok=True)
    manifest = {'run_id': run_id, 'source': read_json(directory / 'selection.json')['source'], 'clips': []}
    for clip, artifact, path in artifacts:
        filename = clip['id'] + '.mp4'
        dest = target / filename
        if not dest.exists() or file_hash(dest) != artifact['video_hash']:
            temporary = dest.with_suffix('.part')
            shutil.copy2(path, temporary)
            if file_hash(temporary) != artifact['video_hash']:
                raise ValueError('Export copy failed integrity check')
            temporary.replace(dest)
        manifest['clips'].append({'file': filename, 'title': clip['title'], 'fingerprint': artifact['fingerprint'], 'sha256': artifact['video_hash']})
    write_json(target / 'manifest.json', manifest)
    write_json(directory / 'advisor-report.json', result)
    return target
