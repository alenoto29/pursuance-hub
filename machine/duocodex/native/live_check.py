#!/usr/bin/env python3
"""Structured offline continuity evidence validator; live inference remains disabled.

The former script could certify a model's copied text as shell continuity. Native
owner switching is intentionally unsupported, so no live A->B certification is
currently possible. Do not run inference merely to obtain a PASS message.
"""
import argparse
import json
import os
from pathlib import Path
import stat


def validate_continuity(events):
    """Accept only explicit session evidence, never model prose or shell markers."""
    if not isinstance(events, list) or len(events) > 4096 or any(not isinstance(e, dict) for e in events):
        raise ValueError('Expected a bounded list of structured events.')
    starts = {}
    for event in events:
        if event.get('kind') == 'process_started':
            if all(isinstance(event.get(key), str) and event[key]
                   for key in ('sessionId', 'engineId', 'threadId', 'owner')):
                starts[event['sessionId']] = event
            continue
        if event.get('kind') != 'process_polled' or event.get('exitCode') != 0:
            continue
        start = starts.get(event.get('sessionId'))
        if (start and event.get('engineId') == start['engineId']
                and event.get('threadId') == start['threadId']
                and event.get('owner') != start.get('owner')
                and start.get('owner') and event.get('owner')
                and event.get('ownerAcknowledged') is True
                and event.get('sessionIdSource') == 'native_tool_result'):
            return True
    raise ValueError('Continuity unproven: structured native session/owner evidence missing.')


def read_evidence(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError('Evidence must be a regular file.')
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError('Evidence file too large.')
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path)
    args = parser.parse_args()
    if args.evidence is None:
        parser.error('Live owner switching disabled. Provide offline --evidence; no inference is launched.')
    validate_continuity(read_evidence(args.evidence))
    print('Structured evidence validated; this does not certify a live provider test.')


if __name__ == '__main__':
    main()
