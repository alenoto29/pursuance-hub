"""Class -> tier ladder (T0 -> T1 -> T3 -> T4), escalation, caps, cache.

Escalate to the next tier only when the validator rejects the output or no provider of the tier is
usable. rate_limit / quota_exhausted -> cool the account and try the next one; transient errors ->
1 retry on the same provider (never on T4); auth / billing / format / policy / local errors -> stop.
Cloud tiers (T3-T4) share `run_token_cap`; T0, T1 and the router are local and unlimited.
"""
import hashlib
import json
import math
import re
import time
import uuid
from dataclasses import dataclass
from datetime import datetime

from box import t0
from box.classes import validate
from box.credpool import CredPool
from box.decide import choose_class
from box.errorclass import ProviderError, classify
from box.providers import Unavailable

CLOUD = ('T3', 'T4')
STOP = {'auth', 'billing', 'format_error', 'content_policy_blocked', 'local_error', 'context_overflow'}
ROTATE = {'rate_limit', 'quota_exhausted'}

EXIT_OK, EXIT_REJECTED, EXIT_USAGE, EXIT_BUDGET, EXIT_ERROR, EXIT_UNAVAILABLE = 0, 1, 2, 3, 4, 5


@dataclass
class Outcome:
    status: str          # ok | cached | rejected | budget | error | unavailable | usage
    exit_code: int
    text: str = ''       # validated answer (stdout)
    message: str = ''    # human-readable reason (stderr)
    cls: str = ''
    run_id: str = ''


def normalize(prompt):
    return ' '.join(prompt.split())


def estimate_tokens(*texts):
    return math.ceil(sum(len(t) for t in texts) / 4)


PATH_RE = re.compile(r'(?:~|/(?:Users|home|private|var|tmp))/[^\s\'"):,]+')


def scrub(text):
    """Ledger-safe error text: no local paths (account homes), bounded length."""
    return PATH_RE.sub('<path>', str(text or ''))[:300]


def local_midnight(ts):
    return datetime.fromtimestamp(ts).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()


class Run:
    """One `box run`: owns run_id, attempt numbering and the ledger rows."""

    def __init__(self, ledger, clock, timer, prompt_hash):
        self.id = uuid.uuid4().hex[:12]
        self.ledger, self.clock, self.timer = ledger, clock, timer
        self.prompt_hash = prompt_hash
        self.attempt = 0
        self.cloud_tokens = 0

    def ms(self, start):
        return int((self.timer() - start) * 1000)

    def record(self, status, **kw):
        self.attempt += 1
        self.ledger.record(self.id, self.attempt, status, prompt_hash=self.prompt_hash, **kw)


class Box:
    def __init__(self, cfg, ledger, clock=time.time, timer=time.monotonic, ollama=None, codex=None, claude=None):
        self.cfg, self.ledger, self.clock, self.timer = cfg, ledger, clock, timer
        self.ollama, self.codex, self.claude = ollama, codex, claude
        self.pool = CredPool(clock, store=ledger)

    # ---- candidates per tier: (provider, account label, pool key, model, call) ----
    def candidates(self, tier, jc, prompt):
        m = self.cfg.models.get(tier)
        if not m:
            return []
        if tier == 'T1' and self.ollama:
            names = [m['name']] + ([m['fallback']] if m.get('fallback') else [])
            return [('ollama', '', None, n,
                     lambda n=n: self.ollama.chat(n, m['num_ctx'], jc.system, prompt, jc.think, jc.wants_json))
                    for n in names]
        if tier == 'T3' and self.codex:
            accounts = {'codex:' + a['label']: a for a in self.cfg.providers.get('codex', {}).get('accounts', [])}
            return [('codex', accounts[k]['label'], k, m['name'],
                     lambda a=accounts[k]: self.codex.call(a['home'], jc.system, prompt, m['name']))
                    for k in self.pool.order(list(accounts))]
        if tier == 'T4' and self.claude:
            return [('claude', 'pro', 'claude:pro', m['name'], lambda: self.claude.call(jc.system, prompt, m['name']))]
        return []

    def run(self, prompt, cls_name=None, no_cache=False):
        cfg = self.cfg
        if cls_name is not None and cls_name not in cfg.classes:
            return Outcome('usage', EXIT_USAGE, message=f'classe sconosciuta "{cls_name}". Classi disponibili: '
                                                        + ', '.join(cfg.classes))
        norm = normalize(prompt)
        est = estimate_tokens(prompt)
        run = Run(self.ledger, self.clock, self.timer, hashlib.sha256(norm.encode()).hexdigest()[:16])
        if cls_name is None:
            biggest = max(c.max_input_tokens for c in cfg.classes.values())
            if est > biggest:   # too long for every class: don't even ask the router
                run.record('budget', error_reason='input_limit', error=f'{est} > {biggest}')
                return Outcome('budget', EXIT_BUDGET, run_id=run.id,
                               message=f'prompt troppo lungo: ~{est} token stimati, limite massimo delle classi {biggest}')
            cls_name = choose_class(cfg, self.ollama, run, prompt)
        jc = cfg.classes[cls_name]
        out = Outcome('', 0, cls=jc.name, run_id=run.id)

        if est > jc.max_input_tokens:
            run.record('budget', cls=jc.name, error_reason='input_limit', error=f'{est} > {jc.max_input_tokens}')
            return self._end(out, 'budget', EXIT_BUDGET,
                             message=f'prompt troppo lungo: ~{est} token stimati, limite della classe {jc.name} {jc.max_input_tokens}')

        key = hashlib.sha256(json.dumps([jc.name, jc.system_version, norm]).encode()).hexdigest()
        if not no_cache:
            hit = self.ledger.cache_get(key, cfg.cache_ttl_s)
            if hit:
                run.record('cached', cls=jc.name, tier=hit['tier'], provider=hit['provider'])
                return self._end(out, 'cached', EXIT_OK, text=hit['output'])

        last_rejected = None   # (tier, why, output)
        for tier in jc.tiers():
            if tier == 'T0':
                res = self._t0(run, jc, prompt)
            else:
                res = self._tier(run, jc, tier, prompt)
            kind = res[0]
            if kind == 'ok':
                _, tier_ok, provider, text = res
                self.ledger.cache_put(key, jc.name, tier_ok, provider, text)
                return self._end(out, 'ok', EXIT_OK, text=text)
            if kind == 'rejected':
                last_rejected = res[1:]
                continue
            if kind in ('stop', 'budget'):
                return self._end(out, 'error' if kind == 'stop' else 'budget',
                                 EXIT_ERROR if kind == 'stop' else EXIT_BUDGET, message=res[1])
            # 'unavailable': next tier
        if last_rejected:
            tier, why, text = last_rejected
            return self._end(out, 'rejected', EXIT_REJECTED,
                             message=f'output rifiutato fino al tier massimo {jc.max_tier} (ultimo {tier}: {why})\n'
                                     f'--- ULTIMO OUTPUT, NON VALIDO ---\n{text}')
        return self._end(out, 'unavailable', EXIT_UNAVAILABLE,
                         message=f'nessun tier disponibile per la classe {jc.name} ({", ".join(jc.tiers())})')

    @staticmethod
    def _end(out, status, code, text='', message=''):
        out.status, out.exit_code, out.text, out.message = status, code, text, message
        return out

    def _accept(self, jc, text):
        ok, output, why = validate(jc, text)
        if ok and jc.compute:
            try:   # the numbers come from the handler, never from the model
                output = t0.COMPUTE[jc.compute](json.loads(output), jc)
            except t0.ComputeError as e:
                return False, text, f'compute {jc.compute}: {e}'
        return ok, output, why

    def _t0(self, run, jc, prompt):
        handler = t0.HANDLERS.get(jc.name)
        produced = handler(prompt, jc) if handler else None
        if produced is None:
            run.record('skipped', cls=jc.name, tier='T0', provider='code', error_reason='no_handler_result')
            return ('unavailable',)
        ok, output, why = self._accept(jc, produced)
        run.record('ok' if ok else 'rejected', cls=jc.name, tier='T0', provider='code',
                   error_reason=None if ok else 'validator', error=None if ok else why)
        return ('ok', 'T0', 'code', output) if ok else ('rejected', 'T0', why, produced)

    def _tier(self, run, jc, tier, prompt):
        cands = self.candidates(tier, jc, prompt)
        if not cands:
            run.record('skipped', cls=jc.name, tier=tier, error_reason='unavailable', error='tier non configurato')
            return ('unavailable',)
        if tier == 'T4':
            used = self.ledger.t4_calls_since(local_midnight(self.clock()))
            if used >= self.cfg.t4_daily_cap:
                run.record('budget', cls=jc.name, tier='T4', provider='claude', error_reason='t4_daily_cap',
                           error=f'{used}/{self.cfg.t4_daily_cap}')
                return ('budget', f'tetto T4 giornaliero raggiunto ({used}/{self.cfg.t4_daily_cap}): Claude non chiamato')
        for provider, account, pool_key, model, call in cands:
            base = dict(cls=jc.name, tier=tier, provider=provider, account=account, model=model)
            if pool_key and self.pool.cooling_until(pool_key):
                run.record('skipped', error_reason='cooldown', **base)
                continue
            retried = False
            while True:
                if tier in CLOUD:
                    # + the CLI's own fixed prompt, invisible in the chars/4 estimate: the configured value,
                    # raised to what recent calls of this tier actually cost if the CLI grew (self-correcting)
                    overhead = max(self.cfg.models[tier].get('overhead_tokens', 0), self.ledger.min_recent_tokens_in(tier))
                    est = estimate_tokens(jc.system, prompt) + overhead
                    if run.cloud_tokens + est > self.cfg.run_token_cap:
                        run.record('budget', error_reason='run_token_cap',
                                   error=f'{run.cloud_tokens} + ~{est} > {self.cfg.run_token_cap}', **base)
                        return ('budget', f'tetto token del run: {run.cloud_tokens} usati + ~{est} stimati '
                                          f'> {self.cfg.run_token_cap} ({tier} non chiamato)')
                start = self.timer()
                try:
                    reply = call()
                except Unavailable as e:
                    run.record('skipped', error_reason='unavailable', error=scrub(e), duration_ms=run.ms(start), **base)
                    break
                except (ProviderError, OSError, ValueError, TypeError, AttributeError, KeyError) as e:
                    c = classify(e, self.clock())
                    tin, tout = getattr(e, 'tokens', (0, 0))
                    if tier in CLOUD:
                        run.cloud_tokens += tin + tout
                    self._observe_quota(pool_key, getattr(e, 'quota', None), c)
                    run.record('error', error_reason=c['reason'], error=scrub(c['message']), tokens_in=tin, tokens_out=tout,
                               duration_ms=run.ms(start), **base)
                    if c['reason'] in ROTATE:
                        if pool_key:
                            ttl = (c['reset_at'] - self.clock()) if c['reset_at'] else None
                            self.pool.penalize(pool_key, ttl)
                        break
                    if c['reason'] in STOP:
                        who = provider + (f' account {account}' if account and provider == 'codex' else '')
                        return ('stop', f'errore {c["reason"]} su {tier} ({who}): {c["message"]}')
                    if c['retryable'] and not retried and tier != 'T4':
                        retried = True
                        continue
                    break
                if tier in CLOUD:
                    run.cloud_tokens += reply.tokens_in + reply.tokens_out
                self._observe_quota(pool_key, reply.quota, None)
                ok, output, why = self._accept(jc, reply.text)
                run.record('ok' if ok else 'rejected', tokens_in=reply.tokens_in, tokens_out=reply.tokens_out,
                           duration_ms=run.ms(start), error_reason=None if ok else 'validator',
                           error=None if ok else why, **base)
                if ok:
                    return ('ok', tier, provider, output)
                return ('rejected', tier, why, reply.text)
            if tier == 'T4':
                break   # a failed T4 attempt is never repeated in the same run
        return ('unavailable',)

    def _observe_quota(self, pool_key, quota, c):
        """Record limits only when a provider stated them; otherwise the quota stays unknown."""
        if not pool_key:
            return
        if quota:
            self.ledger.set_quota(pool_key, quota)
        elif c and c['reason'] in ROTATE and c['reset_at']:
            self.ledger.set_quota(pool_key, {'exhausted': c['reason'] == 'quota_exhausted', 'reset_at': c['reset_at']})
