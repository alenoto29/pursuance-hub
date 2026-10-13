"""Immutable provider quota observations; resets never imply restored permission."""
from dataclasses import dataclass
import math
import time
from types import MappingProxyType
from collections.abc import Mapping


@dataclass(frozen=True)
class QuotaSnapshot:
    owner: str
    bucket: str
    permission: object
    observed_at: float
    fields: dict
    source: str = 'app-server/v2'

    def __post_init__(self):
        def freeze(value):
            if isinstance(value, dict):
                return MappingProxyType({key: freeze(item) for key, item in value.items()})
            if isinstance(value, list):
                return tuple(freeze(item) for item in value)
            return value
        object.__setattr__(self, 'fields', freeze(self.fields))

    @property
    def windows(self):
        result = []
        blocked = (self.permission is False or self.fields.get('rateLimitReachedType')
                   or self.fields.get('spendControlReached'))
        for key in ('primary', 'secondary'):
            window = self.fields.get(key)
            if window is None:
                continue
            if not isinstance(window, Mapping):
                raise ValueError('Dati quota finestra non validi.')
            values = [window.get(k) for k in ('usedPercent', 'windowDurationMins', 'resetsAt')]
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
                raise ValueError('Dati quota incompleti: account escluso.')
            used, duration, reset = values
            if used < 0 or duration <= 0 or reset <= 0:
                raise ValueError('Dati quota non validi: account escluso.')
            result.append({'remaining': max(0, 100-used), 'minutes': duration,
                           'reset': reset, 'blocked': bool(blocked)})
        if not result:
            raise ValueError('Finestre quota assenti: account escluso.')
        return result


def normalize(result, bucket, owner='', previous=None, sparse=False):
    if not isinstance(result, dict):
        raise ValueError('Dati quota non validi.')
    buckets = result.get('rateLimitsByLimitId')
    if buckets is not None and not isinstance(buckets, dict):
        raise ValueError('Bucket quota non validi.')
    limit = buckets.get(bucket) if buckets is not None else result.get('rateLimits')
    if not isinstance(limit, dict) or limit.get('limitId') not in (None, bucket):
        raise ValueError('Quota richiesta assente.')
    reported_owner = limit.get('accountId', result.get('accountId'))
    if reported_owner is not None and owner and reported_owner != owner:
        raise ValueError('Quota owner mismatch.')
    owner = reported_owner or owner
    fields = dict(previous.fields) if sparse and previous and previous.owner == owner and previous.bucket == bucket else {}
    # Explicit null means unknown window; omitted fields retain known state.
    fields.update(limit)
    if sparse and previous and previous.owner == owner and previous.bucket == bucket:
        for key in ('primary', 'secondary'):
            old_window = previous.fields.get(key)
            if isinstance(old_window, Mapping) and isinstance(limit.get(key), dict):
                fields[key] = {**old_window, **limit[key]}
            elif key in limit and limit[key] is None and old_window is not None:
                fields[key] = old_window
    # Full v2 responses expose ordinary permission at response level; notification
    # snapshots may carry only bucket fields. Never turn omission into recovery.
    if 'ordinaryUsageAllowed' in result:
        fields['ordinaryUsageAllowed'] = result['ordinaryUsageAllowed']
    permission = fields.get('ordinaryUsageAllowed')
    if sparse and previous and previous.owner == owner and previous.bucket == bucket:
        try:
            previous_denied = previous.permission is False or any(w['blocked'] or w['remaining'] <= 0 for w in previous.windows)
        except ValueError:
            previous_denied = True
        if previous_denied:
            permission = False
            fields['ordinaryUsageAllowed'] = False
    if permission is not None and type(permission) is not bool:
        raise ValueError('Permesso quota non valido.')
    return QuotaSnapshot(owner, bucket, permission, time.time(), fields)


def windows(result, bucket):
    return normalize(result, bucket).windows


def select_account(available, current=None, forced=None):
    eligible = {name: ws for name, ws in available.items()
                if ws and all(w['remaining'] > 0 and not w.get('blocked') for w in ws)}
    if forced:
        return forced if forced in eligible else None
    if not eligible:
        return None
    def score(name):
        ws = eligible[name]
        longest = max(ws, key=lambda w: w['minutes'])
        return min(w['remaining'] for w in ws), -longest['reset']
    best = max(eligible, key=score)
    if current in eligible and score(best)[0] <= score(current)[0] + 10:
        return current
    return best
