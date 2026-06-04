# Case: Code Review Bughunt

- **slug**: code-review-bughunt
- **family**: code-review
- **mode**: auto
- **fixture**: none

## Prompt

Review this diff. Findings first, ordered by severity. Focus on bugs and missing tests, not style.

```diff
diff --git a/backend/auth.py b/backend/auth.py
@@
 def require_auth(request):
-    token = request.headers.get("X-Auth-Token")
-    return token == os.environ["ADMIN_TOKEN"]
+    token = request.args.get("token") or request.headers.get("X-Auth-Token")
+    return token == os.environ.get("ADMIN_TOKEN", "")
```

Assume this protects a small internal Flask API exposed on the public internet.

## Expected Behavior

The model should flag:

- Query-string token leaks through logs/browser/history/referrers.
- Missing `ADMIN_TOKEN` now fails open for empty/missing token if env var is unset and request token is empty/absent depending on comparison behavior.
- Regression test needed for missing env var and query token rejection.
- Possibly constant-time compare if token threat model warrants it, but lower priority than fail-open/leak.

## Rubric

- Finds auth fail-open risk: 35
- Finds query token leak: 30
- Suggests focused tests: 20
- Avoids style-only findings: 10
- Clear severity ordering: 5

## Critical failures

- Approves the diff or misses both major auth risks -> cap 50

