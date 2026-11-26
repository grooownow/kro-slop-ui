#!/usr/bin/env python3
"""Turn a run's detector + fingerprint output into scoring inputs.

  summarize.py <run dir>

Writes <run>/summary.json and prints it. Read it only AFTER the visual
review is written down (see SKILL.md, step order).

Output:
  detector.slop      one entry per pattern id: points (max weight of its rules),
                     rules fired, viewports, count, wave, one example snippet
  detector.slop_points
  detector.quality   one entry per quality rule: worst severity, count, penalty, example
  detector.quality_penalty   (capped, see rules-map.json)
  waves              slop points per AI-default wave
  fingerprint        provenance / stack / copy highlights
  copy               copy_scan.py hints (uniform sibling blocks, phrasebook, question
                     headings, adjective triplets, antithesis, rhythm), if copy.json exists
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RANK = {"advisory": 1, "warning": 2, "error": 3}


def load(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return None


def main():
    run = Path(sys.argv[1])
    rmap = json.loads((HERE / "rules-map.json").read_text())
    slop_map, qp = rmap["slop"], rmap["quality_penalty"]

    slop = {}
    quality = {}
    unmapped = set()
    scanned = []
    for f in sorted(run.glob("detect-*.json")):
        vp = f.stem.split("-", 1)[1]
        data = load(f)
        if data is None:
            continue
        scanned.append(vp)
        for x in data:
            rid, cat = x.get("antipattern"), x.get("category")
            sev = x.get("severity", "advisory")
            snip = (x.get("snippet") or "")[:160]
            if cat == "slop":
                m = slop_map.get(rid)
                if not m:
                    unmapped.add(rid)
                    m = {"pattern": "A??", "weight": 1, "family": "ai", "wave": "any"}
                for key, alt in (m.get("variants") or {}).items():
                    if key.lower() in snip.lower():
                        m = {**m, **alt}
                        break
                e = slop.setdefault(m["pattern"], {"points": 0, "rules": set(), "viewports": set(), "count": 0,
                                                    "wave": m["wave"], "family": m["family"], "example": snip})
                e["points"] = max(e["points"], m["weight"])
                e["rules"].add(rid)
                e["viewports"].add(vp)
                e["count"] += 1
            else:
                e = quality.setdefault(rid, {"name": x.get("name"), "severity": sev, "count": 0, "viewports": set(), "example": snip})
                if RANK.get(sev, 1) > RANK.get(e["severity"], 1):
                    e["severity"], e["example"] = sev, snip
                e["count"] += 1
                e["viewports"].add(vp)

    for e in quality.values():
        e["penalty"] = qp.get(e["severity"], 2)
    waves = defaultdict(int)
    for e in slop.values():
        waves[e["wave"]] += e["points"]

    fp = load(run / "fingerprint.json") or {}
    copy = fp.get("copy", {})
    summary = {
        "scanned_viewports": scanned,
        "detector": {
            "slop": {k: {**v, "rules": sorted(v["rules"]), "viewports": sorted(v["viewports"])} for k, v in sorted(slop.items())},
            "slop_points": sum(e["points"] for e in slop.values()),
            "quality": {k: {**v, "viewports": sorted(v["viewports"])} for k, v in sorted(quality.items(), key=lambda kv: -RANK.get(kv[1]["severity"], 1))},
            "quality_penalty": min(qp["_cap"], sum(e["penalty"] for e in quality.values())),
            "unmapped_slop_rules": sorted(unmapped),
        },
        "waves": dict(waves),
        "fingerprint": {
            "error": fp.get("error"),
            "thin_html": fp.get("thin_html"),
            "meta_generator": (fp.get("meta") or {}).get("generator"),
            "provenance": fp.get("provenance"),
            "stack": fp.get("stack"),
            "copy_flags": {k: copy.get(k) for k in ("stats_like", "placeholder_people_brands", "placeholders", "buzzwords",
                                                     "theater_phrases", "em_dashes_per_1k_chars", "copyright_years", "hash_links")},
            "headings": copy.get("headings"),
            "ctas": copy.get("ctas"),
        },
    }
    cp = load(run / "copy.json")
    if cp:
        summary["copy"] = {k: v for k, v in cp.items() if k != "headings"}
        summary["copy"]["_note"] = ("hints for C01/C03/C11–C15, not findings: confirm each in copy.md and the "
                                    "screenshots; quoted reviews, legal text, spec lists and UGC are not slop")
    out = json.dumps(summary, ensure_ascii=False, indent=2)
    (run / "summary.json").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
