"""Local router: prompt -> job class (never a tier or a provider: those follow from the class).

1. decision model via /v1/systemone (choice + confidence);
2. confidence under `router.min_confidence` -> ask the T1 model the same question (think off);
3. answer outside the list, or router unavailable -> `default_class` from the config.
Every call is a ledger attempt with tier `router` (local: outside the token cap).
"""
from box.errorclass import ProviderError, classify
from box.providers import Unavailable

QUESTION = 'job_class'
INSTRUCTIONS = 'Which job class best fits this request? Pick exactly one of the listed classes.'


def _t1_system(cfg):
    lines = '\n'.join(f'- {n}: {c.description}' for n, c in cfg.classes.items())
    return f'{INSTRUCTIONS}\nClasses:\n{lines}\nReply with the class name only.'


def _match(cfg, answer):
    a = (answer or '').strip().strip('`"\'.:').lower()
    a = a.split()[0] if a.split() else ''
    return a if a in cfg.classes else None


def choose_class(cfg, ollama, run, prompt):
    state = prompt[:cfg.router_prompt_chars]
    router = cfg.models.get('router')
    default = cfg.default_class
    if not router or ollama is None:
        run.record('skipped', tier='router', cls=default, error_reason='unavailable', error='router non configurato')
        return default
    t = run.timer()
    try:
        choice, conf, tin = ollama.decide(router['name'], router['num_ctx'], state, QUESTION,
                                          {n: c.description for n, c in cfg.classes.items()}, INSTRUCTIONS)
    except Unavailable as e:
        run.record('skipped', tier='router', provider='ollama', model=router['name'], cls=default,
                   error_reason='unavailable', error=str(e))
        return default
    except ProviderError as e:
        c = classify(e, run.clock())
        run.record('error', tier='router', provider='ollama', model=router['name'], cls=default,
                   error_reason=c['reason'], error=c['message'], duration_ms=run.ms(t))
        return default
    if choice not in cfg.classes:
        run.record('rejected', tier='router', provider='ollama', model=router['name'], cls=default, tokens_in=tin,
                   duration_ms=run.ms(t), error_reason='invalid_choice', error=f'classe fuori lista: {choice!r}')
        return default
    if conf >= cfg.min_confidence:
        run.record('ok', tier='router', provider='ollama', model=router['name'], cls=choice, tokens_in=tin,
                   duration_ms=run.ms(t))
        return choice
    run.record('rejected', tier='router', provider='ollama', model=router['name'], cls=choice, tokens_in=tin,
               duration_ms=run.ms(t), error_reason='low_confidence',
               error=f'confidence {conf:.2f} < {cfg.min_confidence:.2f}')
    t1 = cfg.models.get('T1')
    if t1:
        t = run.timer()
        try:
            r = ollama.chat(t1['name'], t1['num_ctx'], _t1_system(cfg), state, think=False)
        except (Unavailable, ProviderError) as e:
            run.record('error', tier='router', provider='ollama', model=t1['name'], cls=default,
                       error_reason='unavailable' if isinstance(e, Unavailable) else classify(e)['reason'],
                       error=str(e), duration_ms=run.ms(t))
            return default
        picked = _match(cfg, r.text)
        run.record('ok' if picked else 'rejected', tier='router', provider='ollama', model=t1['name'],
                   cls=picked or default, tokens_in=r.tokens_in, tokens_out=r.tokens_out, duration_ms=run.ms(t),
                   error_reason=None if picked else 'invalid_choice',
                   error=None if picked else 'risposta T1 fuori lista')
        return picked or default
    return default
