"""Credential classes: what every printing command redacts and the render check refuses.

The patterns describe classes of secret, never a particular value, so this file
can be committed and the scan can catch a key it has never seen.
"""

from __future__ import annotations

import re

# Each pattern names a class of credential. Keep them general: a rule that names
# one specific key would re-print the very value it exists to keep out.
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("openai-style key", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}")),
    ("bearer token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/\-]{16,}=*")),
    ("age secret key", re.compile(r"AGE-SECRET-KEY-1[0-9A-Z]{20,}")),
    ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
)

# Response headers that describe the caller's own key or account.
SENSITIVE_HEADER_PREFIXES = ("x-litellm-key-", "authorization", "set-cookie", "cookie")

REDACTED = "<redacted>"


def redact(text: str) -> str:
    """Replace every credential-shaped substring with a fixed marker."""
    for _label, pattern in SECRET_PATTERNS:
        text = pattern.sub(REDACTED, text)
    return text


def find_secrets(text: str) -> list[tuple[str, int]]:
    """Return (class label, 1-based line number) for each credential-shaped match."""
    hits: list[tuple[str, int]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                hits.append((label, lineno))
    return hits


def redact_headers(headers: dict[str, str]) -> dict[str, str]:
    """Drop the value of any header that describes the caller's key or session."""
    clean: dict[str, str] = {}
    for name, value in headers.items():
        lowered = name.lower()
        if lowered.startswith(SENSITIVE_HEADER_PREFIXES):
            clean[lowered] = REDACTED
        else:
            clean[lowered] = redact(value)
    return clean
