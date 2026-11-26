#!/usr/bin/env python3
"""Collect evidence for one URL (public site or localhost) into a new history run.

  scan_url.py <url> [--run <existing run dir>]

Writes into the run dir:
  shots/1280x800.png, shots/390x844.png   (impeccable shot, first viewport)
  shots-full/...                           (full-page captures)
  detect-1280.json, detect-390.json        (impeccable detect)
  fingerprint.json                         (served-HTML stack/provenance/copy)
  rendered.html, copy.md, copy.json        (copy_scan.py: rendered text + copy hints)
Prints only the run dir and what was collected, NOT the findings, so the
visual review can happen before the detector output is read (summarize.py).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from history import new_run  # noqa: E402

def _find_impeccable() -> Path:
    import os
    import shutil
    env = os.environ.get("IMPECCABLE_BIN")
    cands = [Path(env)] if env else []
    for root in (os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude",
                 os.environ.get("CODEX_HOME") or Path.home() / ".codex",
                 Path.home() / ".agents"):
        cands.append(Path(root) / "skills/impeccable/scripts/impeccable")
    on_path = shutil.which("impeccable")
    if on_path:
        cands.append(Path(on_path))
    return next((c for c in cands if c.exists()), cands[0] if cands else Path("impeccable"))


IMPECCABLE = _find_impeccable()
VIEWPORTS = ["1280x800", "390x844"]


def run(cmd, timeout=240):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout}s"
    except FileNotFoundError as e:
        return 127, "", str(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--run", help="reuse an existing run dir")
    a = ap.parse_args()
    run_dir = Path(a.run) if a.run else new_run(a.url)
    run_dir.mkdir(parents=True, exist_ok=True)
    status = {"url": a.url, "run": str(run_dir), "steps": {}}

    have_imp = IMPECCABLE.exists()
    if not have_imp:
        status["steps"]["impeccable"] = f"missing: {IMPECCABLE} (detector and shots skipped)"
    else:
        code, out, err = run([str(IMPECCABLE), "shot", a.url, "--viewport", ",".join(VIEWPORTS), "--out", str(run_dir / "shots")])
        status["steps"]["shots"] = "ok" if code == 0 else f"failed ({code}): {err.strip()[-300:]}"
        code, out, err = run([str(IMPECCABLE), "shot", a.url, "--viewport", ",".join(VIEWPORTS), "--full", "--out", str(run_dir / "shots-full")])
        status["steps"]["shots_full"] = "ok" if code == 0 else f"failed ({code}): {err.strip()[-300:]}"
        for vp in VIEWPORTS:
            w = vp.split("x")[0]
            code, out, err = run([str(IMPECCABLE), "detect", "--json", "--no-config", a.url, "--viewport", vp])
            # exit 0 = no findings, 2 = findings; anything else is a failure
            if code in (0, 2) and out.strip():
                (run_dir / f"detect-{w}.json").write_text(out)
                status["steps"][f"detect_{w}"] = "ok"
            elif code == 0:
                (run_dir / f"detect-{w}.json").write_text("[]")
                status["steps"][f"detect_{w}"] = "ok (no findings)"
            else:
                status["steps"][f"detect_{w}"] = f"failed ({code}): {err.strip()[-300:]}"

    code, out, err = run([sys.executable, str(HERE / "fingerprint.py"), a.url, "--out", str(run_dir / "fingerprint.json")], timeout=60)
    status["steps"]["fingerprint"] = "ok" if code == 0 else f"failed ({code}): {(out or err).strip()[-300:]}"

    code, out, err = run([sys.executable, str(HERE / "copy_scan.py"), str(run_dir), "--url", a.url], timeout=150)
    status["steps"]["copy"] = out.strip()[-300:] if code == 0 else f"failed ({code}): {(err or out).strip()[-300:]}"

    (run_dir / "scan-status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2))
    print(json.dumps(status, ensure_ascii=False, indent=2))
    print("files:", ", ".join(sorted(str(p.relative_to(run_dir)) for p in run_dir.rglob("*") if p.is_file())))


if __name__ == "__main__":
    main()
