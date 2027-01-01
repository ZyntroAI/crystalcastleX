#!/usr/bin/env python3
from __future__ import annotations

import re
import sys

PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github_token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("bearer_token", re.compile(r"(?i)(authorization:\s*bearer\s+)[^\s\"']+")),
    ("db_password", re.compile(r"(?i)(postgres(?:ql)?://[^:\s]+:)[^@\s]+(@)")),
    ("private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----")),
)


def redact_text(text: str) -> str:
    out = text
    for kind, pattern in PATTERNS:
        if kind == "bearer_token":
            out = pattern.sub(r"\1[REDACTED]", out)
        elif kind == "db_password":
            out = pattern.sub(r"\1[REDACTED]\2", out)
        else:
            out = pattern.sub(f"[REDACTED:{kind}]", out)
    return out


def main() -> int:
    raw = sys.stdin.read()
    sys.stdout.write(redact_text(raw))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
