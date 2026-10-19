# Ported from androoAGI/starnet sidecar/credpool.js (commit d540d50, MIT, (c) 2026 Andrew Sims). See ../NOTICE.
"""Account pool ordering + cooldown for credential rotation.

Turns a list of account keys into an ordered, deduped candidate list: available keys keep their order,
cooling keys sink to the end (soonest-available first). Time comes only from the injected clock
(seconds). Unlike the original, cooldowns can be persisted through an optional `store`
(get_cooldowns() -> {key: until}, set_cooldown(key, until)) because `box run` is a short process.
"""
import math

DEFAULT_COOLDOWN_S = 5 * 60   # long enough to skip a rate-limited account, short enough to recover
MAX_COOLDOWN_S = 60 * 60      # 1 h ceiling: a bogus "retry after 9999999s" can't strand an account
MAX_KEYS = 8                  # sane ceiling on the chain length


class CredPool:
    def __init__(self, clock, cooldown_s=DEFAULT_COOLDOWN_S, max_cooldown_s=MAX_COOLDOWN_S, store=None):
        self.clock = clock
        self.cooldown_s = cooldown_s if isinstance(cooldown_s, (int, float)) and cooldown_s >= 0 else DEFAULT_COOLDOWN_S
        self.max_cooldown_s = max_cooldown_s if isinstance(max_cooldown_s, (int, float)) and max_cooldown_s >= 0 else MAX_COOLDOWN_S
        self.store = store
        self.cooling = dict(store.get_cooldowns()) if store else {}

    def cooling_until(self, key):
        until = self.cooling.get(key)
        if not until:
            return 0
        if until > self.clock():
            return until
        del self.cooling[key]   # expired: clear so the map can't grow unbounded
        return 0

    def order(self, keys):
        seen, uniq = set(), []
        for k in keys or []:
            s = '' if k is None else str(k)
            if not s or s in seen:
                continue
            seen.add(s)
            uniq.append(s)
            if len(uniq) >= MAX_KEYS:
                break
        available, cooling = [], []
        for k in uniq:   # read each cooldown once, then sort on the snapshot
            until = self.cooling_until(k)
            (cooling if until else available).append((until, k))
        cooling.sort()   # soonest-available first, ties by key
        return [k for _, k in available] + [k for _, k in cooling]

    def penalize(self, key, ttl_s=None):
        s = '' if key is None else str(key)
        if not s:
            return
        secs = self.cooldown_s
        if isinstance(ttl_s, (int, float)) and math.isfinite(ttl_s) and ttl_s >= 0:
            secs = min(ttl_s, self.max_cooldown_s)
        until = self.clock() + secs
        self.cooling[s] = until
        if self.store:
            self.store.set_cooldown(s, until)
