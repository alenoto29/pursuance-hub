"""`box run | stats | doctor`.

Config: --config, else $BOX_CONFIG, else machine/box/config.toml, else config.example.toml.
DB: $BOX_DB overrides the config (used by tests).
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from box import classes
from box.ledger import Ledger
from box.providers.claude_cli import Claude
from box.providers.codex_exec import Codex, subprocess_runner
from box.providers.ollama import Ollama
from box.router import EXIT_USAGE, Box, local_midnight

BOX_DIR = Path(__file__).resolve().parents[1]
KEYCHAIN_NOTE = ('nota: lanciata dalla sandbox di Claude Code la CLI può non vedere il portachiavi macOS '
                 'e risultare non loggata; ricontrolla da un terminale normale')


def config_path(arg):
    if arg:
        return Path(arg), False
    if os.environ.get('BOX_CONFIG'):
        return Path(os.environ['BOX_CONFIG']), False
    real = BOX_DIR / 'config.toml'
    return (real, False) if real.exists() else (BOX_DIR / 'config.example.toml', True)


def build_providers(cfg):
    p = cfg.providers
    o, c, a = p.get('ollama', {}), p.get('codex', {}), p.get('claude', {})
    return dict(
        ollama=Ollama(o.get('url', 'http://127.0.0.1:11434'), o.get('timeout_s', 180), o.get('timeout_think_s', 300)),
        codex=Codex(c.get('bin', 'codex'), c.get('timeout_s', 300)),
        claude=Claude(a.get('bin', 'claude'), a.get('timeout_s', 300)),
    )


def open_ledger(cfg):
    return Ledger(Path(os.environ.get('BOX_DB') or cfg.db), time.time)


def cmd_run(cfg, args):
    prompt = ' '.join(args.prompt).strip()
    if not prompt or prompt == '-':
        prompt = '' if sys.stdin.isatty() else sys.stdin.read().strip()
    if not prompt:
        print('box run: prompt vuoto (passalo come argomento o su stdin)', file=sys.stderr)
        return EXIT_USAGE
    ledger = open_ledger(cfg)
    try:
        out = Box(cfg, ledger, **build_providers(cfg)).run(prompt, args.cls, no_cache=args.no_cache)
    finally:
        ledger.close()
    if out.text:
        print(out.text)
    if out.message:
        print(f'box [{out.status}] {out.message}', file=sys.stderr)
    return out.exit_code


def accounts(cfg):
    keys = []
    if cfg.models.get('T3'):
        keys += ['codex:' + a['label'] for a in cfg.providers.get('codex', {}).get('accounts', [])]
    if cfg.models.get('T4'):
        keys.append('claude:pro')
    return keys


def hhmm(ts):
    return datetime.fromtimestamp(ts).strftime('%d/%m %H:%M')


def describe_quota(q):
    if not q:
        return 'ignota'
    data, parts = q['quota'], []
    for win in ('primary', 'secondary'):
        w = data.get(win)
        if isinstance(w, dict) and 'used_percent' in w:
            reset = f', reset {hhmm(w["resets_at"])}' if isinstance(w.get('resets_at'), (int, float)) else ''
            parts.append(f'{win} {w["used_percent"]:.0f}% usata (finestra {w.get("window_minutes", "?")} min{reset})')
    for win, w in (data.get('unifiedWindows') or {}).items():   # Claude rate_limit_event
        if isinstance(w, dict) and isinstance(w.get('utilization'), (int, float)):
            reset = f', reset {hhmm(w["resetsAt"])}' if isinstance(w.get('resetsAt'), (int, float)) else ''
            parts.append(f'{win} {w["utilization"] * 100:.0f}% usata{reset}')
    if parts and data.get('status') and data['status'] != 'allowed':
        parts.insert(0, f'stato {data["status"]}')
    if not parts and 'reset_at' in data:
        parts.append(('esaurita' if data.get('exhausted') else 'limite') + f', reset {hhmm(data["reset_at"])}')
    if not parts:
        parts.append(json.dumps(data, sort_keys=True)[:120])
    return '; '.join(parts) + f' (osservata {hhmm(q["observed_at"])})'


def cmd_stats(cfg, args):
    ledger = open_ledger(cfg)
    now = time.time()
    try:
        for title, since in (('oggi', local_midnight(now)), ('ultimi 7 giorni', now - 7 * 86400)):
            print(f'Token per tier/account · {title}')
            rows = ledger.usage_since(since)
            if not rows:
                print('  (nessuna chiamata)')
            for tier, provider, account, calls, tin, tout in rows:
                who = f'{provider}' + (f':{account}' if account else '')
                print(f'  {tier:<7}{who:<14}{calls:>4} chiamate  in {tin or 0:>8}  out {tout or 0:>7}')
        print(f'Chiamate T4 oggi: {ledger.t4_calls_since(local_midnight(now))}/{cfg.t4_daily_cap}')
        cooling = {k: u for k, u in ledger.get_cooldowns().items() if u > now}
        print('Cooldown: ' + (', '.join(f'{k} fino alle {hhmm(u)}' for k, u in sorted(cooling.items())) or 'nessuno'))
        print('Quota osservata:')
        for k in accounts(cfg):
            print(f'  {k:<12}{describe_quota(ledger.get_quota(k))}')
    finally:
        ledger.close()
    return 0


def first_line(s):
    return s.splitlines()[0] if s and s.splitlines() else '?'


def _cli(runner, args, env=None):
    try:
        rc, out, err = runner(args, None, env or dict(os.environ), str(Path.home()), 20)
        return rc, (out or err or '').strip()
    except FileNotFoundError:
        return 127, 'non installata'
    except Exception as e:  # doctor never crashes: it reports
        return 1, str(e)


def cmd_doctor(cfg, args, runner=subprocess_runner, ollama=None):
    """Versions and login state, without any inference."""
    print(f'config: {cfg.path}')
    print(f'db:     {os.environ.get("BOX_DB") or cfg.db}')
    ollama = ollama or build_providers(cfg)['ollama']
    try:
        installed = ollama.installed()
        print(f'ollama: {ollama.version()} ({ollama.url})')
        for tier in ('router', 'T1'):
            m = cfg.models.get(tier)
            if m:
                for name in [m['name']] + ([m['fallback']] if m.get('fallback') else []):
                    print(f'  {tier:<7}{name:<24}{"installato" if name in installed else "NON installato"}'
                          f'  num_ctx {m["num_ctx"]}')
    except Exception as e:
        print(f'ollama: non raggiungibile ({e})')
    codex_cfg = cfg.providers.get('codex', {})
    cbin = codex_cfg.get('bin', 'codex')
    print(f'codex:  {first_line(_cli(runner, [cbin, "--version"])[1])}')
    for a in codex_cfg.get('accounts', []):
        home = Path(os.path.expanduser(a['home']))
        if not home.is_dir():
            print(f'  account {a["label"]}: home non trovata ({a["home"]})')
            continue
        env = dict(os.environ, CODEX_HOME=str(home))
        env.pop('OPENAI_API_KEY', None)
        rc, out = _cli(runner, [cbin, 'login', 'status'], env)
        print(f'  account {a["label"]}: {first_line(out)}')
    abin = cfg.providers.get('claude', {}).get('bin', 'claude')
    print(f'claude: {first_line(_cli(runner, [abin, "--version"])[1])}')
    rc, out = _cli(runner, [abin, 'auth', 'status'])
    try:
        st = json.loads(out)
        print(f'  login: {"sì" if st.get("loggedIn") else "NO"} · {st.get("authMethod")} · {st.get("subscriptionType")}')
    except ValueError:
        print(f'  login: {first_line(out)}')
    print(KEYCHAIN_NOTE)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='box', description='La scatola: dispatcher locale dei modelli.')
    ap.add_argument('--config', help='percorso del config TOML')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='esegue un job')
    r.add_argument('--class', dest='cls', help='classe del job (senza: la sceglie il router locale)')
    r.add_argument('--no-cache', action='store_true', help='ignora la cache')
    r.add_argument('prompt', nargs='*', help='prompt (oppure stdin)')
    sub.add_parser('stats', help='consumo, cooldown e quota osservata')
    sub.add_parser('doctor', help='versioni e login, senza inferenza')
    args = ap.parse_args(argv)
    path, is_example = config_path(args.config)
    try:
        cfg = classes.load(path)
    except classes.ConfigError as e:
        print(f'box: {e}', file=sys.stderr)
        return EXIT_USAGE
    if is_example:
        print(f'box: config.toml assente, uso {path.name}', file=sys.stderr)
    return {'run': cmd_run, 'stats': cmd_stats, 'doctor': cmd_doctor}[args.cmd](cfg, args)
