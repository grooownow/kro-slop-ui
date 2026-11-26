---
name: kro-slop-ui
description: Score how much a UI is AI-generated "slop" (Claude Code / Codex / Lovable / v0 defaults), a builder/theme template, or a unique authored design — with four 0–100 scores (Нейрослоп, Шаблонность, Уникальность, Ремесло), a verdict, and a table of the criteria and evidence behind every point. Input is a website URL (public or localhost), a Pencil .pen design frame, or a screenshot. Use when the user asks «это нейрослоп?», «проверь сайт/макет на шаблонность», «насколько уникальный дизайн», «оцени дизайн на ИИ-шаблонность», "slop check", "does this look AI-generated", or invokes /kro-slop-ui (Claude Code) or $kro-slop-ui (Codex). Diagnoses only: it ends with a list of technical recommendations for the user's own agent or developer and never edits the target.
---

# kro-slop-ui

Assess the outward design of a UI, not its code quality. Nearly every judgment here is a heuristic: show the evidence, count accumulation, never call something slop on one tell.

Reply and write the report in the user's language. The templates below are in Russian; translate headings, verdicts and score names when the user writes in another language (Нейрослоп = AI slop, Шаблонность = Template, Уникальность = Uniqueness, Ремесло = Craft; verdicts: Нейрослоп = AI slop, Шаблон конструктора / темы = Builder/theme template, Авторский дизайн = Authored design, Слабый авторский = Weak authored, Добротный стандарт = Solid standard, Шаблонная сборка = Templated mix; «заметный ИИ-почерк» = noticeable AI handwriting).

## Knowledge (read when the step says so)

- [references/patterns.md](references/patterns.md) — the catalog: pattern IDs, weights, detector rule mapping, waves. Read before the visual review.
- [references/scoring.md](references/scoring.md) — formulas, uniqueness rubric, verdict rules. Read before scoring.
- [references/mechanisms.md](references/mechanisms.md) — why AI UI converges, slop vs template vs weak authored, false positives, confidence. Read before writing the verdict.
- [references/fixes.md](references/fixes.md) — a fix direction for every pattern ID. Read before writing «Технические рекомендации».
- [references/pencil.md](references/pencil.md) — the read-only Pencil path. Read only for .pen input.

## Runner notes (Claude Code and Codex)

- `<skill-dir>` = the folder holding this file: `~/.claude/skills/kro-slop-ui` (Claude Code) or `~/.codex/skills/kro-slop-ui` (Codex) — the same folder via a link. Substitute the absolute path in every command; shell variables do not survive between calls.
- Reports go to `<skill-dir>/history/<date-time>-<slug>/`. If that is not writable (Codex sandbox), the scripts fall back to a private per-user `$TMPDIR/kro-slop-ui-history-<uid>/`; `KRO_SLOP_UI_HISTORY` overrides both. The scan prints the run dir it used — use that.
- The scan opens a headless browser and the network (impeccable `shot`/`detect`). In a sandboxed runner, request permission for that command rather than skipping it; if it is refused, continue visual-only and say so.
- "Look at a screenshot" = open the PNG with your image-viewing tool (Read in Claude Code, view_image in Codex).
- Pencil tools are the Pencil MCP server's `get_app_state`, `execute`, `read_skill` (named `mcp__pencil__*` in Claude Code).
- A calling skill (e.g. rank-in-ai-seo) may pass a page URL and ask for a copy of `report.md`; the steps are the same.

## Route by input

- **URL** (incl. `http://localhost:…`) → full path below. Confidence High.
- **.pen file / "мой макет в Pencil"** → create a run (`history.py new <file-name>`), then follow pencil.md instead of steps 1 and 3; steps 2, 4–7 apply. `copy.md` comes from the html-css export (pencil.md step 5). Confidence Medium.
- **Screenshot(s)** → `history.py new <name>`, copy the images into `<run>/shots/`, skip steps 1 and 3. Tell the user once that this is a visual-only, lower-confidence report (no detector, no mobile, no provenance). Read the copy from the images for the C family. Confidence Low.

## Steps (URL)

**1. Collect.**
```bash
python3 <skill-dir>/scripts/scan_url.py "<url>"
```
Takes ~30 s. It creates the run dir and prints only what was collected — not the findings. Besides screenshots and the detector it renders the page in headless Chrome and writes `copy.md`, the page's visible text in reading order. If impeccable is missing or a step failed, continue with what exists and record it under «Метод и ограничения».

**2. Visual review first — before reading any detector output.** The detector anchors judgment, so look with your own eyes first. Read patterns.md, then look at `shots/1280x800.png`, `shots/390x844.png` and the full-page captures in `shots-full/`. Write `<run>/visual.md`: pattern IDs you see (with where), Q-family craft problems, and U1–U5 scores with one-line reasons. Do not open `detect-*.json`, `copy.json` or `summary.json` before this file exists.

   **Read the copy, not only the pictures.** Read `copy.md` end to end (it is plain text, no verdicts) and add a «Тексты» part to visual.md with the C-family tells you find, quoting the phrase and naming the block. Look for: stock phrases (C12) and buzzwords (C01); the same paragraph skeleton repeated across cards or sections — equal length, same sentence count, same build, texts you could swap between cards without anyone noticing (C11); question headings (C13); adjective triplets (C14); «Меньше X — больше Y» slogans (C15); testimonials in one voice (C16); empty headlines and subtitles that restate them (C07, C08); no specifics anywhere (C10). If `copy.md` says there is almost no text, read the copy from the screenshots.

   Capture artifacts: full-page captures do not trigger scroll-reveal animations and keep overlays. Ignore cookie/consent banners and chat widgets. Before any Q penalty for a blank, faded or overlapping block, scroll it into view in a real browser (any browser tool) and look again; if you cannot, list it as unverified with no penalty.

**3. Machine evidence.**
```bash
python3 <skill-dir>/scripts/summarize.py <run>
```
Read `summary.json`: detector slop patterns with points and waves, quality findings with penalties, provenance (builder / AI-tool traces, host), stack, copy flags, and `copy` — the copy-scan hints: `uniform_groups` (sibling blocks with word counts, their spread `body_words_cv`, sentence counts; `uniform` = near-identical build), `phrasebook`, `question_headings`, `adjective_triplets`, `antithesis`, `buzzwords`, `rhythm`. These are hints: confirm each against `copy.md` before scoring (patterns.md, notes under family C). `fingerprint.thin_html` true only means the served HTML is empty; `copy` comes from the rendered page and still has the text.

**4. Merge and score** per scoring.md. Each element counts once: same ID from you and the detector → max weight; the same element under two different IDs → keep the accurate one. Note where the detector caught something you missed and where it is a false positive. The detector does not see repeated-card grids, numbered steps, centering, duplicated sections or text over photos — those come only from your pass. Copy tells C11–C16 come from your reading of `copy.md`, helped by the copy-scan hints.

**5. Verdict** per scoring.md §4, checked against mechanisms.md (false positives, mixed cases). Name the dominant wave if Нейрослоп ≥ 30.

**6. Write `<run>/report.md`** using the template below, then reply in chat (format below).

   Then render it for reading and sharing:
   ```bash
   python3 <skill-dir>/scripts/render_html.py <run> [--pdf]
   ```
   Writes `report.html` (tabs: overview with scores and screenshots, signs, uniqueness, craft, recommendations, method) and, with `--pdf`, `report.pdf` via headless Chrome. If a Website Audit Studio kit is present (`$WEBSITE_AUDIT_STUDIO_DIR`), its design and agency footer are reused; otherwise a built-in template. Mention both paths in the chat reply. Keep report.md in the fixed template shape — the renderer parses its headings and tables.

**7. Housekeeping.**
```bash
python3 <skill-dir>/scripts/history.py clean
```
Keeps the newest 30 runs and nothing older than 90 days. If a run taught something about calibration, add one line to `references/calibration.local.md` (gitignored, private: site names and scores stay there). Move a lesson into «Calibration lessons» in scoring.md only in general form, without the site.

## Report template (`report.md`)

```markdown
# Оценка UI: <target> — <YYYY-MM-DD>

**Вердикт:** <one of six> · **Волна:** <if any> · **Уверенность:** <High/Medium/Low>

| Нейрослоп | Шаблонность | Уникальность | Ремесло |
|---|---|---|---|
| NN/100 | NN/100 | NN/100 | NN/100 |
| ↓ меньше — лучше | ↓ меньше — лучше | ↑ больше — лучше | ↑ больше — лучше |

<3–5 sentences: what this is, the strongest evidence, what would change the verdict.>

## Критерии шаблонности
| ID | Признак | Где найдено | Баллы |
|---|---|---|---|
<one row per pattern ID that scored. Who found it (eye, detector, code) stays in visual.md/summary.json, not in the report>
**Итого:** N баллов шаблонности → Нейрослоп NN/100, Шаблонность NN/100.
<the ai/builder split and the ×3 arithmetic stay in your working files, not in the report>

## Уникальность
| | Критерий | Балл | Почему |
|---|---|---|---|
<U1–U5>

## Ремесло
| Проблема | Штраф |
|---|---|
<detector quality rules (kept) + Q rows; penalty as −N. No source column, no dropped false positives, no capture notes — those stay in visual.md>
**Итого:** NN/100.

## Происхождение и стек (в баллы не входит)
<builder / AI-tool traces, host, stack, fonts — or "следов нет">

## Как уйти от шаблона
<3–5 concrete changes ranked by impact, tied to the rows above>

## Метод и ограничения
<what ran (viewports, detector, fingerprint, Pencil frames), what failed or was skipped, confidence and why>

![desktop](shots/1280x800.png) ![mobile](shots/390x844.png)

## Технические рекомендации
> Это список направлений, а не готовых решений. Его проверяет агент или разработчик, который знает дизайн-систему проекта: что применить, как и применять ли вообще. Автоматически ничего не правится.

| # | Что изменить | Где | Признак | Приоритет |
|---|---|---|---|---|
<one row per scored pattern and kept craft finding, from fixes.md (Признак = the pattern ID, or the problem name for craft items, without «детектор»): the direction applied to this site's element (selector, block, page, measured value). Priority: P1 = carries the verdict or breaks use (contrast, mobile), P2 = visible template tell, P3 = polish. Order P1 → P3. «keep if intentional» where it may be a brand decision.>
```

## Chat reply

Short, in the user's language: verdict + the four scores on one line, confidence, the 3–5 heaviest pieces of evidence, the clickable path to `report.md`. Do not paste the full report.

## Rules

- Never call a site slop from a single tell or from the stack alone (Tailwind/shadcn/Next are neutral). Provenance is reported, not scored.
- Do not open the target's forms, log in, or click anything beyond what scrolling/screenshots need.
- Pencil input is strictly read-only (see pencil.md).
- Never edit the target, even when asked to «fix» from inside this skill: the output is the «Технические рекомендации» list. Applying it is a separate task for the user's own agent, which must reconcile each item with the project's design system and decisions.
