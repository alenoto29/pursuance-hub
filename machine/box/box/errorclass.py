# Ported from androoAGI/starnet sidecar/providers/errorClass.js and parseReset() of
# sidecar/providers/ratelimits.js (commit d540d50, MIT, (c) 2026 Andrew Sims). See ../NOTICE.
"""Provider error -> reason + the action it implies.

Subset of the original: the reasons the box can meet (no tls_certificate, output_cap,
endpoint_mismatch), the same action table, plus the Codex `usage_limit_reached` and Claude
"hit your limit" patterns. Pure: reads only the error and the `now` it is given.
"""
import re
from datetime import datetime


class ProviderError(Exception):
    """An error raised by an adapter. Carries what the classifier reads."""

    def __init__(self, message, status=None, code=None, body=None, headers=None, local_memory=False):
        super().__init__(message)
        self.message = str(message)
        self.status = status
        self.code = code
        self.body = body
        self.headers = headers or {}
        self.local_memory = local_memory


# reason -> recovery. retryable = worth one more attempt on the SAME provider/account.
REASONS = {
    'auth':                   dict(retryable=False, should_rotate_credential=True,  should_fallback=False),
    'billing':                dict(retryable=False, should_rotate_credential=True,  should_fallback=False),
    'rate_limit':             dict(retryable=True,  should_rotate_credential=True,  should_fallback=False),
    # a SPENT allowance (weekly ChatGPT quota, Claude window): a retry is doomed, rotating may help
    'quota_exhausted':        dict(retryable=False, should_rotate_credential=True,  should_fallback=True),
    'overloaded':             dict(retryable=True,  should_rotate_credential=False, should_fallback=True),
    'server_error':           dict(retryable=True,  should_rotate_credential=False, should_fallback=True),
    'timeout':                dict(retryable=True,  should_rotate_credential=False, should_fallback=False),
    'context_overflow':       dict(retryable=False, should_rotate_credential=False, should_fallback=False),
    'model_not_found':        dict(retryable=False, should_rotate_credential=False, should_fallback=True),
    'content_policy_blocked': dict(retryable=False, should_rotate_credential=False, should_fallback=False),
    'format_error':           dict(retryable=False, should_rotate_credential=False, should_fallback=False),
    'local_error':            dict(retryable=False, should_rotate_credential=False, should_fallback=False),
    'local_memory':           dict(retryable=False, should_rotate_credential=False, should_fallback=True),
    'unknown':                dict(retryable=True,  should_rotate_credential=False, should_fallback=False),
}

OVERFLOW_RE = re.compile(r"context length|maximum context|context window|context size|context limit|too many tokens|reduce the length|prompt is too long|prompt too long|input is too long|input too long|payload too large|exceeds? (?:the )?(?:available |maximum |model'?s? )?context|tokens? > \d+ maximum|maximum.*tokens")
REJECTED_KEY_RE = re.compile(r"incorrect api key|invalid api key|api key (?:is )?(?:invalid|not valid|incorrect)|invalid x-api-key")
NO_CREDIT_RE = re.compile(r"(?:doesn'?t|does not) have any credits|purchase (?:more )?credits|used all (?:of )?(?:its |your )?available credits|(?:reached|exceeded|hit) (?:its |your |the |their )?(?:monthly )?spending limit|insufficient[_ ]?(?:credit|funds|balance)|out of credits?|credit balance is too low")
# + "hit your limit" (Claude subscription window) on top of the original phrasings
QUOTA_EXHAUSTED_RE = re.compile(r"usage[_ ]?limit(?:[_ ]?(?:has|is)(?:[_ ]?been)?)?[_ ]?reached|hit (?:your|the) (?:usage |weekly |monthly |plan |daily )?limit|(?:weekly|monthly|daily) (?:quota|limit)|resets? in \s*\d+\s*(?:day|hour|week)|resets? (?:on|at) \d|quota (?:will )?reset(?:s)? (?:in|on|at)")
SHORT_WINDOW_RE = re.compile(r"per[- ]?(?:minute|second)|quota metric|\brpm\b|\btpm\b|requests per")
TRANSPORT_TEXT_RE = re.compile(r"connection refused|connection reset|network ?error|timed out|econn|etimedout|enotfound|eai_again|epipe|broken pipe")
TRANSPORT_CODE_RE = re.compile(r"ETIMEDOUT|ECONNRESET|ECONNREFUSED|ENOTFOUND|EAI_AGAIN|EPIPE|ECONNABORTED", re.I)
# Python counterpart of the original's TypeError/ReferenceError/SyntaxError/RangeError: a bug in our own code
LOCAL_ERROR_TYPES = (TypeError, NameError, AttributeError, SyntaxError, KeyError, IndexError)
USAGE_CODE_RE = re.compile(r"usage_limit_reached|quota_exhausted|plan_limit")
STATUS_IN_TEXT_RE = re.compile(r"\b(?:http|status):?\s+(\d{3})\b", re.I)


def is_quota_exhausted(low):
    return bool(QUOTA_EXHAUSTED_RE.search(low)) and not SHORT_WINDOW_RE.search(low)


def _status(err):
    s = getattr(err, 'status', None)
    if isinstance(s, int) and s >= 100:
        return s
    m = STATUS_IN_TEXT_RE.search(str(getattr(err, 'message', err)))
    return int(m.group(1)) if m else None


def _code(err):
    body = getattr(err, 'body', None)
    e = body.get('error', body) if isinstance(body, dict) else None
    if isinstance(e, dict):
        for k in ('code', 'type', 'status'):
            v = e.get(k)
            if isinstance(v, str) and v and v != 'error':
                return v
    c = getattr(err, 'code', None)
    return c if isinstance(c, str) and not TRANSPORT_CODE_RE.fullmatch(c) else None


def _message(err):
    body = getattr(err, 'body', None)
    e = body.get('error', body) if isinstance(body, dict) else None
    if isinstance(e, dict) and e.get('message'):
        return str(e['message'])
    return str(getattr(err, 'message', None) or err) or 'unknown error'


def _transport_code(err):
    c = getattr(err, 'code', None)
    return c if isinstance(c, str) and TRANSPORT_CODE_RE.fullmatch(c) else ''


def _classify400(low, code):
    c = (code or '').lower()
    if REJECTED_KEY_RE.search(low):
        return 'auth'
    if NO_CREDIT_RE.search(low):
        return 'billing'
    if re.search(r"context_length|context_window|max.*token", c):
        return 'context_overflow'
    if re.search(r"content_policy|moderation", c):
        return 'content_policy_blocked'
    if OVERFLOW_RE.search(low):
        return 'context_overflow'
    return 'format_error'


def _pick_reason(status, code, low, err):
    if getattr(err, 'local_memory', False):
        return 'local_memory'
    if isinstance(err, LOCAL_ERROR_TYPES) and not isinstance(err, ProviderError):
        return 'local_error'
    if isinstance(err, (TimeoutError, ConnectionError)):
        return 'timeout'
    # a transport status wins over a text match: a 503 naming a "moderation" model is not a policy block
    transport_status = status in (408, 429) or (status is not None and 500 <= status < 600)
    if not transport_status and re.search(r"content[ _]?policy|moderation|flagged|safety|content_filter", low):
        return 'content_policy_blocked'
    if status:
        if status in (401, 403):
            return 'billing' if NO_CREDIT_RE.search(low) else 'auth'
        if status == 402:
            return 'rate_limit' if re.search(r"resets? at|retry[- ]?after|rate limit", low) else 'billing'
        if status == 404:
            return 'model_not_found'
        if status == 408:
            return 'timeout'
        if status == 429:
            c429 = (code or '').lower()
            if is_quota_exhausted(low) or USAGE_CODE_RE.search(c429):
                return 'quota_exhausted'
            if re.search(r"insufficient[_ ]?quota|exceeded your current quota|out of credit|add credits|payment required", low) \
                    or re.search(r"insufficient[_ ]?quota", c429):
                return 'billing'
            return 'rate_limit'
        if status == 500:
            return 'server_error'
        if status in (502, 503, 529):
            return 'overloaded'
        if status == 504:
            return 'timeout'
        if status == 413:
            return 'context_overflow'
        if status in (400, 422):
            return _classify400(low, code)
        if 500 < status < 600 and status not in (501, 505):
            return 'server_error'
    if code:
        c = code.lower()
        if re.search(r"context_length|context_window|max.*token", c):
            return 'context_overflow'
        if USAGE_CODE_RE.search(c):
            return 'quota_exhausted'
        if re.search(r"insufficient_quota|insufficient_credit|billing|payment", c):
            return 'billing'
        if 'rate_limit' in c:
            return 'rate_limit'
        if c == 'resource_exhausted':
            return 'quota_exhausted' if is_quota_exhausted(low) else 'rate_limit'
        if 'overloaded' in c:
            return 'overloaded'
        if re.search(r"model_not_found|unknown_model|no_endpoints", c):
            return 'model_not_found'
        if re.search(r"content_policy|moderation", c):
            return 'content_policy_blocked'
        if re.search(r"invalid_api_key|authentication|unauthorized|not_logged_in", c):
            return 'auth'
        if c in ('format_error', 'local_error', 'timeout', 'server_error'):
            return c
    if OVERFLOW_RE.search(low):
        return 'context_overflow'
    if is_quota_exhausted(low):
        return 'quota_exhausted'
    if re.search(r"insufficient|not enough credit|out of credit|quota|payment required|add credits", low):
        return 'billing'
    if re.search(r"rate limit|too many requests", low):
        return 'rate_limit'
    if re.search(r"overloaded|over capacity|temporarily unavailable|try again later", low):
        return 'overloaded'
    if re.search(r"no endpoints|model not found|not a valid model|unknown model", low):
        return 'model_not_found'
    if re.search(r"unauthorized|invalid api key|no auth credentials|authentication|not logged in", low):
        return 'auth'
    if re.search(r"timed out|timeout", low):
        return 'timeout'
    if _transport_code(err) or TRANSPORT_TEXT_RE.search(low):
        return 'timeout'
    return 'unknown'


def parse_reset(raw, now):
    """A reset value -> absolute epoch seconds, or None.

    Four live encodings: Go duration ("6m0s"), epoch ms (> 1e12), epoch seconds (> 1e9),
    small bare number = delta seconds, RFC3339 timestamp. The magnitude split is the only signal.
    """
    if raw is None or str(raw).strip() == '':
        return None
    s = str(raw).strip()
    if re.fullmatch(r"(\d+(\.\d+)?(ms|h|m|s))+", s, re.I):
        secs = 0.0
        for v, u in re.findall(r"(\d+(?:\.\d+)?)(ms|h|m|s)", s, re.I):
            v, u = float(v), u.lower()
            secs += v / 1000 if u == 'ms' else v if u == 's' else v * 60 if u == 'm' else v * 3600
        return now + secs
    try:
        n = float(s)
    except ValueError:
        n = None
    if n is not None and n == n:
        if n > 1e12:
            return n / 1000
        if n > 1e9:
            return n
        return now + n
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


def _header(headers, name):
    for k, v in (headers or {}).items():
        if str(k).lower() == name:
            return v
    return None


def extract_reset(err, message, now):
    """Server-stated wait -> absolute epoch seconds, or None (H6.1 of the original, via parse_reset)."""
    headers = getattr(err, 'headers', None) or {}
    body = getattr(err, 'body', None)
    e = body.get('error', body) if isinstance(body, dict) else {}
    ra = _header(headers, 'retry-after')
    if ra is not None and str(ra).strip():
        s = str(ra).strip()
        if re.fullmatch(r"\d+(\.\d+)?", s):
            return now + float(s)
        try:   # HTTP-date
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(s).timestamp()
        except (TypeError, ValueError):
            pass
    for h in ('x-ratelimit-reset', 'x-ratelimit-reset-requests', 'x-ratelimit-reset-tokens'):
        r = parse_reset(_header(headers, h), now)
        if r is not None:
            return r
    if isinstance(e, dict):   # Codex usage-limit bodies: resets_in_seconds / resets_at
        if isinstance(e.get('resets_in_seconds'), (int, float)):
            return now + e['resets_in_seconds']
        if e.get('resets_at') is not None:
            r = parse_reset(e['resets_at'], now)
            if r is not None:
                return r
    low = str(message or '').lower()
    m = re.search(r"(?:try again|retry|resets?|available|wait)\s+(?:in\s+)?((?:\d+(?:\.\d+)?(?:ms|h|m|s))+)\b", low)
    if m:
        return parse_reset(m.group(1), now)
    m = re.search(r"(?:try again|retry|resets?|available|wait)\s+(?:in\s+)?(\d+(?:\.\d+)?)\s*(ms|milliseconds?|s|sec|secs|seconds?|m|min|mins|minutes?)\b", low)
    if m:
        v, u = float(m.group(1)), m.group(2)
        return now + (v / 1000 if u.startswith('ms') or u.startswith('milli') else v * 60 if u.startswith('m') else v)
    m = re.search(r"resets?\s+at\s+(\d{10,13})", low)
    if m:
        return parse_reset(m.group(1), now)
    return None


def classify(err, now=0.0):
    """-> dict(reason, retryable, should_rotate_credential, should_fallback, status, reset_at, message)."""
    status = _status(err)
    code = _code(err)
    message = _message(err)
    reason = _pick_reason(status, code, message.lower(), err)
    out = dict(REASONS[reason])
    out.update(reason=reason, status=status, reset_at=extract_reset(err, message, now), message=message)
    if reason == 'local_error':
        out['message'] = type(err).__name__ + ': ' + message
    return out
