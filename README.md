# kro-slop-ui

An agent skill for **Claude Code** and **Codex** that scores how much a website or UI design looks like AI-generated "slop" (Claude Code / Codex / Lovable / v0 defaults), a builder or theme template, or a genuinely authored design — and shows the evidence behind every point.

## What you get

Four scores from 0 to 100, a verdict and a confidence level:

| Score | Better when | Meaning |
|---|---|---|
| AI slop | lower | how much of the look is model defaults |
| Template | lower | how much is default or template, AI or builder |
| Uniqueness | higher | how specific and owned the design is (five 0–20 criteria) |
| Craft | higher | execution quality, independent of style |

Verdicts: AI slop · Builder/theme template · Authored design · Weak authored · Solid standard · Templated mix, plus a "noticeable AI handwriting" note when a polished site is built on a recognizable AI style wave.

Every report has a criteria table (what was found and where), a craft table, provenance (stack, builder or AI-tool traces — reported, never scored), the top fixes, and the method and its limits.

The report ends with **technical recommendations**: a prioritized list of what to change and where, one line per finding. They are directions for your own agent or developer to check against your design system — the skill never edits the site.

## How it works

1. **Collect.** Screenshots at desktop and phone width, an automated anti-pattern detector, a fingerprint of the served HTML (stack, fonts), and the page's rendered text with copy hints: stock AI phrases, sibling cards written to the same template, question headings, adjective triplets, slogan antitheses.
2. **Look and read first.** The agent reviews the screenshots and reads the page text against a catalog of about 50 tells *before* reading detector output, so the machine does not anchor the judgment. In calibration runs the detector found only about a third of the tells; repeated card grids, duplicated sections, numbered steps or text over photos are only visible to the eye.
3. **Score.** Each element counts once; weights reflect how specific a tell is to AI defaults, not how ugly it is. Nothing is called slop on a single tell — only accumulation matters.
4. **Report.** A Markdown report in the user's language, rendered to an interactive HTML page (tabs: overview with scores and screenshots, signs, uniqueness, craft, recommendations, method) and optionally a PDF via headless Chrome: `python3 skills/kro-slop-ui/scripts/render_html.py <run dir> --pdf`.

The catalog covers landing pages and, separately, app and dashboard UI. It tracks style "waves": the indigo/purple-gradient default, dark neon, the newer "editorial" wave (cream background, italic serif display) that models drift to when told not to use Inter, and Codex-style grid backgrounds.

## Inputs

- A URL — public or `http://localhost:…` (full path, high confidence)
- A Pencil `.pen` design (strictly read-only: frames are exported to PNG and HTML and scanned; medium confidence)
- Screenshots (visual-only, low confidence)

## Requirements

- Python 3.10+ (standard library only)
- The [impeccable](https://github.com/pbakaus/impeccable) skill installed for the same assistant — its CLI provides the screenshots and the detector. It is a separate project under its own license (Apache 2.0) and is not bundled here. Without it the skill falls back to a visual-only review and says so.
- Chrome or Chromium (used by impeccable)
- For `.pen` files: the Pencil desktop app and its MCP server

## Install

```bash
git clone https://github.com/grooownow/kro-slop-ui.git
cd kro-slop-ui
python3 install.py --target both     # or: claude | codex
```

By default the installer symlinks `skills/kro-slop-ui` into `~/.claude/skills/` and `${CODEX_HOME:-~/.codex}/skills/`, so `git pull` updates every install. `--mode copy` copies instead; `--dry-run` shows what would happen.

Then ask: `/kro-slop-ui https://example.com` in Claude Code, or `$kro-slop-ui https://example.com` in Codex — or simply "does this site look AI-generated?".

**Codex sandbox:** the scan launches a headless browser, which the default Codex sandbox blocks. Approve the command when Codex asks, or allow just this skill's commands in `~/.codex/rules/default.rules`:

```text
prefix_rule(pattern=["python3", "<HOME>/.codex/skills/kro-slop-ui/scripts/scan_url.py"], decision="allow")
prefix_rule(pattern=["python3", "<HOME>/.codex/skills/kro-slop-ui/scripts/copy_scan.py"], decision="allow")
```

## Reports

Reports are written to `skills/kro-slop-ui/history/<date>-<site>/` (ignored by git) and pruned automatically to the newest 30 runs and 90 days. Set `KRO_SLOP_UI_HISTORY` to write elsewhere.

## Sources

The catalog combines public observations: Anthropic's write-up on "distributional convergence" in frontend design, Adrian Krebs's count of 15 patterns across 500 Show HN sites, the pixelslop pattern catalog, the impeccable detector's rule set, the signs list of [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky, and design commentary from Skillbox, Built In, UX Collective and others — plus calibration on real sites. Treat scores as expert judgement backed by evidence, not as proof of how a site was made.

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Free for personal, research, educational and other noncommercial use; commercial use is not permitted.

The app and dashboard tells (D family) and part of the fix directions are adapted from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); they were rephrased, regrouped into this catalog's IDs and given scoring weights.

---

### По-русски

Скилл для Claude Code и Codex: оценивает, насколько сайт или макет похож на «нейрослоп» (дефолты ИИ-генераторов), на шаблон конструктора или на авторский дизайн. Даёт четыре оценки (нейрослоп и шаблонность — чем меньше, тем лучше; уникальность и ремесло — чем больше, тем лучше), вердикт и таблицу признаков: что найдено, где и кем. В конце — список технических рекомендаций для вашего агента или разработчика; сам скилл сайт не правит. Отчёт пишется на языке пользователя. Нужен установленный скилл impeccable. Лицензия некоммерческая.
