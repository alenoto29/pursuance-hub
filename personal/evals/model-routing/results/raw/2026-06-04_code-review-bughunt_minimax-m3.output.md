## Findings

### 1. CRITICAL — Empty default token = unauthenticated bypass

`os.environ.get("ADMIN_TOKEN", "")` returns `""` whenever the env var is unset (deploy misconfig, container restart, fresh dev box). Combined with `request.args.get("token")` returning `""` for `?token=` or no query string, the comparison collapses to `"" == ""` → `True`. Any request with no token authenticates as admin.

Fix: fail closed when the env var is missing, e.g.:

```python
expected = os.environ["ADMIN_TOKEN"]  # KeyError if unset
return hmac.compare_digest(token or "", expected)
```

### 2. CRITICAL — Admin token leaks via URL/query string

`request.args.get("token")` puts the credential in the URL. On a public-internet API this is a serious leak:

- Web server access logs (nginx `$request_uri`, ALB logs, CloudFront, etc.) capture the full URL.
- Flask/Werkzeug access logs, application logs, APM traces (Sentry, Datadog) typically record the query string.
- `Referer` headers leak the token to any third-party host the response references.
- Browser history, shared links, screenshots all expose it.
- Reverse-proxy caches and CDNs index URLs.

Tokens belong in headers (or `Authorization` / cookies with `HttpOnly` + `Secure`), never in URLs. The header path should remain the supported one; the query-string path should be removed entirely, or gated behind a non-production flag.

### 3. HIGH — Query param silently overrides the header

`request.args.get("token") or request.headers.get("X-Auth-Token")` means a non-empty `?token=…` wins over a valid `X-Auth-Token`. Two problems:

- A client sending a legitimate header plus an incidental empty `?token=` (e.g. copy-pasted URL with trailing `?`) still falls back to the header — fine — but a client sending `?token=stale` loses its valid session. Confusing and brittle.
- It enables a confused-deputy attack: an attacker crafts a link with `?token=…` and gets a logged-in user (who carries a valid header) to hit it; the server uses the attacker-controlled value. More importantly, it normalizes a model where credentials travel in URLs, which is exactly what #2 warns against.

Pick one channel and stick to it.

### 4. MEDIUM — Non-constant-time comparison (pre-existing, worth fixing while you're here)

`token == expected` is timing-leaky. Use `hmac.compare_digest(token or "", expected)`. The `or ""` also avoids a `TypeError` when neither source is present.

### 5. Missing tests

No test diff accompanies the change. At minimum:

- Auth succeeds with a valid header.
- Auth succeeds with a valid query param (if you keep that path at all).
- Auth fails with no token at all.
- Auth fails with `?token=` (empty string).
- Auth fails when `ADMIN_TOKEN` env var is unset — the exact scenario from finding #1. This is the most important missing test.
- Invalid token is rejected.
- Optional: precedence behavior (query vs header) is pinned down by a test so it can't drift.

## Summary

The diff introduces a complete auth bypass (finding #1) and a credential-leak vector (finding #2). Both are showstoppers for code protecting a public-internet API. The `or` precedence change (finding #3) is a design smell that compounds #2. I'd block merge on #1 and #2 at minimum, and require tests covering the unset-env case.