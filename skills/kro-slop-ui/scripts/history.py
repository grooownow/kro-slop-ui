#!/usr/bin/env python3
"""Run folders for kro-slop-ui reports.

  history.py new <target>            create history/<YYYY-MM-DD-HHMM>-<slug>/ and print its path
  history.py list                    list saved runs, newest first
  history.py clean [--keep N] [--days D] [--dry-run]
                                     delete runs beyond the newest N (default 30)
                                     or older than D days (default 90)
"""
import argparse
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import os
import tempfile

RUN_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-")


def _private_tmp_dir() -> Path:
    """Per-user temp fallback: uid in the name, mode 0700, must be a real dir we own."""
    d = Path(tempfile.gettempdir()) / f"kro-slop-ui-history-{os.getuid()}"
    d.mkdir(mode=0o700, exist_ok=True)
    st = d.lstat()
    import stat
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
        raise OSError(f"unsafe temp history dir: {d}")
    if stat.S_IMODE(st.st_mode) & 0o077:
        os.chmod(d, 0o700)
    return d


def _history_dir() -> Path:
    """KRO_SLOP_UI_HISTORY > <skill>/history > per-user temp dir (sandboxed runners)."""
    env = os.environ.get("KRO_SLOP_UI_HISTORY")
    candidates = [Path(env).expanduser()] if env else []
    candidates += [Path(__file__).resolve().parent.parent / "history", None]
    for c in candidates:
        try:
            c = c if c is not None else _private_tmp_dir()
            c.mkdir(parents=True, exist_ok=True)
            probe = c / ".write-probe"
            probe.write_text("")
            probe.unlink()
            return c
        except OSError:
            continue
    raise SystemExit("no writable history dir; set KRO_SLOP_UI_HISTORY")


HISTORY = _history_dir()


def slugify(target: str) -> str:
    if "://" in target:
        p = urlparse(target)
        base = (p.netloc + p.path).rstrip("/")
    else:
        base = Path(target).stem or target
    base = re.sub(r"^www\.", "", base)
    slug = re.sub(r"[^\w]+", "-", base, flags=re.UNICODE).strip("-").lower()
    return (slug or "target")[:60]


def new_run(target: str) -> Path:
    HISTORY.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M")
    run = HISTORY / f"{stamp}-{slugify(target)}"
    n = 2
    while run.exists():
        run = HISTORY / f"{stamp}-{slugify(target)}-{n}"
        n += 1
    run.mkdir()
    return run


def runs() -> list[Path]:
    if not HISTORY.exists():
        return []
    items = [p for p in HISTORY.iterdir() if p.is_dir() and RUN_RE.match(p.name)]
    return sorted(items, key=lambda p: p.name, reverse=True)


def clean(keep: int, days: int, dry: bool) -> None:
    cutoff = time.time() - days * 86400
    removed = 0
    for i, run in enumerate(runs()):
        try:
            started = datetime.strptime(run.name[:15], "%Y-%m-%d-%H%M").timestamp()
        except ValueError:
            started = run.stat().st_mtime
        if i >= keep or started < cutoff:
            print(("would delete " if dry else "deleted ") + run.name)
            if not dry:
                shutil.rmtree(run)
            removed += 1
    print(f"{removed} run(s) {'to delete' if dry else 'deleted'}; {len(runs())} kept")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("target")
    sub.add_parser("list")
    c = sub.add_parser("clean")
    c.add_argument("--keep", type=int, default=30)
    c.add_argument("--days", type=int, default=90)
    c.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.cmd == "new":
        print(new_run(a.target))
    elif a.cmd == "list":
        for r in runs():
            report = r / "report.md"
            print(f"{r.name}{'' if report.exists() else '  (no report)'}")
    else:
        clean(a.keep, a.days, a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
