#!/usr/bin/env python3
"""Render a kro-slop-ui report.md as an interactive HTML page (and optionally PDF).

  render_html.py <run dir> [--pdf] [--studio <dir>]

Writes <run>/report.html next to report.md (screenshots are linked from shots/).
With --pdf also writes <run>/report.pdf through headless Chrome (all tabs printed).

Design: if a Website Audit Studio kit is found (--studio, $WEBSITE_AUDIT_STUDIO_DIR),
its template, CSS, script and agency footer are reused, so the page matches the
full-audit reports. Otherwise a built-in minimal stylesheet is used.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

E = lambda s: escape(str(s), quote=True)


# ---------- markdown parsing (only what report.md uses) ----------

def inline(text: str) -> str:
    out = E(text)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return out


def split_row(line: str) -> list[str]:
    line = line.strip().strip("|")
    cells = re.split(r"(?<!\\)\|", line)
    return [c.strip().replace("\\|", "|") for c in cells]


def parse_blocks(lines: list[str]) -> list[tuple]:
    """-> [('table', header, rows) | ('quote', text) | ('list', [items]) | ('p', text) | ('img', [(alt, src)])]"""
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if ln.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            blocks.append(("table", rows[0], rows[1:]))
            continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            blocks.append(("quote", " ".join(buf)))
            continue
        if re.match(r"^\s*(\d+\.|[-*])\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*(\d+\.|[-*])\s+", lines[i]):
                items.append(re.sub(r"^\s*(\d+\.|[-*])\s+", "", lines[i]).rstrip())
                i += 1
            blocks.append(("list", items))
            continue
        imgs = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", ln)
        if imgs:
            blocks.append(("img", imgs))
            i += 1
            continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(\||>|\s*(\d+\.|[-*])\s|!\[)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        blocks.append(("p", " ".join(buf)))
    return blocks


def parse_report(md: str) -> dict:
    lines = md.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "Оценка UI")
    m = re.match(r"Оценка UI:\s*(.+?)\s+—\s+(\d{4}-\d{2}-\d{2})", title)
    target, date = (m.group(1), m.group(2)) if m else (title, "")
    sections, current = {"_head": []}, "_head"
    for l in lines:
        if l.startswith("## "):
            current = l[3:].strip()
            sections[current] = []
        elif not l.startswith("# "):
            sections[current].append(l)
    head = parse_blocks(sections.pop("_head"))
    meta = {}
    for kind, *rest in head:
        if kind == "p" and "Вердикт:" in rest[0]:
            for part in rest[0].split("·"):
                kv = re.match(r"\s*\*\*(.+?):\*\*\s*(.*)", part.strip())
                if kv:
                    meta[kv.group(1)] = kv.group(2).strip()
                elif meta:  # continuation of the verdict («· заметный ИИ-почерк»)
                    key = list(meta)[-1]
                    meta[key] += " · " + part.strip()
    scores = next((b for b in head if b[0] == "table"), None)
    summary = [b[1] for b in head if b[0] == "p" and "Вердикт:" not in b[1]]
    return {"target": target, "date": date, "meta": meta, "scores": scores, "summary": summary,
            "how_to_read": next((b[1] for b in head if b[0] == "quote"), ""),
            "sections": {k: parse_blocks(v) for k, v in sections.items()}}


# ---------- rendering ----------

NUM_COLS = {"Баллы", "Балл", "Штраф"}
TIGHT_COLS = {"ID", "#", "Приоритет"}
HIDDEN_COLS = {"Источник", "Кто нашёл"}  # internal provenance columns are never shown to readers
PRIO = {"P1": ("critical", "P1 · сразу"), "P2": ("important", "P2 · затем"), "P3": ("check", "P3 · полировка")}


def cell_html(h, c):
    c = c.strip()
    if h == "Штраф" and c.isdigit():
        return f"−{c}"
    if h == "Балл" and c.isdigit():
        return f'{c}<span class="kro-of">/20</span>'
    if h == "Приоритет" and c in PRIO:
        k, label = PRIO[c]
        return f'<span class="badge badge-{k}">{label}</span>'
    if h == "Признак" and re.fullmatch(r"[^()]+\(детектор\)", c):
        c = c.replace("(детектор)", "").strip()
    return inline(c)


def table_html(header, rows, caption="", first_col_bold=False, card=False):
    keep = [j for j, h in enumerate(header) if h not in HIDDEN_COLS]
    header = [header[j] for j in keep]
    rows = [[r[j] if j < len(r) else "" for j in keep] for r in rows]
    cls = ["kro-num" if h in NUM_COLS else ("kro-tight" if h in TIGHT_COLS else "") for h in header]
    th = "".join(f'<th scope="col" class="{c}">{inline(h)}</th>' for h, c in zip(header, cls))
    body = ""
    for r in rows:
        tds = "".join(f'<td class="{cls[j] if j < len(cls) else ""}" data-label="{E(header[j]) if j < len(header) else ""}">{cell_html(header[j] if j < len(header) else "", c)}</td>' for j, c in enumerate(r))
        body += f"<tr>{tds}</tr>"
    cap = f"<caption>{E(caption)}</caption>" if caption else ""
    t = f'<div class="table-scroll" role="region" aria-label="{E(caption or "Таблица")}" tabindex="0"><table>{cap}<thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'
    return f'<div class="kro-card">{t}</div>' if card else t


def blocks_html(blocks, skip_images=False):
    out = []
    for b in blocks:
        if b[0] == "table":
            out.append(table_html(b[1], b[2], card=True))
        elif b[0] == "quote":
            out.append(f'<p class="kro-note">{inline(b[1])}</p>')
        elif b[0] == "list":
            out.append("<ol class=\"kro-list\">" + "".join(f"<li>{inline(x)}</li>" for x in b[1]) + "</ol>")
        elif b[0] == "img" and not skip_images:
            out.append('<div class="kro-shots">' + "".join(f'<figure><img src="{E(src)}" alt="{E(alt)}" loading="lazy"><figcaption>{E(alt)}</figcaption></figure>' for alt, src in b[1]) + "</div>")
        elif b[0] == "p":
            out.append(f"<p>{inline(reader_text(b[1]))}</p>")
    return "".join(out)


def reader_text(t):
    """Strip scoring arithmetic and capture-process notes that matter only to the agent."""
    t = re.sub(r"Итого\s*:?\s*100\s*[−-]\s*[\d\s+−-]+=\s*(\d+)\.?", r"**Итого:** \1/100.", t)
    t = re.sub(r"(\*\*Итого:\*\*)\s*ИИ-семейство\s*(\d+),\s*конструктор\s*(\d+)\s*→\s*Нейрослоп[^,]*?=\s*(\d+),\s*Шаблонность\s*(\d+)\.?",
               lambda m: f"{m.group(1)} {int(m.group(2)) + int(m.group(3))} баллов шаблонности → Нейрослоп {m.group(4)}/100, Шаблонность {m.group(5)}/100.", t)
    t = re.sub(r"\s*(Пустых блоков на снимках нет|Проверено и не оштрафовано)[^.]*\.", "", t)
    t = re.sub(r"\s*Отброшенных ложных срабатываний нет\.", "", t)
    return t.strip()


def count_rows(blocks):
    return sum(len(b[2]) for b in blocks if b[0] == "table")


METRICS = [("Нейрослоп", "slop"), ("Шаблонность", "template"), ("Уникальность", "unique"), ("Ремесло", "craft")]
DEFAULT_EXPL = {
    "slop": "Шкала 0–100: чем выше, тем хуже. Больше характерных признаков ИИ-дизайна.",
    "template": "Шкала 0–100: чем выше, тем хуже. Больше решений из готовых шаблонов — ИИ или конструктора.",
    "unique": "Шкала 0–100: чем выше, тем лучше. Сумма пяти критериев по 0–20.",
    "craft": "Шкала 0–100: чем выше, тем лучше. 100 минус штрафы за ошибки исполнения.",
}

EXTRA_CSS = """
.kro-note{margin:14px 0;padding:12px 14px;border-left:3px solid var(--line,#d8dce3);color:var(--muted,#5b6472);font-size:14px;line-height:1.6}
.kro-list{margin:12px 0 0 20px;line-height:1.7}.kro-list li{margin:6px 0}
.kro-shots{display:grid;grid-template-columns:3fr 1fr;gap:16px;margin-top:22px;align-items:start}
.kro-shots figure{margin:0}.kro-shots img{width:100%;height:auto;border:1px solid var(--line,#d8dce3);border-radius:8px}
.kro-shots figcaption{font-size:12px;color:var(--muted,#5b6472);margin-top:6px}
.kro-panel-body>p{margin:14px 0 0;font-size:15px;line-height:1.75;max-width:80ch}.kro-panel-body code{font-size:.9em}.kro-panel-body>h3{font-size:17px;font-weight:600;margin:28px 0 0}
.kro-card{background:var(--white,#fff);border:1px solid var(--line,#d8dce3);border-radius:var(--radius,14px);overflow:hidden;margin-top:4px}.kro-card .table-scroll{margin-top:0}
.kro-card th:first-child,.kro-card td:first-child{padding-left:20px}.kro-card th:last-child,.kro-card td:last-child{padding-right:20px}.kro-card tbody tr:last-child td{border-bottom:0}
.table-scroll .kro-num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.table-scroll .kro-tight{white-space:nowrap}
.finding-body .table-scroll{margin-top:0}.finding-body .table-scroll tbody tr:last-child td{border-bottom:0}.table-scroll .kro-of{font-size:.85em}.finding-body .kro-list{max-width:90ch}
.kro-total{margin-top:14px;font-size:14px}
.kro-of{font-size:.45em;font-weight:400;color:var(--muted,#5b6472);margin-left:2px;letter-spacing:0}
.ui-metric dd small{display:block;width:100%;font-size:12px;line-height:1.4;font-weight:400;color:var(--muted,#5b6472);letter-spacing:0;margin-top:4px}.ui-metric dd{flex-wrap:wrap}
.kro-pdf{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
@media(max-width:640px){.kro-shots{grid-template-columns:1fr}
.kro-card .table-scroll,.finding-body .table-scroll{overflow:visible}.table-scroll table,.table-scroll tbody,.table-scroll tr,.table-scroll td{display:block;width:100%}
.table-scroll thead{display:none}.table-scroll tr{padding:12px 16px;border-bottom:1px solid var(--line,#d8dce3)}.table-scroll tbody tr:last-child{border-bottom:0}
.table-scroll td,.kro-card td:first-child,.kro-card td:last-child{display:grid;grid-template-columns:92px 1fr;gap:10px;padding:3px 0;border:0;text-align:left}
.table-scroll td::before{content:attr(data-label);color:var(--muted,#5b6472);font-size:13px}.table-scroll td[data-label=""]::before{content:""}
.table-scroll .kro-num{text-align:left}}
@media print{[role=tabpanel]{margin-top:36px}[role=tabpanel]:first-of-type{margin-top:0}.finding{break-inside:auto!important}.kro-card,.finding-body .table-scroll{break-inside:auto}.kro-pdf{display:none}.kro-shots{grid-template-columns:3fr 1fr}.panel-heading,h2,h3{break-after:avoid}.table-scroll tr,.kro-shots figure{break-inside:avoid}}
"""

MINIMAL_CSS = """
:root{--ink:#17253d;--muted:#5b6472;--line:#d8dce3;--paper:#f5f6f8}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:#fff}
.wrap{width:min(1080px,calc(100% - 40px));margin:0 auto}.topline{border-bottom:1px solid var(--line);padding:14px 0}
.topline .wrap{display:flex;justify-content:space-between;gap:16px;align-items:center}.toplinks{display:flex;gap:18px;font-size:14px}
.toplinks a{color:inherit}.hero{padding:28px 0}.audit-meta{display:flex;gap:16px;color:var(--muted);font-size:14px}
h1{font-size:clamp(28px,4vw,40px);line-height:1.15;margin:12px 0}.report-subject{display:block;font-size:15px;color:var(--muted);font-weight:500}
.verdict{background:#17253d;color:#fff;border-radius:12px;padding:22px;margin-top:18px}.verdict h2{margin:0 0 8px}
.reading-note{color:var(--muted);font-size:13px}.tabs-shell{position:sticky;top:0;background:#fff;border-bottom:1px solid var(--line);z-index:2}
.tabs{display:flex;gap:4px;overflow-x:auto}.tab{border:0;background:none;padding:12px 10px;font:inherit;font-size:14px;cursor:pointer;border-bottom:2px solid transparent}
.tab[aria-selected=true]{border-bottom-color:var(--ink);font-weight:600}.tab-count{margin-left:6px;color:var(--muted);font-size:12px}
.tab-scroll{display:none}main{padding:24px 0 48px}.ui-metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
.ui-metric{border:1px solid var(--line);border-radius:10px;padding:14px}.ui-metric dt{font-size:13px;color:var(--muted)}.ui-metric dd{margin:4px 0 0;font-size:30px;font-weight:600}
.ui-metric small{display:block;font-size:12px;color:var(--muted);font-weight:400}.ui-verdict{font-size:20px;font-weight:600;margin:0}
.table-scroll{overflow-x:auto;margin-top:18px}table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:var(--paper);font-weight:500}details.finding{border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-top:14px}
details.finding summary{cursor:pointer;font-weight:600}.footer{border-top:1px solid var(--line);padding:20px 0;color:var(--muted);font-size:14px}
.start-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;margin-top:16px}.jump{display:block;text-align:left;width:100%;background:rgba(255,255,255,.08);color:#fff;border:1px solid rgba(255,255,255,.2);border-radius:8px;padding:10px 12px;font:inherit;font-size:14px;cursor:pointer}.jump strong{display:block;font-weight:600}.jump span{display:block;font-size:12px;opacity:.75;margin-top:2px}.score-help{border:1px solid var(--line);border-radius:50%;width:20px;height:20px;padding:0;background:#fff;font-size:12px;margin-left:6px;cursor:pointer;vertical-align:middle}.score-tooltip{max-width:280px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;font-size:13px;line-height:1.5}.ui-confidence,.panel-intro{color:var(--muted);font-size:14px}
@media(max-width:640px){.ui-metrics{grid-template-columns:repeat(2,1fr)}}
@media print{.tabs-shell,.toplinks{display:none}[role=tabpanel][hidden]{display:block!important}details.finding>*{display:block}}
"""

MINIMAL_JS = """(()=>{const t=[...document.querySelectorAll('[role=tab]')],p=[...document.querySelectorAll('[role=tabpanel]')];
function s(x){t.forEach(i=>i.setAttribute('aria-selected',String(i===x)));p.forEach(q=>q.hidden=q.id!==x.getAttribute('aria-controls'));}
t.forEach(x=>x.addEventListener('click',()=>s(x)));document.querySelectorAll('[data-jump]').forEach(b=>b.addEventListener('click',()=>{const f=document.getElementById(b.dataset.jump);s(t.find(x=>x.getAttribute('aria-controls')===f.closest('[role=tabpanel]').id));f.open=true;f.scrollIntoView();}));})();"""

MINIMAL_PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{{PAGE_TITLE}}</title><style>{{STYLE}}</style></head><body>
<header class="topline"><div class="wrap"><strong>kro-slop-ui</strong><nav class="toplinks">{{TOPLINKS}}</nav></div></header>
<div class="wrap hero"><div class="audit-meta"><span>Охват: {{SCOPE}}</span><span>{{DATE_LONG}}</span></div>
<h1><span class="report-subject">{{SITE_NAME}}</span>{{HEADLINE}}</h1><section class="verdict"><h2>{{VERDICT}}</h2><p>{{SUMMARY}}</p>{{ACTIONS_BLOCK}}</section>
<p class="reading-note">{{LIMITATIONS}}</p></div><div class="tabs-shell" id="research"><div class="wrap"><nav class="tabs" role="tablist">{{TABS}}</nav></div></div>
<main class="wrap" id="panels">{{PANELS}}</main><footer class="footer"><div class="wrap">{{FOOTER}}</div></footer><script>{{SCRIPT}}</script></body></html>"""


def find_studio(arg):
    for c in [arg, os.environ.get("WEBSITE_AUDIT_STUDIO_DIR"),
              str(Path.home() / "Documents/Pet-projects/website-audit-studio")]:
        if c and (Path(c) / "templates/report.html").exists():
            return Path(c)
    return None


def build(run: Path, studio: Path | None) -> str:
    r = parse_report((run / "report.md").read_text(encoding="utf-8"))
    sec = r["sections"]
    get = lambda *names: next((sec[n] for n in names if n in sec), [])

    # scores
    vals = {}
    if r["scores"]:
        hdr, rows = r["scores"][1], r["scores"][2]
        for label, key in METRICS:
            if label in hdr and rows:
                vals[key] = rows[0][hdr.index(label)].split("/")[0]
    cfg = {}
    if studio:
        try:
            cfg = json.loads((studio / "templates/config.json").read_text())
        except Exception:
            cfg = {}
    expl = {m["id"]: m["explanation"] for m in cfg.get("metrics", [])} or DEFAULT_EXPL
    metric_html = ""
    for label, key in METRICS:
        mid = f"score-help-ui-{key}"
        direction = "меньше — лучше" if key in ("slop", "template") else "больше — лучше"
        v = vals.get(key, "—")
        shown = f'{E(v)}<span class="kro-of">/100</span>' if str(v).strip().isdigit() else E(v)
        metric_html += (f'<div class="ui-metric"><dt>{E(label)}</dt><dd><span>{shown}</span>'
                        f'<button type="button" class="score-help" popovertarget="{mid}" aria-label="Как понимать оценку «{E(label)}»" aria-describedby="{mid}"><span aria-hidden="true">?</span></button>'
                        f'<span class="score-tooltip" id="{mid}" popover="auto" role="tooltip">{E(expl.get(key, DEFAULT_EXPL[key]))}</span><small>{direction}</small></dd></div>')
    meta = r["meta"]
    verdict = meta.get("Вердикт", "")
    confidence = {"high": "высокая", "medium": "средняя", "low": "низкая"}.get(meta.get("Уверенность", "").lower(), meta.get("Уверенность", ""))
    wave = meta.get("Волна", "—")

    shots = [b for b in get("Метод и ограничения") if b[0] == "img"]
    method_blocks = [b for b in get("Метод и ограничения") if b[0] != "img"]

    signs = get("Критерии шаблонности")
    u_tab = next((b for b in get("Уникальность") if b[0] == "table"), None)
    u_total = ""
    if u_tab and "Балл" in u_tab[1]:
        k = u_tab[1].index("Балл")
        pts = [int(r[k]) for r in u_tab[2] if k < len(r) and r[k].strip().isdigit()]
        if pts:
            u_total = f"<p><strong>Итого:</strong> {sum(pts)}/100.</p>"
    unique = get("Уникальность")
    craft = get("Ремесло")
    prov = get("Происхождение и стек (в баллы не входит)", "Происхождение и стек")
    top = get("Как уйти от шаблона")
    tech = get("Технические рекомендации")

    top_items = next((b[1] for b in top if b[0] == "list"), [])
    tech_note = next((b[1] for b in tech if b[0] == "quote"), "")
    tech_table = next((b for b in tech if b[0] == "table"), None)

    overview = (f'<section class="ui-assessment" aria-label="Сводная оценка UI"><p class="ui-verdict">{inline(verdict)}</p>'
                f'<p class="ui-confidence">Уверенность: {E(confidence.lower())} · Волна: {E(wave)}</p>'
                f'<dl class="ui-metrics">{metric_html}</dl></section>'
                + blocks_html(shots))
    fixes_panel = ""
    if top_items:
        fixes_panel += finding("top-fixes", "Как уйти от шаблона", f"{len(top_items)} главных изменений", "owner",
                               '<ol class="kro-list">' + "".join(f"<li>{inline(_clean(x))}.</li>" for x in top_items) + "</ol>", open_=True)
    if tech_table:
        fixes_panel += finding("tech-fixes", "Технические рекомендации", f"{len(tech_table[2])} пунктов по приоритету", "dev",
                               table_html(tech_table[1], tech_table[2]), open_=True)

    panels_spec = [
        ("overview", "Обзор", "Оценка UI на нейрослоп", "Сводные оценки, вердикт и снимки страницы.", overview, 0),
        ("signs", "Признаки", "Критерии шаблонности", "Каждый засчитанный признак и где он найден на странице.", blocks_html(signs), count_rows(signs)),
        ("unique", "Уникальность", "Уникальность", "Пять критериев, каждый от 0 до 20 баллов.", blocks_html(unique) + u_total, count_rows(unique)),
        ("craft", "Ремесло", "Ремесло", "Ошибки исполнения и штраф за каждую.", blocks_html(craft), count_rows(craft)),
        ("fixes", "Рекомендации", "Что исправить", "Направления, а не готовые решения: их проверяет агент или разработчик, который знает дизайн-систему проекта.", fixes_panel, len(top_items) + (len(tech_table[2]) if tech_table else 0)),
        ("method", "Метод", "Метод и происхождение", "Что запускалось, ограничения и следы стека (в баллы не входят).",
         blocks_html(method_blocks) + "<h3>Происхождение и стек</h3>" + blocks_html(prov), 0),
    ]
    tabs, panels = [], []
    for i, (tid, label, ttl, intro, body, n) in enumerate(panels_spec):
        tabs.append(f'<button class="tab" id="tab-{tid}" type="button" role="tab" aria-controls="panel-{tid}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{E(label)}'
                    + (f'<span class="tab-count" aria-hidden="true">{n}</span>' if n else "") + "</button>")
        toggle = '<button type="button" class="expand-all">Свернуть всё</button>' if tid == "fixes" and fixes_panel else ""
        panels.append(f'<section id="panel-{tid}" role="tabpanel" aria-labelledby="tab-{tid}"{" hidden" if i else ""}><div class="panel-heading"><div><h2>{E(ttl)}</h2>'
                      f'<p class="panel-intro">{E(intro)}</p></div>{toggle}</div><div class="kro-panel-body{" findings" if tid == "fixes" else ""}">{body}</div></section>')

    actions = "".join(f'<button class="jump" data-jump="top-fixes"><strong>{inline(short(x))}</strong><span>{inline(rest(x))}</span></button>' for x in top_items[:3])
    months = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
    date_long = r["date"]
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"]):
        y, mth, d = map(int, r["date"].split("-"))
        date_long = f"{d} {months[mth - 1]} {y}"
    summary = " ".join(r["summary"])
    site_url = r["target"] if r["target"].startswith("http") else ("https://" + r["target"] if re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", r["target"]) else "")
    limitations = "Экспертная оценка по внешнему виду, а не проверка того, как сделан сайт."
    values = {
        "PAGE_TITLE": E(f"{r['target']} — оценка UI"), "DESCRIPTION": E(summary[:300]), "SITE_NAME": E(r["target"]),
        "SITE_URL": E(site_url or "#"), "HEADLINE": "Оценка UI на нейрослоп и шаблонность", "SCOPE": "внешний вид: десктоп и мобильный",
        "DATE_ISO": E(r["date"]), "DATE_LONG": E(date_long), "LEAD": "Насколько внешний вид сайта состоит из решений по умолчанию — ИИ-генераторов или конструкторов — и насколько он свой. Каждый балл подкреплён признаком, местом и источником.",
        "VERDICT": inline(verdict), "SUMMARY": inline(summary), "ACTIONS": actions,
        "PRIORITY_COUNT": f"{min(3, len(top_items))} из {len(top_items)}", "PRIORITIES_HIDDEN": "" if top_items else " hidden",
        "VERDICT_CLASS": "" if top_items else " no-priorities", "LIMITATIONS": E(limitations),
        "TABS": "\n".join(tabs), "PANELS": "\n".join(panels), "DOWNLOAD_NAME": "report.md", "DEMO_NOTICE": "",
        "AUDIT_CONDUCT": "Сайт не изменялся, формы не отправлялись.",
    }
    if studio:
        values["STYLE"] = (studio / "templates/report.css").read_text() + EXTRA_CSS
        values["SCRIPT"] = (studio / "templates/report.js").read_text()
        agency = cfg.get("agency", {})
        for key, field in [("AGENCY_NAME", "name"), ("AGENCY_URL", "url"), ("ORDER_URL", "order_url"), ("ORDER_LABEL", "order_label"),
                           ("AGENCY_WORDMARK", "wordmark"), ("AGENCY_DESCRIPTOR", "descriptor"), ("AGENCY_MONOGRAM", "monogram")]:
            values[key] = E(agency.get(field, ""))
        page = (studio / "templates/report.html").read_text()
        page = re.sub(r"\{\{([A-Z_]+)\}\}", lambda mm: values.get(mm[1], ""), page)
        page = page.replace('href="audit.md"', 'href="report.md"').replace(">Скачать MD</a>", ">Скачать MD</a><button type=\"button\" class=\"kro-pdf\" onclick=\"window.print()\">Скачать PDF</button>")
        page = page.replace("Перейти к исследованию", "Перейти к оценке")
        return page
    values["STYLE"] = MINIMAL_CSS + EXTRA_CSS
    values["SCRIPT"] = MINIMAL_JS
    values["TOPLINKS"] = (f'<a href="{E(site_url)}" target="_blank" rel="noopener noreferrer">Сайт</a>' if site_url else "") + '<a href="report.md">MD</a><button type="button" class="kro-pdf" onclick="window.print()">PDF</button>'
    values["ACTIONS_BLOCK"] = f'<div class="start-list">{actions}</div>' if actions else ""
    values["FOOTER"] = 'Сделано скиллом <a href="https://github.com/grooownow/kro-slop-ui">kro-slop-ui</a>.'
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda mm: values.get(mm[1], ""), MINIMAL_PAGE)


def _clean(x):
    return re.sub(r"\s*\((?:[A-Z]\d{2}|U\d)(?:,\s*(?:[A-Z]\d{2}|U\d))*\)", "", x).strip().rstrip(".")


def short(x):
    x = _clean(x)
    return x.split(":")[0].strip() if ":" in x else x


def rest(x):
    x = _clean(x)
    return x.split(":", 1)[1].strip() if ":" in x else ""


def finding(fid, title, teaser, prio, body, open_=False):
    labels = {"owner": ("direction", "Для владельца сайта"), "dev": ("check", "Для разработчика")}
    k, lab = labels[prio]
    return (f'<details class="finding" id="{fid}"{" open" if open_ else ""}><summary><div><div class="summary-top"><span class="summary-title">{E(title)}</span>'
            f'<span class="badge badge-{k}">{lab}</span></div><p class="summary-teaser">{E(teaser)}</p></div>'
            f'<span class="toggle-mark" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12h14"/><path class="vertical-stroke" d="M12 5v14"/></svg></span></summary>'
            f'<div class="finding-body"><section class="part">{body}</section></div></details>')


def chrome():
    for c in [os.environ.get("CHROME_BIN"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")]:
        if c and Path(c).exists():
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--studio")
    ap.add_argument("--no-studio", action="store_true", help="use the built-in template even if a studio kit exists")
    a = ap.parse_args()
    run = Path(a.run).expanduser().resolve()
    if not (run / "report.md").exists():
        sys.exit(f"no report.md in {run}")
    studio = None if a.no_studio else find_studio(a.studio)
    (run / "report.html").write_text(build(run, studio), encoding="utf-8")
    print(f"html: {run / 'report.html'}  (template: {'Website Audit Studio ' + str(studio) if studio else 'built-in'})")
    if a.pdf:
        c = chrome()
        if not c:
            print("pdf: skipped — Chrome/Chromium not found (set CHROME_BIN)")
            return
        p = subprocess.run([c, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=4000",
                            f"--print-to-pdf={run / 'report.pdf'}", (run / "report.html").as_uri()], capture_output=True, text=True, timeout=120)
        print(f"pdf: {run / 'report.pdf'}" if (run / "report.pdf").exists() else f"pdf: failed ({p.returncode}) {p.stderr[-300:]}")


if __name__ == "__main__":
    main()
