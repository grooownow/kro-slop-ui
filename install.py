#!/usr/bin/env python3
"""Install the kro-slop-ui skill for Claude Code, Codex, or both.

One source of truth lives in this repository. By default each runner gets a
symlink into `skills/kro-slop-ui`, so `git pull` updates every install at
once. Use `--mode copy` on systems where symlinks are awkward (Windows without
Developer Mode, synced folders).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path


SKILL_NAME = "kro-slop-ui"
SOURCE = Path(__file__).resolve().parent / "skills" / SKILL_NAME

TARGETS = {
    "claude": {
        "label": "Claude Code",
        "root": lambda: Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skills",
        "verify": "In Claude Code, run `/kro-slop-ui` or ask whether a site looks AI-generated.",
    },
    "codex": {
        "label": "Codex",
        "root": lambda: Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills",
        "verify": "In Codex, invoke `$kro-slop-ui`.",
    },
}


def describe(path: Path) -> str:
    if path.is_symlink():
        return f"symlink -> {os.readlink(path)}"
    if path.is_dir():
        return "directory"
    return "file"


def install_one(runner: str, mode: str, force: bool, dry_run: bool) -> bool:
    target_root = TARGETS[runner]["root"]()
    destination = target_root / SKILL_NAME
    label = TARGETS[runner]["label"]

    if destination.exists() or destination.is_symlink():
        if destination.is_symlink() and Path(os.path.realpath(destination)) == SOURCE and mode == "symlink":
            print(f"[{label}] already linked to this repository: {destination}")
            return True
        if not force:
            print(
                f"[{label}] refusing to overwrite existing {describe(destination)} at {destination}.\n"
                f"          Rerun with --force to replace it."
            )
            return False
        print(f"[{label}] replacing existing {describe(destination)} at {destination}")
        if not dry_run:
            if destination.is_symlink() or destination.is_file():
                destination.unlink()
            else:
                shutil.rmtree(destination)

    print(f"[{label}] {mode} {SOURCE} -> {destination}")
    if dry_run:
        return True

    target_root.mkdir(parents=True, exist_ok=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "history")
    if mode == "symlink":
        try:
            destination.symlink_to(SOURCE, target_is_directory=True)
        except OSError as exc:
            print(f"[{label}] symlink failed ({exc}); falling back to copy.")
            shutil.copytree(SOURCE, destination, ignore=ignore)
    else:
        shutil.copytree(SOURCE, destination, ignore=ignore)
    print(f"[{label}] {TARGETS[runner]['verify']}")
    return True


def prompt_for_targets() -> list[str]:
    if not sys.stdin.isatty():
        print("No --target given and stdin is not interactive. Use --target claude|codex|both.")
        raise SystemExit(2)
    print("Install kro-slop-ui for which assistant?")
    print("  1) Claude Code")
    print("  2) Codex")
    print("  3) both")
    choice = input("> ").strip()
    return {"1": ["claude"], "2": ["codex"], "3": ["claude", "codex"]}.get(choice, [])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", choices=["claude", "codex", "both"], help="Which assistant to install for.")
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    parser.add_argument("--force", action="store_true", help="Replace an existing installation.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without touching the filesystem.")
    args = parser.parse_args()

    if not SOURCE.is_dir():
        print(f"Skill source not found at {SOURCE}")
        return 1

    if args.target == "both":
        runners = ["claude", "codex"]
    elif args.target:
        runners = [args.target]
    else:
        runners = prompt_for_targets()

    if not runners:
        print("Nothing selected.")
        return 2

    ok = True
    for runner in runners:
        ok = install_one(runner, args.mode, args.force, args.dry_run) and ok

    if args.mode == "symlink" and not args.dry_run and ok:
        print("\nThis repository is now the single source. `git pull` updates every linked install.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
