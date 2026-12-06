#!/usr/bin/env python3
"""Scan repository files for accidental private paths, IPs, tokens, or bytecode."""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS = [
    ("API key / token", re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKID[A-Za-z0-9]{16,})\b")),
    ("IPv4 address", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("Real user home path", re.compile(r"/(?:Users|home)/(?!me\b)[A-Za-z0-9._-]+")),
]

FORBIDDEN_FILES = {".DS_Store"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo"}


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    issues: list[str] = []

    for path in sorted(root.rglob("*")):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(root)
        if path.name in FORBIDDEN_FILES or path.suffix in FORBIDDEN_SUFFIXES:
            issues.append(f"[forbidden-file] {rel}")
            continue
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append(f"[binary-file] {rel}")
            continue

        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, regex in PATTERNS:
                match = regex.search(line)
                if match:
                    issues.append(f"[{label}] {rel}:{lineno}: {match.group(0)}")

    if issues:
        print("Privacy check failed:", file=sys.stderr)
        for item in issues:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print("[ok] Privacy check passed: 0 private paths, IPs, tokens, or binary artifacts found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
