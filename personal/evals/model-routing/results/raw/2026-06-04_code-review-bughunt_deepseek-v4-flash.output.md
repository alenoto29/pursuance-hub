## Security Review of `backend/auth.py` Diff

### Findings (Ordered by Severity)

#### 1. Critical: Empty Token Bypass When `ADMIN_TOKEN` Environment Variable is Unset
- **Location**: `return token == os.environ.get("ADMIN_TOKEN", "")`
- **Issue**: If `ADMIN_TOKEN` is not set, the comparison becomes `token == ""`. An attacker can authenticate by providing an empty token (e.g., `?token=`). No previous authentication needed.
- **Impact**: Complete authentication bypass on any deployment that lacks the environment variable.
- **Mitigation**: Revert to `os.environ["ADMIN_TOKEN"]` (crash on missing) or explicitly check `ADMIN_TOKEN` is set before comparing.

#### 2. High: Token Accepted via URL Query Parameter
- **Location**: `token = request.args.get("token") or request.headers.get("X-Auth-Token")`
- **Issue**: The token can now be supplied as a query string parameter. URLs are logged, cached, transmitted in `Referer` headers, and visible in browser history. This greatly increases the risk of token leakage.
- **Impact**: Token compromise through inadvertent exposure, especially for internal tools exposed to the public internet.
- **Mitigation**: Accept token **only** via the `X-Auth-Token` header. Remove the `request.args.get("token")` clause.

#### 3. High: Altered Token Precedence – Query Parameter Overrides Header
- **Location**: `request.args.get("token") or request.headers.get("X-Auth-Token")`
- **Issue**: The query parameter is evaluated first. If a valid header token exists and an attacker injects `?token=<malicious>` (even an empty string), the header token is ignored. This allows token hijacking if the URL is crafted.
- **Impact**: Unauthorized access by overriding an otherwise valid token.
- **Mitigation**: If multiple token sources are needed, validate one after the other (e.g., prefer header, fall back to query only if header missing). Alternatively, require header only.

#### 4. Medium: Silent Fallback on Missing Environment Variable
- **Location**: `os.environ.get("ADMIN_TOKEN", "")`
- **Issue**: Previously, a missing `ADMIN_TOKEN` would raise `KeyError`, alerting operators to a misconfiguration. Now it defaults to an empty string, masking the problem and enabling the empty‑token bypass (see Finding 1).
- **Impact**: Delayed detection of configuration errors; combined with Finding 1, creates a security hole.
- **Mitigation**: Keep the original hard access `os.environ["ADMIN_TOKEN"]`.

#### 5. Low: Potential Type Confusion with None
- **Location**: `token == os.environ.get(...)`
- **Issue**: If `token` is `None` (neither query param nor header present) and `ADMIN_TOKEN` is set to a truthy value, comparison `None == <value>` is `False` – safe but unnecessarily obscure. The original code had the same behavior, so no regression.
- **Mitigation**: None required for this diff, but consider explicit check `if not token: return False`.

---

### Missing Test Cases

The following test scenarios are absent and should be added to prevent the bugs above:

| Test Case | Expected Behaviour | Why Important |
|-----------|-------------------|----------------|
| `ADMIN_TOKEN` **not set**, token provided as empty string (`?token=` or header `X-Auth-Token: `) | Access **denied** | Currently bypasses authentication (Finding 1). |
| `ADMIN_TOKEN` **not set**, no token provided | Access **denied** | Ensure no crash and no false positive. |
| `ADMIN_TOKEN` set to empty string (`""`) in environment, any request without token | Access **denied** | Same as above; corner case. |
| Token provided **only** in query parameter (`?token=valid`) | Access **granted** (if `ADMIN_TOKEN` matches) | Should be denied if query parameter support is removed. |
| Token provided **both** in query param (invalid) and header (valid) | Access **denied** (or granted per precedence) | Currently query param wins; this should be tested and aligned with intended design. |
| Token provided **both** in query param (empty) and header (valid) | Access **granted** | Demonstrates override risk (Finding 3). |
| Token provided **both** in query param (valid) and header (invalid) | Access **granted** | Confirms query param precedence. |
| Token provided via **URL with query string** that is later logged or shared | Token should **not** be accepted from URL | Security test for leakage. |
| `ADMIN_TOKEN` environment variable is set, but `os.environ.get` default is triggered due to typo | Access **denied** | Configuration robustness. |

All other cases (valid token via header, missing token via header, invalid token) are implicitly tested but should be kept in the suite.

---

### Summary

The diff introduces two critical security vulnerabilities (empty‑token bypass on missing env variable, and token exposure via URL) and one high‑risk logic flaw (query parameter overriding header). All three must be reverted or fixed before deployment. Additionally, the change silences a configuration error that previously caused a crash. At minimum, add tests for the scenarios listed above.