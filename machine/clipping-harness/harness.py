#!/usr/bin/env python3
"""Local clipping pilot CLI; no automatic publication or cloud inference."""
import argparse
import json
from pathlib import Path
import sys

from core import ROOT, STATE, config, doctor, file_hash, lock, read_json, run_dir, select, transcript, write_json
from media import render, transcribe
from review import export, report
from workspace import log_agent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('doctor')
    s = sub.add_parser('select'); s.add_argument('transcript', type=Path); s.add_argument('--profile', help='Duration profile ID from config')
    s.add_argument('--fixture-response', type=Path, help='Contract testing only; never a model benchmark')
    v = sub.add_parser('ingest'); v.add_argument('video', type=Path); v.add_argument('provenance', type=Path)
    a = sub.add_parser('attach-video'); a.add_argument('transcript', type=Path); a.add_argument('video', type=Path); a.add_argument('--timings-confirmed', action='store_true', required=True)
    r = sub.add_parser('render'); r.add_argument('run'); r.add_argument('video', type=Path)
    for name in ('report', 'export'):
        r = sub.add_parser(name); r.add_argument('run')
    s = sub.add_parser('serve'); s.add_argument('--port', type=int, default=8765)
    sub.add_parser('pause'); sub.add_parser('resume')
    compare = sub.add_parser('compare'); compare.add_argument('runs', nargs='+')
    args = parser.parse_args()
    c = config(args.config)
    if args.command == 'doctor':
        output = doctor(c)
    elif args.command == 'select':
        if args.profile:
            profile = next((p for p in c.get('duration_profiles', []) if p['id'] == args.profile), None)
            if profile is None:
                raise ValueError('Unknown duration profile: ' + args.profile)
            c.update(min_duration=profile['min_duration'], max_duration=profile['max_duration'],
                     target_duration=profile['target_seconds'], duration_profile=profile['id'])
        with lock():
            output = select(read_json(args.transcript), c, read_json(args.fixture_response) if args.fixture_response else None)
    elif args.command == 'attach-video':
        data = transcript(read_json(args.transcript))
        data['source']['content_hash'] = file_hash(args.video)
        path = STATE / 'attached' / (data['source']['content_hash'] + '.json')
        write_json(path, data)
        output = {'transcript': str(path), 'warning': 'User confirms transcript matches this video and timings'}
    elif args.command == 'ingest':
        with lock():
            data = transcribe(args.video, read_json(args.provenance), c)
            output = select(data, c)
    elif args.command == 'render':
        with lock():
            output = render(args.run, args.video, c)
    elif args.command == 'report':
        output = report(args.run)
        write_json(run_dir(args.run) / 'advisor-report.json', output)
    elif args.command == 'export':
        output = {'export': str(export(args.run))}
    elif args.command == 'compare':
        output = [report(rid) for rid in args.runs]
        write_json(STATE / 'comparison.json', output)
    elif args.command == 'serve':
        from dashboard import serve
        serve(args.port)
        return
    else:
        STATE.mkdir(parents=True, exist_ok=True)
        if args.command == 'pause': (STATE / 'paused').touch()
        else: (STATE / 'paused').unlink(missing_ok=True)
        output = {'paused': (STATE / 'paused').exists()}
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        try:
            log_agent('Errore nel task locale', str(error), kind='error')
        except Exception:
            pass
        print('ERROR: ' + str(error), file=sys.stderr)
        sys.exit(1)
