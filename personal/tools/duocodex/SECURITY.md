# Security reporting

Do not include credentials, token payloads, account identifiers, prompts or conversations in public issues. Report a suspected vulnerability privately to the project maintainer through the private contact channel listed by the standalone release owner. A security mailbox and supported-version policy must be selected before publication; this candidate does not invent one.

Include affected version, platform, minimal synthetic reproduction and reason codes. Redacted diagnostic exports should use an explicit field allowlist. Native approvals and session policy are security boundaries; disabling checks to restore switching is unacceptable. Automatic replay after a potentially effectful disconnect is prohibited.

Runtime state is local. Remove or back it up intentionally; uninstall preserves it. Avoid accepting untrusted workspace LSP servers or plugin configuration without explicit trust. Published source archives must pass allowlist and privacy review.
