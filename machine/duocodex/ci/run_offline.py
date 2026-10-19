#!/usr/bin/env python3
"""Standalone CI suites: any skip is a release gate failure."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
suite = unittest.TestSuite()
for directory in ('tests', 'native/tests', 'harness/tests'):
    if (ROOT / directory).is_dir():
        suite.addTests(unittest.TestLoader().discover(str(ROOT / directory), top_level_dir=str(ROOT / directory)))
result = unittest.TextTestRunner(verbosity=2).run(suite)
if result.skipped:
    print('Release gate failed: mandatory skipped tests', result.skipped, file=sys.stderr)
sys.exit(0 if result.wasSuccessful() and not result.skipped else 1)
