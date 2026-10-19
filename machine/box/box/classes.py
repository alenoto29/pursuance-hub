"""Config loading (TOML) + job classes + validators.

No model names live in code: every tier and the router point at a model in the config.
A config that is incomplete, lacks `num_ctx` for an Ollama model, or has an over-long system
prompt is refused before any model is called.
"""
import hashlib
import json
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from box import t0

TIERS = ('T0', 'T1', 'T3', 'T4')            # v0: no T2 (no free cloud tier)
TIER_PROVIDERS = {'router': 'ollama', 'T1': 'ollama', 'T3': 'codex', 'T4': 'claude'}
VALIDATORS = ('nonempty', 'maxlen', 'label_in', 'json_keys')
MAX_SYSTEM_WORDS = 120
CLASS_FIELDS = ('description', 'start_tier', 'max_tier', 'validator', 'system', 'max_input_tokens', 'think')


class ConfigError(Exception):
    pass


@dataclass
class JobClass:
    name: str
    description: str
    start_tier: str
    max_tier: str
    validator: str
    system: str
    max_input_tokens: int
    think: bool
    labels: list = field(default_factory=list)
    keys: list = field(default_factory=list)
    max_chars: int = 0
    compute: str = ''

    @property
    def system_version(self):
        return hashlib.sha256(self.system.encode()).hexdigest()[:12]

    @property
    def wants_json(self):
        return self.validator == 'json_keys'

    def tiers(self):
        return TIERS[TIERS.index(self.start_tier):TIERS.index(self.max_tier) + 1]


@dataclass
class Config:
    path: Path
    db: Path
    default_class: str
    run_token_cap: int
    t4_daily_cap: int
    cache_ttl_s: float
    min_confidence: float
    router_prompt_chars: int
    models: dict
    providers: dict
    classes: dict


def _need(d, key, where):
    if key not in d:
        raise ConfigError(f'config: manca "{key}" in {where}')
    return d[key]


def _load_class(name, c):
    for f in CLASS_FIELDS:
        _need(c, f, f'[classes.{name}]')
    jc = JobClass(name=name, description=str(c['description']), start_tier=c['start_tier'], max_tier=c['max_tier'],
                  validator=c['validator'], system=str(c['system']), max_input_tokens=c['max_input_tokens'],
                  think=c['think'], labels=list(c.get('labels', [])), keys=list(c.get('keys', [])),
                  max_chars=c.get('max_chars', 0), compute=c.get('compute', ''))
    where = f'[classes.{name}]'
    for t in (jc.start_tier, jc.max_tier):
        if t not in TIERS:
            raise ConfigError(f'config: tier "{t}" non valido in {where} (ammessi: {", ".join(TIERS)})')
    if TIERS.index(jc.start_tier) > TIERS.index(jc.max_tier):
        raise ConfigError(f'config: start_tier oltre max_tier in {where}')
    if not isinstance(jc.think, bool):
        raise ConfigError(f'config: "think" deve essere true/false in {where}')
    if not isinstance(jc.max_input_tokens, int) or jc.max_input_tokens <= 0:
        raise ConfigError(f'config: max_input_tokens non valido in {where}')
    words = len(jc.system.split())
    if not words or words > MAX_SYSTEM_WORDS:
        raise ConfigError(f'config: system prompt di {words} parole in {where} (limite {MAX_SYSTEM_WORDS})')
    if jc.validator not in VALIDATORS:
        raise ConfigError(f'config: validatore "{jc.validator}" sconosciuto in {where} (ammessi: {", ".join(VALIDATORS)})')
    if jc.validator == 'label_in' and not jc.labels:
        raise ConfigError(f'config: label_in senza "labels" in {where}')
    if jc.validator == 'maxlen' and (not isinstance(jc.max_chars, int) or jc.max_chars <= 0):
        raise ConfigError(f'config: maxlen senza "max_chars" in {where}')
    if jc.compute:
        if jc.compute not in t0.COMPUTE:
            raise ConfigError(f'config: compute "{jc.compute}" sconosciuto in {where}')
        if jc.validator != 'json_keys' or not jc.keys:
            raise ConfigError(f'config: compute richiede validator json_keys con "keys" in {where}')
    return jc


def load(path):
    path = Path(path)
    try:
        raw = tomllib.loads(path.read_text())
    except FileNotFoundError:
        raise ConfigError(f'config non trovata: {path}')
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f'config non valida ({path}): {e}')
    box = raw.get('box', {})
    models = _need(raw, 'models', 'config')
    for tier, m in models.items():
        where = f'[models.{tier}]'
        if tier not in TIER_PROVIDERS:
            raise ConfigError(f'config: tier "{tier}" sconosciuto in [models] (ammessi: {", ".join(TIER_PROVIDERS)})')
        if _need(m, 'provider', where) != TIER_PROVIDERS[tier]:
            raise ConfigError(f'config: {where} deve usare provider "{TIER_PROVIDERS[tier]}"')
        _need(m, 'name', where)
        ov = m.get('overhead_tokens', 0)
        if not isinstance(ov, int) or isinstance(ov, bool) or ov < 0:
            raise ConfigError(f'config: overhead_tokens deve essere un intero >= 0 in {where}')
        if m['provider'] == 'ollama':
            if not m['name']:
                raise ConfigError(f'config: nome modello vuoto in {where}')
            n = m.get('num_ctx')
            if not isinstance(n, int) or n <= 0:
                raise ConfigError(f'config: num_ctx obbligatorio (intero > 0) per il modello Ollama in {where}')
    labels = []
    for a in raw.get('providers', {}).get('codex', {}).get('accounts', []):
        if not (isinstance(a, dict) and isinstance(a.get('label'), str) and a['label']
                and isinstance(a.get('home'), str) and a['home']):
            raise ConfigError('config: ogni [[providers.codex.accounts]] vuole "label" e "home" non vuoti')
        labels.append(a['label'])
    if len(set(labels)) != len(labels):
        raise ConfigError('config: etichette duplicate in [[providers.codex.accounts]]')
    classes = {n: _load_class(n, c) for n, c in _need(raw, 'classes', 'config').items()}
    if not classes:
        raise ConfigError('config: nessuna classe definita')
    t1_ctx = models.get('T1', {}).get('num_ctx')
    for jc in classes.values():
        if 'T1' in jc.tiers() and t1_ctx and jc.max_input_tokens > t1_ctx:
            raise ConfigError(f'config: max_input_tokens {jc.max_input_tokens} di "{jc.name}" supera num_ctx {t1_ctx} di T1')
    default = box.get('default_class', 'summarize')
    if default not in classes:
        raise ConfigError(f'config: default_class "{default}" non è tra le classi')
    router = raw.get('router', {})
    return Config(
        path=path,
        db=(path.parent / box.get('db', '../data/machine.sqlite')).resolve(),
        default_class=default,
        run_token_cap=int(box.get('run_token_cap', 40000)),
        t4_daily_cap=int(box.get('t4_daily_cap', 10)),
        cache_ttl_s=float(box.get('cache_ttl_days', 7)) * 86400,
        min_confidence=float(router.get('min_confidence', 0.5)),
        router_prompt_chars=int(router.get('prompt_chars', 500)),
        models=models,
        providers=raw.get('providers', {}),
        classes=classes,
    )


# ---- validators: (ok, normalized output, why) ----

def validate(jc, text):
    t = (text or '').strip()
    if not t:
        return False, t, 'output vuoto'
    if jc.validator == 'nonempty':
        return True, t, ''
    if jc.validator == 'maxlen':
        return (True, t, '') if len(t) <= jc.max_chars else (False, t, f'output di {len(t)} caratteri, limite {jc.max_chars}')
    if jc.validator == 'label_in':
        norm = t.strip(' \t\n"\'`.:;!').lower()
        for lab in jc.labels:
            if norm == str(lab).lower():
                return True, str(lab), ''
        return False, t, f'etichetta fuori lista ({", ".join(map(str, jc.labels))})'
    if jc.validator == 'json_keys':
        obj = t0.parse_json_object(t)
        if obj is None:
            return False, t, 'nessun oggetto JSON valido'
        missing = [k for k in jc.keys if k not in obj]
        if missing:
            return False, t, 'JSON senza chiavi: ' + ', '.join(missing)
        return True, json.dumps(obj, ensure_ascii=False), ''
    return False, t, f'validatore sconosciuto {jc.validator}'
