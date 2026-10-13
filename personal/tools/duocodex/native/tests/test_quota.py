import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from quota import normalize, windows, select_account


def fixture(**extra):
    outer = {key: extra.pop(key) for key in ('ordinaryUsageAllowed', 'accountId') if key in extra}
    return {**outer, 'rateLimits': {'primary': {'usedPercent': 10, 'windowDurationMins': 300, 'resetsAt': 2000000000}, **extra}}


class QuotaTests(unittest.TestCase):
    def test_explicit_denial_excludes_positive_capacity(self):
        denied = windows(fixture(ordinaryUsageAllowed=False), 'codex')
        healthy = windows(fixture(ordinaryUsageAllowed=True), 'codex')
        self.assertEqual(select_account({'A': denied, 'B': healthy}), 'B')
        self.assertIsNone(select_account({'A': denied, 'B': denied}))

    def test_absent_null_permission_is_unknown_compatibility(self):
        for payload in (fixture(), fixture(ordinaryUsageAllowed=None)):
            snapshot = normalize(payload, 'codex', 'owner')
            self.assertIsNone(snapshot.permission)
            self.assertEqual(select_account({'A': snapshot.windows}), 'A')

    def test_sparse_preserves_secondary_and_denial(self):
        old = normalize(fixture(ordinaryUsageAllowed=False,
                               secondary={'usedPercent': 100, 'windowDurationMins': 10080, 'resetsAt': 100}), 'codex', 'owner')
        new = normalize(fixture(), 'codex', 'owner', old, sparse=True)
        self.assertFalse(new.permission)
        self.assertEqual(new.windows[1]['remaining'], 0)
        self.assertIsNone(select_account({'A': new.windows}))
        self.assertEqual(old.windows[1]['remaining'], 0)

    def test_owner_and_bucket_mismatch_rejected(self):
        for extra in ({'accountId': 'other'}, {'limitId': 'other'}):
            with self.assertRaises(ValueError):
                normalize(fixture(**extra), 'codex', 'owner')

    def test_true_does_not_override_exhausted_window_or_reset(self):
        snapshot = normalize(fixture(ordinaryUsageAllowed=True,
                                     secondary={'usedPercent':100,'windowDurationMins':10080,'resetsAt':1}), 'codex')
        self.assertIsNone(select_account({'A': snapshot.windows}))

    def test_sparse_null_or_positive_update_cannot_certify_recovery(self):
        previous=normalize(fixture(ordinaryUsageAllowed=False),'codex','owner')
        for value in (None, True):
            snapshot=normalize(fixture(ordinaryUsageAllowed=value),'codex','owner',previous,sparse=True)
            self.assertIsNone(select_account({'A':snapshot.windows}))
        recovered=normalize(fixture(ordinaryUsageAllowed=True),'codex','owner')
        self.assertEqual(select_account({'A':recovered.windows}),'A')

    def test_snapshot_input_mutation_does_not_change_admission(self):
        payload=fixture(ordinaryUsageAllowed=False)
        snapshot=normalize(payload,'codex','owner')
        payload['rateLimits']['primary']['usedPercent']=0
        with self.assertRaises(TypeError):
            snapshot.fields['primary']['usedPercent']=0
        self.assertEqual(snapshot.windows[0]['remaining'],90)

    def test_sparse_null_window_preserves_exhausted_required_window(self):
        previous=normalize(fixture(secondary={'usedPercent':100,'windowDurationMins':10080,'resetsAt':1}),'codex','owner')
        snapshot=normalize({'rateLimits':{'secondary':None}},'codex','owner',previous,sparse=True)
        self.assertEqual(snapshot.windows[1]['remaining'],0)
        self.assertIsNone(select_account({'A':snapshot.windows}))

    def test_sparse_window_fields_merge_without_erasing_required_values(self):
        previous = normalize(fixture(), 'codex', 'owner')
        snapshot = normalize({'rateLimits': {'primary': {'usedPercent': 25}}},
                             'codex', 'owner', previous, sparse=True)
        self.assertEqual(snapshot.windows[0]['remaining'], 75)
        self.assertEqual(snapshot.windows[0]['minutes'], 300)

    def test_malformed_bucket_map_is_validation_error(self):
        for value in ('bad', [], 1):
            with self.assertRaises(ValueError):
                normalize({'rateLimitsByLimitId': value}, 'codex')

    def test_malformed_permission_and_windows_fail_closed(self):
        for permission in (0,1,'false',[],{}):
            with self.assertRaises(ValueError):
                normalize(fixture(ordinaryUsageAllowed=permission),'codex')
        for window in ('invalid',1,[],True):
            with self.assertRaises(ValueError):
                normalize({'rateLimits':{'primary':window}},'codex').windows
