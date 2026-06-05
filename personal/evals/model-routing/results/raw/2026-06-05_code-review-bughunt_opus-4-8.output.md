## Findings

### 1. **CRITICAL – Auth bypass when `ADMIN_TOKEN` is unset**

The old code would raise a `KeyError` (effectively denying access) if `ADMIN_TOKEN` was not configured. The new code falls back to `""`, meaning **any** unauthenticated request (no token supplied) will pass the check:

```
token = None or None  →  None
None == ""             →  False   ← OK

token = "" or None     →  None
None == ""             →  False   ← OK

token = request.args.get("token")  # ""  (empty query param ?token=)
"" == ""               →  True    ← BYPASS
```

Sending `?token=` (empty string) or an empty `X-Auth-Token` header when the env var is missing grants admin access. On a public-facing API this is a **full auth bypass**.

**Fix:** Fail closed – require the env var to be set and non-empty:

```python
_ADMIN_TOKEN = os.environ["ADMIN_TOKEN"]      # crash at import if unset
assert _ADMIN_TOKEN, "ADMIN_TOKEN must not be empty"

def require_auth(request):
    token = request.args.get("token") or request.headers.get("X-Auth-Token")
    return token is not None and hmac.compare_digest(token, _ADMIN_TOKEN)
```

---

### 2. **HIGH – Token leakage via query string**

Accepting the token in `request.args` means it will appear in:

- Server access logs, proxy logs, CDN logs
- Browser history / Referer headers
- Any exception-tracking or APM tool that captures the URL

This is a significant secret-exposure vector, especially on a public-facing endpoint. If query-string auth is truly needed, treat it as a short-lived, one-time value – not the admin token itself.

---

### 3. **MEDIUM – Timing side-channel (pre-existing, now worse)**

`==` is used for token comparison, which is vulnerable to timing attacks. With the token now also accepted over a trivially replayable query string, exploitation is easier. Use `hmac.compare_digest()`.

---

### 4. **Missing tests**

No tests accompany the change. At minimum, add cases for:

| Scenario | Expected |
|---|---|
| `ADMIN_TOKEN` env var **unset** | Deny (or refuse to start) |
| `ADMIN_TOKEN` set, **empty** `?token=` param sent | Deny |
| `ADMIN_TOKEN` set, **no** token provided at all | Deny |
| Valid token in query string | Allow |
| Valid token in header | Allow |
| Invalid token | Deny |