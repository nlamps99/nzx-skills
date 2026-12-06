#!/usr/bin/env python3
"""Install nzx-skills into Cursor, Claude Code, Codex, or Antigravity.

By default creates symlinks so `git pull` updates all installed skills in place.

Examples:
  python3 scripts/install.py --target all
  python3 scripts/install.py --target cursor,codex --skill deslop-writing
  python3 scripts/install.py --target all --dry-run
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

TARGETS = {
    "cursor": Path("~/.cursor/skills"),
    "claude": Path("~/.claude/skills"),
    "codex": Path("~/.codex/skills"),
    "agy": Path("~/.gemini/antigravity/skills"),
}


def resolve_targets(raw: str) -> list[tuple[str, Path]]:
    if raw.strip() == "all":
        names = list(TARGETS.keys())
    else:
        names = [x.strip() for x in raw.split(",") if x.strip()]
    out: list[tuple[str, Path]] = []
    for name in names:
        if name not in TARGETS:
            raise ValueError(f"Unknown target '{name}'. Choose from: {', '.join(TARGETS)} or 'all'.")
        out.append((name, TARGETS[name].expanduser()))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Install nzx-skills into local AI coding agents.")
    parser.add_argument(
        "--target",
        default="all",
        help="Comma-separated agent targets: cursor,claude,codex,agy or 'all' (default: all).",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Install only specific skill(s) by name (repeatable). Defaults to all skills.",
    )
    parser.add_argument("--copy", action="store_true", help="Copy directories instead of symlinking.")
    parser.add_argument("--force", action="store_true", help="Replace existing target skill directory/symlink.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without modifying disk.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    skills_dir = repo_root / "skills"
    available = sorted(p.name for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").exists())

    selected = args.skills if args.skills else available
    for s in selected:
        if s not in available:
            print(f"Error: unknown skill '{s}'. Available: {', '.join(available)}", file=sys.stderr)
            return 1

    try:
        targets = resolve_targets(args.target)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for agent_name, base_dir in targets:
        for skill_name in selected:
            src = skills_dir / skill_name
            dst = base_dir / skill_name
            mode = "copy" if args.copy else "symlink"
            if args.dry_run:
                print(f"[dry-run] ({agent_name}) {mode}: {dst} -> {src}")
                continue

            base_dir.mkdir(parents=True, exist_ok=True)
            if dst.is_symlink() or dst.exists():
                if dst.is_symlink() and dst.resolve() == src.resolve() and not args.copy:
                    print(f"[ok] ({agent_name}) already linked: {dst}")
                    continue
                if not args.force:
                    print(f"[skip] ({agent_name}) exists: {dst} (pass --force to replace)")
                    continue
                if dst.is_symlink() or dst.is_file():
                    dst.unlink()
                else:
                    shutil.rmtree(dst)

            if args.copy:
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
                print(f"[ok] ({agent_name}) copied: {dst}")
            else:
                dst.symlink_to(src)
                print(f"[ok] ({agent_name}) linked: {dst} -> {src}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
