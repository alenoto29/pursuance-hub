#!/usr/bin/env python3
"""Idle local queue worker. Runs only explicitly queued, allowlisted campaign tasks."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

from core import ROOT, file_hash, read_json
from workspace import finish_job, next_job, recover_interrupted_jobs

CAMPAIGN = ROOT / '.tmp/campaigns/love-and-justice-ep1'
CONFIG = CAMPAIGN / 'config.json'
VIDEO = CAMPAIGN / 'source.mp4'
TRANSCRIPT = ROOT / '.tmp/transcripts/46a2d68f078c7278c311d7ca44cff092506ce1de4c4120af8434939fe2aa89e8/transcript.json'
ACTIVE_PROCESS = None


def stop_worker(signum, _frame):
    if ACTIVE_PROCESS and ACTIVE_PROCESS.poll() is None:
        ACTIVE_PROCESS.terminate()
        try:
            ACTIVE_PROCESS.wait(timeout=5)
        except subprocess.TimeoutExpired:
            ACTIVE_PROCESS.kill()
            ACTIVE_PROCESS.wait(timeout=5)
    raise SystemExit(128 + signum)


def run_command(args):
    global ACTIVE_PROCESS
    process = subprocess.Popen(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ACTIVE_PROCESS = process
    keep_awake = None
    try:
        try:
            keep_awake = subprocess.Popen(['caffeinate', '-i', '-w', str(process.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            pass
        stdout, stderr = process.communicate()
    finally:
        ACTIVE_PROCESS = None
        if keep_awake and keep_awake.poll() is None:
            keep_awake.terminate()
            keep_awake.wait(timeout=3)
    if process.returncode:
        raise RuntimeError((stderr or stdout or 'CLI command failed')[-3000:])
    try:
        return json.loads(stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError('Harness returned invalid JSON: ' + stdout[-1000:]) from error


def campaign_job():
    if not all(path.is_file() for path in (CONFIG, VIDEO, TRANSCRIPT)):
        raise RuntimeError('Campaign config, source video or cached transcript is missing')
    config = read_json(CONFIG)
    transcript = read_json(TRANSCRIPT)
    if transcript['source'].get('authorized') is not True or transcript['source'].get('content_hash') != file_hash(VIDEO):
        raise RuntimeError('Source authorization/hash check failed; no media was processed')
    profiles = config.get('duration_profiles', [])
    if {p.get('id') for p in profiles} != {'15s','20s','30s','60s'}:
        raise RuntimeError('Expected four configured duration profiles: 15s, 20s, 30s and 60s')
    outcomes = []
    for profile in profiles:
        selected = run_command([sys.executable, str(ROOT/'harness.py'), '--config', str(CONFIG), 'select',
                                '--profile', profile['id'], str(TRANSCRIPT)])
        rendered = []
        if selected.get('clips'):
            rendered = run_command([sys.executable, str(ROOT/'harness.py'), '--config', str(CONFIG),
                                    'render', selected['run_id'], str(VIDEO)])
        outcomes.append({'profile': profile['id'], 'run_id': selected.get('run_id'),
                         'candidates': len(selected.get('clips', [])), 'rendered': len(rendered),
                         'warnings': selected.get('warnings', [])})
    return outcomes


def run_once():
    job = next_job()
    if job is None:
        return False
    try:
        if job['kind'] != 'campaign' or job['title'] != 'love-and-justice-ep1':
            raise RuntimeError('Job is not in the local worker allowlist')
        result = campaign_job()
        total = sum(item['rendered'] for item in result)
        no_candidate = total == 0
        finish_job(job['id'], 'done' if no_candidate else 'review',
                   json.dumps({'rendered_previews': total, 'profiles': result}, ensure_ascii=False))
    except Exception as error:
        finish_job(job['id'], 'error', str(error) + '\n' + traceback.format_exc(limit=2))
    return True


def main():
    signal.signal(signal.SIGTERM, stop_worker)
    recover_interrupted_jobs()
    while True:
        try:
            if not run_once():
                time.sleep(15)
        except Exception:
            time.sleep(15)


if __name__ == '__main__':
    if '--once' in sys.argv:
        recover_interrupted_jobs()
        run_once()
    else:
        main()
