"""Single local credential writer boundary, using opaque bytes and private atomic files."""
import datetime
import fcntl
import json
import os
from pathlib import Path
import tempfile
from contextlib import contextmanager


def managed_credentials(path):
    try:
        raw = path.read_bytes()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get('auth_mode') not in (None, 'chatgpt'):
            raise ValueError
        tokens = data.get('tokens')
        if not isinstance(tokens, dict) or any(not isinstance(tokens.get(k), str) or not tokens[k]
                                               for k in ('account_id', 'access_token')):
            raise ValueError
        return raw, tokens['account_id'], data.get('last_refresh')
    except (OSError, ValueError, TypeError):
        raise RuntimeError('Credenziali ChatGPT gestite mancanti o non valide; ripeti il login.') from None


@contextmanager
def credential_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (path.parent / '.credential-writer.lock').open('a') as lock:
        os.fchmod(lock.fileno(), 0o600)
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def _replace_auth(path, raw):
    fd, name = tempfile.mkstemp(prefix='.auth-', dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        temp.replace(path)
        parent_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(parent_fd)
        finally:
            os.close(parent_fd)
    finally:
        temp.unlink(missing_ok=True)


def atomic_auth(path, raw):
    with credential_lock(path):
        _replace_auth(path, raw)


def reconcile_auth(source, target, expected_owner):
    """Compare and replace under the target writer lock, after engine shutdown.

    Native upstream writers do not take this lock; the outer lifecycle lock and
    engine shutdown are therefore required. Ambiguous timestamps never choose a
    token based on wall-clock order alone.
    """
    with credential_lock(target):
        raw, owner, version = managed_credentials(source)
        existing, target_owner, target_version = managed_credentials(target)
        if owner != expected_owner or target_owner != expected_owner:
            raise RuntimeError('Credential owner mismatch; recovery required.')
        if raw == existing:
            return False
        source_epoch, target_epoch = refresh_epoch(version), refresh_epoch(target_version)
        if not source_epoch or not target_epoch or source_epoch == target_epoch:
            raise RuntimeError('Ambiguous credential refresh versions; recovery required.')
        if source_epoch > target_epoch:
            _replace_auth(target, raw)
            return True
        return False


def refresh_epoch(value):
    try:
        parsed = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
        return parsed.timestamp() if parsed.tzinfo is not None else 0
    except (ValueError, TypeError, AttributeError):
        return 0
