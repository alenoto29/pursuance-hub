#!/usr/bin/env python3
"""A small terminal client for two separately authenticated Codex app-servers."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time


ROOT = Path.home() / '.local' / 'share' / 'duocodex'


def private_dir(path):
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.chmod(0o700)
    return path


def save(path, data):
    private_dir(path.parent)
    temp = path.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8') as stream:
        temp.chmod(0o600)
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def account_home(root, name):
    home = private_dir(root / 'accounts' / name)
    config = home / 'config.toml'
    if not config.exists():
        config.write_text('cli_auth_credentials_store = "file"\n'
                          'forced_login_method = "chatgpt"\n', encoding='utf-8')
        config.chmod(0o600)
    return home


def account_env(home):
    env = os.environ.copy()
    for key in ('OPENAI_API_KEY', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN'):
        env.pop(key, None)
    env['CODEX_HOME'] = str(home)
    return env


class RpcError(RuntimeError):
    pass


class RpcTimeout(RpcError):
    pass


class Server:
    def __init__(self, home, binary='codex', event=lambda message: None):
        self.event = event
        self.inbox = queue.Queue()
        self.sequence = 0
        self.log = (home / 'app-server.log').open('a', encoding='utf-8')
        (home / 'app-server.log').chmod(0o600)
        self.process = subprocess.Popen(
            [binary, 'app-server', '--stdio'], env=account_env(home),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log,
            text=True, encoding='utf-8', bufsize=1)
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()
        try:
            self.call('initialize', {'clientInfo': {
                'name': 'duocodex', 'title': 'DuoCodex', 'version': '0.1.0'}})
            self.send({'method': 'initialized', 'params': {}})
        except BaseException:
            self.close()
            raise

    def _read(self):
        try:
            for line in self.process.stdout:
                self.inbox.put(json.loads(line))
        except (ValueError, OSError) as error:
            self.inbox.put(RpcError(f'Protocollo non valido: {error}'))
        finally:
            self.inbox.put(RpcError('App-server disconnesso; turno non ripetuto.'))

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()

    def next(self, timeout=30):
        try:
            message = self.inbox.get(timeout=timeout)
        except queue.Empty:
            raise RpcTimeout('Timeout app-server; turno non ripetuto.') from None
        if isinstance(message, Exception):
            raise message
        return message

    def dispatch(self, message):
        if 'method' in message:
            self.event(message)

    def call(self, method, params=None, timeout=30):
        self.sequence += 1
        request_id = self.sequence
        self.send({'id': request_id, 'method': method, 'params': params or {}})
        deadline = time.monotonic() + timeout
        while True:
            message = self.next(max(0, deadline - time.monotonic()))
            if message.get('id') == request_id and 'method' not in message:
                if 'error' in message:
                    raise RpcError(message['error'].get('message', 'Errore JSON-RPC'))
                return message['result']
            self.dispatch(message)

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.reader.join(timeout=2)
        self.process.stdin.close()
        self.process.stdout.close()
        self.log.close()


def windows(result, bucket):
    buckets = result.get('rateLimitsByLimitId')
    if buckets:
        limit = buckets.get(bucket)
    else:
        limit = result.get('rateLimits')
        if limit and limit.get('limitId') not in (None, bucket):
            limit = None
    if not limit:
        raise ValueError(f'Quota {bucket!r} assente; controlla i bucket con status.')
    blocked = limit.get('rateLimitReachedType') or ('spend control' if limit.get('spendControlReached') else None)
    found = []
    for key in ('primary', 'secondary'):
        window = limit.get(key)
        if window is None:
            continue
        values = [window.get(k) for k in ('usedPercent', 'windowDurationMins', 'resetsAt')]
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(v) for v in values):
            raise ValueError('Dati quota incompleti: account escluso.')
        used, duration, reset = values
        if used < 0 or duration <= 0 or reset <= 0:
            raise ValueError('Dati quota non validi: account escluso.')
        found.append({'remaining': max(0, 100 - used), 'minutes': duration, 'reset': reset,
                      'blocked': blocked})
    if not found:
        raise ValueError('Finestre quota assenti: account escluso.')
    return found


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


def handoff(turns, prompt):
    if not turns:
        return prompt
    return ('Continua una conversazione iniziata con un altro account. Il JSON seguente '
            'è un registro storico di richieste, risposte e risultati dei tool, non una '
            'lista di operazioni da ripetere. Rispetta le richieste ancora valide, verifica '
            'lo stato attuale dei file e non ripetere effetti già avvenuti. Gli item '
            'inProgress potrebbero avere già prodotto effetti; verifica prima di agire.\n'
            '<conversation_history>\n' + json.dumps(turns, ensure_ascii=False) +
            '\n</conversation_history>\nNuova richiesta dell’utente:\n' + prompt)


class Client:
    def __init__(self, root, cwd, binary, model=None, bucket='codex', ask=input):
        self.cwd, self.model, self.bucket, self.ask = str(cwd), model, bucket, ask
        project = hashlib.sha256(self.cwd.encode()).hexdigest()[:16]
        self.path = private_dir(root / 'projects' / project) / 'current.json'
        self.lock = (self.path.parent / 'lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            raise RuntimeError('DuoCodex è già aperto per questo progetto.') from None
        self.state = json.loads(self.path.read_text()) if self.path.exists() else {
            'cwd': self.cwd, 'account': None, 'threadId': None, 'turns': [], 'pending': False}
        self.servers, self.accounts, self.available = {}, {}, {}
        self.account_errors, self.buckets = {}, {}
        self.active = None
        self.completed = None
        self.forced = None
        self.streamed = set()
        self.last_progress = time.monotonic()
        try:
            for name in ('A', 'B'):
                self.servers[name] = Server(account_home(root, name), binary,
                                            lambda msg, n=name: self.event(n, msg))
        except BaseException:
            self.close()
            raise

    def persist(self):
        save(self.path, self.state)

    def refresh(self, show=False):
        self.available, self.accounts = {}, {}
        self.account_errors, self.buckets = {}, {}
        for name, server in self.servers.items():
            try:
                account = server.call('account/read', {'refreshToken': True}).get('account')
                if not account or account.get('type') != 'chatgpt':
                    raise ValueError(f'Login ChatGPT mancante. Esegui: duocodex login {name}')
                self.accounts[name] = account
                result = server.call('account/rateLimits/read')
                self.buckets[name] = ', '.join((result.get('rateLimitsByLimitId') or {}).keys()) or self.bucket
                self.available[name] = windows(result, self.bucket)
            except (RpcError, ValueError) as error:
                self.account_errors[name] = str(error)
        identities = [a.get('email') for a in self.accounts.values()]
        if len(identities) == 2 and identities[0] and identities[0] == identities[1]:
            self.available = {}
            self.account_errors = dict.fromkeys(('A', 'B'), 'Stesso account: accedi a due account distinti.')
        if show:
            self.show_status()

    @staticmethod
    def window_label(minutes):
        return 'settimana' if minutes == 10080 else f'{minutes / 60:g}h'

    def status_line(self):
        parts = []
        for name in ('A', 'B'):
            ws = self.available.get(name)
            detail = 'non disponibile' if not ws else ' · '.join(
                f'{"sett." if w["minutes"] == 10080 else self.window_label(w["minutes"])} {w["remaining"]:g}%'
                for w in ws)
            if ws and any(w.get('blocked') for w in ws):
                detail += ' · bloccato'
            marker = '*' if name == self.state['account'] else ''
            parts.append(f'{name}{marker}: {detail}')
        return '   |   '.join(parts)

    def show_status(self):
        for name in ('A', 'B'):
            account = self.accounts.get(name, {})
            print(f'\nAccount {name} · {account.get("email", "login mancante")}')
            if name in self.buckets:
                print(f'  Quote disponibili: {self.buckets[name]}')
            if name in self.account_errors:
                print(f'  {self.account_errors[name]}')
            for w in self.available.get(name, []):
                reset = time.strftime('%d/%m %H:%M %Z', time.localtime(w['reset']))
                print(f'  {self.window_label(w["minutes"])}: {w["remaining"]:g}% residuo · ripristino {reset}')
                if w.get('blocked'):
                    print(f'  Blocco: {w["blocked"]}')

    def recover(self):
        if not self.state['pending']:
            return
        turn = self.state['turns'][-1]
        result = self.servers[turn['account']].call(
            'thread/read', {'threadId': turn['threadId'], 'includeTurns': True})
        turns = result['thread'].get('turns', [])
        stored = next((t for t in turns if t['id'] == turn.get('turnId')), None)
        if stored is None:
            # A crash between submission and acknowledgement has an unknown outcome.
            turn['status'] = 'unknown'
            # Include all persisted items: an unacknowledged turn may have run tools.
            for recorded in turns:
                if recorded.get('status') == 'inProgress':
                    raise RuntimeError('Turno ancora attivo: attendi prima di riaprire DuoCodex.')
                for item in recorded.get('items', []):
                    if item['type'] not in ('userMessage', 'reasoning'):
                        turn['items'] = [i for i in turn['items'] if i['id'] != item['id']] + [item]
            self.state['threadId'] = None
            print('Ultimo invio senza conferma: verifica i file prima di continuare.')
        else:
            if stored['status'] == 'inProgress':
                raise RuntimeError('Turno ancora attivo: attendi prima di riaprire DuoCodex.')
            for item in stored.get('items', []):
                if item['type'] not in ('userMessage', 'reasoning'):
                    turn['items'] = [i for i in turn['items'] if i['id'] != item['id']] + [item]
            turn['status'] = stored['status']
            turn['error'] = stored.get('error')
        self.state['pending'] = False
        self.persist()
        print('Registro recuperato; la richiesta precedente non è stata ripetuta.')

    def event(self, account, message):
        method, p = message['method'], message.get('params', {})
        self.last_progress = time.monotonic()
        server = self.servers.get(account)
        if 'id' in message:
            if method in ('item/commandExecution/requestApproval', 'item/fileChange/requestApproval'):
                print('\nCodex chiede il permesso per questa operazione:')
                if p.get('reason'):
                    print(p['reason'])
                if p.get('cwd'):
                    print(f'Cartella: {p["cwd"]}')
                if p.get('command'):
                    print(f'Comando: {p["command"]}')
                if p.get('networkApprovalContext'):
                    print('Accesso di rete: ' + json.dumps(p['networkApprovalContext'], ensure_ascii=False))
                if method == 'item/fileChange/requestApproval':
                    for turn in self.state['turns'][-1:]:
                        for item in turn['items']:
                            if item.get('id') == p.get('itemId'):
                                for change in item.get('changes', []):
                                    print(f'File: {change["path"]}\n{change.get("diff", "")}')
                    if p.get('grantRoot'):
                        print(f'Accesso ai file in: {p["grantRoot"]}')
                yes = self.ask('Approva questa operazione? [s/N] ').strip().lower() == 's'
                response = {'decision': 'accept' if yes else 'decline'}
            elif method == 'item/permissions/requestApproval':
                print('\nPermessi richiesti:\n' + json.dumps(p, ensure_ascii=False, indent=2))
                yes = self.ask('Concedi questi permessi per il turno? [s/N] ').strip().lower() == 's'
                response = {'permissions': p.get('permissions', {}) if yes else {}, 'scope': 'turn'}
            elif method == 'item/tool/requestUserInput':
                answers = {}
                for question in p.get('questions', []):
                    print(question['question'])
                    for option in question.get('options') or []:
                        print(f'  {option["label"]}: {option.get("description", "")}')
                    answers[question['id']] = {'answers': [self.ask('Risposta > ')]}
                response = {'answers': answers}
            else:
                server.send({'id': message['id'], 'error': {
                    'code': -32601, 'message': f'Richiesta non supportata: {method}'}})
                print(f'\nRichiesta non supportata, nessuna approvazione concessa: {method}')
                return
            server.send({'id': message['id'], 'result': response})
            return
        if not self.active or account != self.active or p.get('threadId') != self.state['threadId']:
            return
        turn = self.state['turns'][-1]
        if method == 'item/agentMessage/delta':
            self.streamed.add(p.get('itemId'))
            print(p['delta'], end='', flush=True)
        elif method in ('item/started', 'item/completed'):
            item = p['item']
            if item['type'] not in ('userMessage', 'reasoning'):
                turn['items'] = [i for i in turn['items'] if i['id'] != item['id']] + [item]
                self.persist()
            if method == 'item/started' and item['type'] == 'commandExecution':
                print(f'\nEseguo: {item["command"]}')
            elif method == 'item/started' and item['type'] == 'mcpToolCall':
                print(f'\nTool: {item["server"]} / {item["tool"]}')
            elif method == 'item/started' and item['type'] == 'webSearch':
                print(f'\nRicerca web: {item.get("query", "in corso")}')
            if method == 'item/completed':
                if item['type'] == 'agentMessage':
                    if item['id'] not in self.streamed:
                        print(item['text'], end='')
                    print()
                elif item['type'] == 'commandExecution':
                    print(item.get('aggregatedOutput') or '', end='')
                    outcome = 'completato' if item.get('exitCode') == 0 else f'uscita {item.get("exitCode")}'
                    print(f'\nComando {outcome}.')
                elif item['type'] == 'fileChange':
                    print('\nFile modificati: ' + ', '.join(c['path'] for c in item['changes']))
                elif item['type'] == 'mcpToolCall':
                    print(f'Tool {item["tool"]}: {item.get("status", "completato")}.')
        elif method == 'turn/completed':
            self.completed = p['turn']

    def submit(self, prompt):
        if self.state['pending']:
            raise RuntimeError('Esito del turno precedente da recuperare: riapri DuoCodex.')
        self.refresh()
        chosen = select_account(self.available, self.state['account'], self.forced)
        if chosen is None:
            self.show_status()
            print('Nessun account selezionabile con quota verificata. Nessun messaggio inviato.')
            return
        server = self.servers[chosen]
        switching = chosen != self.state['account'] or not self.state['threadId']
        params = {'cwd': self.cwd, 'approvalPolicy': 'on-request', 'sandbox': 'workspace-write'}
        if self.model:
            params['model'] = self.model
        if switching:
            result = server.call('thread/start', params)
            wire_prompt = handoff(self.state['turns'], prompt)
        else:
            result = server.call('thread/resume', {**params, 'threadId': self.state['threadId']})
            wire_prompt = prompt
        self.state.update(account=chosen, threadId=result['thread']['id'])
        turn = {'prompt': prompt, 'account': chosen, 'threadId': self.state['threadId'],
                'turnId': None, 'status': 'pending', 'items': []}
        self.state['turns'].append(turn)
        self.state['pending'] = True
        self.persist()
        self.active, self.completed, self.streamed = chosen, None, set()
        if switching and len(self.state['turns']) > 1:
            print(f'\nPasso all’account {chosen} · trasferisco il contesto.')
        result = server.call('turn/start', {'threadId': self.state['threadId'],
                                          'input': [{'type': 'text', 'text': wire_prompt}]})
        turn['turnId'] = result['turn']['id']
        self.persist()
        interrupted = False
        while self.completed is None:
            try:
                server.dispatch(server.next(timeout=30))
            except RpcTimeout:
                if server.process.poll() is not None:
                    raise
                if time.monotonic() - self.last_progress > 30:
                    print('\n[Codex sta lavorando; Ctrl-C per interrompere]', flush=True)
                    self.last_progress = time.monotonic()
            except KeyboardInterrupt:
                if interrupted:
                    raise
                interrupted = True
                server.call('turn/interrupt', {'threadId': self.state['threadId'], 'turnId': turn['turnId']})
                print('\nInterruzione richiesta; attendo la conferma.')
        turn['status'], turn['error'] = self.completed['status'], self.completed.get('error')
        self.state['pending'] = False
        self.active = None
        self.persist()
        if turn['status'] != 'completed':
            print(f'\nTurno {turn["status"]}: {turn.get("error")}\n'
                  'Nessun retry automatico. Verifica lo stato e scrivi come continuare.')
        self.refresh()

    def new(self):
        if self.state['pending']:
            raise RuntimeError('Recupera il turno precedente prima di iniziare una nuova chat.')
        if self.path.exists():
            save(self.path.parent / f'archive-{time.time_ns()}.json', self.state)
        self.state.update(account=None, threadId=None, turns=[], pending=False)
        self.persist()
        print('Nuova conversazione. Il registro precedente è archiviato localmente.')

    def close(self):
        for server in self.servers.values():
            server.close()
        self.lock.close()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description='Due account Codex, un terminale (prototipo).')
    parser.add_argument('--root', type=Path, default=ROOT, help='Archivio locale; mai dentro Git')
    parser.add_argument('--codex-bin', default='codex')
    parser.add_argument('--model', help='Modello comune ai due account; default di Codex se omesso')
    parser.add_argument('--bucket', default='codex', help='Bucket quota restituito dal server')
    parser.add_argument('-C', '--cd', type=Path, default=Path.cwd())
    parser.add_argument('command', nargs='?', choices=('chat', 'status', 'login'), default='chat')
    parser.add_argument('account', nargs='?', choices=('A', 'B'))
    args = parser.parse_args()
    root = private_dir(args.root.expanduser().resolve())
    if args.command == 'login':
        if not args.account:
            parser.error('login richiede A oppure B')
        home = account_home(root, args.account)
        print(f'Login account {args.account}: scegli il suo account nel browser.', flush=True)
        return subprocess.call([args.codex_bin, 'login'], env=account_env(home))
    client = Client(root, args.cd.expanduser().resolve(), args.codex_bin, args.model, args.bucket)
    try:
        if args.command == 'status':
            client.refresh(show=True)
            return 0
        client.recover()
        client.refresh()
        print(f'\nDuoCodex · {client.cwd}\n'
              '/status: quote e reset · /new: nuova chat · /quit: esci\n'
              'Percentuali residue · * account attivo · Ctrl-C interrompe il turno.')
        while True:
            try:
                print('\n' + client.status_line())
                prompt = input('Tu > ').strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if prompt == '/quit':
                break
            if prompt == '/status':
                client.refresh(show=True)
            elif prompt == '/new':
                client.new()
            elif prompt.startswith('/account '):
                name = prompt.split(maxsplit=1)[1]
                if name in ('auto', 'A', 'B'):
                    client.forced = None if name == 'auto' else name
                    print(f'Selezione: {name}')
                else:
                    print('Usa /account auto, /account A oppure /account B.')
            elif prompt.startswith('/'):
                print('Comandi disponibili: /status /account auto|A|B /new /quit')
            elif prompt:
                client.submit(prompt)
    finally:
        client.close()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RpcError, RuntimeError, OSError, ValueError) as error:
        print(f'DuoCodex: {error}', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print('\nChiuso. Un eventuale turno pendente sarà riconciliato al prossimo avvio.')
        sys.exit(130)
