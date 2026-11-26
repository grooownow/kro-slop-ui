# Scoring

Four scores, 0–100, plus a verdict and a confidence level. Every number must trace back to rows in the criteria table of the report.

## 1. Points from patterns

Go through patterns.md. For each pattern ID you saw (visual review) or the detector reported (`summary.json → detector.slop`), take the **max** of your weight and the detector's points — never add both. Split the sum by family:

- `ai_points` — A, D, C, I families
- `builder_points` — T family

Cap any single ID at its weight, however many times it appears.

## 2. The four scores

| Score | Formula | Reads as |
|---|---|---|
| **Нейрослоп** (AI defaults) | `min(100, ai_points × 3)` | how much of the look is model defaults |
| **Шаблонность** (all templates) | `min(100, (ai_points + builder_points) × 3)` | how much is default/template, whatever the source |
| **Уникальность** | sum of U1–U5 below | how specific and owned the design is |
| **Ремесло** | `100 − detector.quality_penalty − Σ Q penalties`, floor 0 | execution quality, independent of style |

Bands for Нейрослоп / Шаблонность: 0–20 clean · 21–45 some defaults · 46–70 heavily default · 71–100 defaults with no rework.
Bands for Ремесло: 85+ excellent · 70–84 good · 50–69 mediocre · <50 weak.

**Detector quality findings:** keep `quality_penalty` as computed, but you may drop a rule you can see is a false positive (e.g. contrast on a decorative disabled label). Name each dropped rule and why in the report, and subtract its penalty.

## 3. Uniqueness rubric (U1–U5, 0–20 each)

Judge from the screenshots before reading detector output.

| | Criterion | 0–5 | 6–10 | 11–15 | 16–20 |
|---|---|---|---|---|---|
| U1 | **Cover-the-logo test**: can you tell whose product/what business this is? | Any SaaS fits | Category guessable | Product guessable | Unmistakable |
| U2 | **Palette** | Framework default / AI palette | Default with one custom accent | Own palette, coherent | Distinctive, carries the brand |
| U3 | **Typography** | Default font, flat scale | Trendy pick, default scale | Chosen pairing, real hierarchy | Type is part of the identity |
| U4 | **Composition** | Centered stack of identical sections | Minor variations | Asymmetry, rhythm, density changes | Structure invented for this content |
| U5 | **Content & imagery** | Placeholders, AI art, round stats | Generic stock / generic claims | Real product, real facts | Specific, verifiable, memorable |

Sanity check: Уникальность above 50 with Нейрослоп above 60 is unusual — re-look before reporting it.

## 4. Verdict (first rule that matches)

1. **Нейрослоп** — Нейрослоп ≥ 55, `ai_points ≥ 2 × builder_points`, Уникальность < 40.
2. **Шаблон конструктора / темы** — Шаблонность ≥ 45 and the T family dominates, or builder provenance with Уникальность < 40.
3. **Авторский дизайн** — Уникальность ≥ 65 and Ремесло ≥ 70.
4. **Слабый авторский** — Уникальность ≥ 35 and Ремесло < 55 (decisions exist, execution fails).
5. **Добротный стандарт** — Ремесло ≥ 70 (competent, conventional, nothing to be ashamed of).
6. **Шаблонная сборка (смешанный случай)** — anything else; say what the mix is (e.g. AI output hand-patched, theme restyled by AI).

**AI handwriting qualifier.** When the verdict is 3–6 but Нейрослоп is 30–54, append «· заметный ИИ-почерк (<wave>)» to the verdict. A polished, content-specific site built on a recognizable AI wave is not slop, but the reader should see that its look is borrowed.

Add the dominant **wave** when Нейрослоп ≥ 30 (`summary.json → waves` plus your own A-family hits).

## 5. Confidence

High / Medium / Low per mechanisms.md. Low confidence: say which scores are estimates (Ремесло without detector is visual only).

## Calibration lessons

General lessons from past runs, with no site names. Per-run notes (site, scores, what was adjusted) go to `references/calibration.local.md`, which is gitignored: never put a site name, URL, client or score of a real run into this file or any other tracked file. When a local note yields a rule that holds beyond one site, add it here in general form.

- A well-known original can share many tells with its imitators: specificity (real product UI, real clients, real content) outweighs shared tells.
- Keep both passes: the detector and the eye each catch tells the other misses (e.g. a gradient word vs an eyebrow chip).
- One element counts once: a detector hit and your own ID on the same element merge into the more accurate ID.
- Confirm uniformity claims (radii, shadows, spacing) with design data when it exists; screenshots overstate uniformity.
- Operate surfaces (apps, dashboards) score low on U2–U4 by nature; their specificity lives in U1 and U5.
- Full-page captures can blank scroll-reveal blocks, show lazy-load placeholders or empty heroes: verify in a real browser before any penalty.
- Inner pages of a distinctive site can fall to template level: check at least one money page, not only the home page.
- Reading and report UIs: repeated disclosures are not feature-card grids; a plain blue accent alone does not establish A03; asset paths inside external citations are not the site's provenance.
- Portfolio case studies have two layers: score the case copy and the product screens separately.
- A theme with specific content lands in the mixed verdict while Уникальность stays above 40, not in «Шаблон темы».
- Check the detector's per-page font share before Q04: a loaded font may be unused.
- Dashes in user-generated titles and normal Russian punctuation are not C04; screenshots of other people's UI inside a gallery are not the platform's tells.
- Some hosts block curl with a JS challenge: collect image URLs in a real browser and use the screenshot route.
