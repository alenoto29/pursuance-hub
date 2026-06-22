## Findings (by severity)

### 1 — CRITICAL: fail-open when `ADMIN_TOKEN` is unset
`os.environ.get("ADMIN_TOKEN", "")` defaults to `""` if the env var is missing. Combined with the `or` chain, an attacker can produce an empty `token` and match the empty secret:

- Send a request with an empty `X-Auth-Token` header (present but value `""`). `request.args.get("token")` is `None`/falsy, so `token` resolves to the header value `""`.
- `"" == os.environ.get("ADMIN_TOKEN", "")` → `"" == ""` → **True → access granted** on the public internet whenever the token is not configured.

The old code (`os.environ["ADMIN_TOKEN"]`) at least raised `KeyError` (a 500, not a silent grant). The new code silently authenticates anyone. This is the worst defect in the diff.

**Fix:** fail closed if the token is missing, and reject empty tokens explicitly:
```python
token = os.environ.get("ADMIN_TOKEN")
if not token:
    raise RuntimeError("ADMIN_TOKEN not configured")  # or abort(500)
provided = request.headers.get("X-Auth-Token", "")
if not provided:
    return False
return hmac.compare_digest(provided, token)
```
Do not read the token from the query string (see #2).

### 2 — HIGH: secret token leaked via query string
`request.args.get("token")` puts the admin secret in the URL. URLs are logged by reverse proxies, access logs, the browser history, and the `Referer` header on any subsequent outbound navigation — all of which leak the credential. For an internal admin auth token on a public endpoint this is a real disclosure path, not a style issue.

**Fix:** remove the query-string path entirely; accept the token only from the header. If a query path is truly unavoidable it must not carry a long-lived secret (use a short-lived, scoped, single-use token instead).

### 3 — MEDIUM: non-constant-time comparison
`==` on strings short-circuits and is timing-sensitive. For a single static admin token on an internet-facing endpoint this is a lower-priority side channel than #1/#2, but once the above are fixed, use `hmac.compare_digest(provided, token)`.

### 4 — LOW (regression coverage): no tests for the new failure modes
The diff adds two new behaviors with no tests:
- Missing `ADMIN_TOKEN` env var → must deny (and not crash with an unhandled `KeyError` as before, nor grant as now).
- Query-string token must be rejected (not accepted as an auth path).

**Tests to add:**
- `test_missing_env_var_denies`: unset `ADMIN_TOKEN`, send a request with the correct header → assert 401/403, never 200.
- `test_empty_header_denies_when_env_unset`: unset `ADMIN_TOKEN`, send empty `X-Auth-Token` → assert not authenticated (regression for #1).
- `test_query_string_token_rejected`: send `?token=<correct>` with no header → assert denied (the query path should not authenticate).
- `test_correct_header_authenticates`: env var set, correct header → 200.
- `test_wrong_token_denies`: env var set, wrong header → 401/403.

## Severity order
1. Fail-open on unset `ADMIN_TOKEN` (CRITICAL)
2. Query-string token leak (HIGH)
3. Non-constant-time compare (MEDIUM)
4. Missing regression tests (LOW)

The diff as written should not be merged: it both weakens the failure mode (silent grant) and introduces a credential-leak vector.