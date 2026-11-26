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

## Calibration log

Append one line per run that taught something (site, scores, what was adjusted). Keep at most 15 lines; drop the oldest.

- 2026-11-26 linear.app — ai_points ≈ 9 (A07, A09, A13, A16, A17, A21, dark default) → Нейрослоп ≈ 27; Уникальность ≈ 79 (real product UI everywhere, real clients); Ремесло 84 → Авторский дизайн. An "original" that the patterns copy: specificity outweighs shared tells.
- 2026-11-26 a Lovable demo landing (AI email assistant) — ai_points 34 → 100/100; Уникальность 17; Ремесло 90 (first written 82: a scroll-reveal capture artifact was penalized, corrected) → Нейрослоп. Detector caught A02 (gradient word) the eye missed; the eye caught A01 (eyebrow chip) the detector missed — keep both passes. SPA: copy read from screenshots.
- 2026-11-26 a mobile app design in Pencil (6 of 31 screens) — ai_points 2 (A11) → 6; Уникальность 63; Ремесло 94 → Добротный стандарт. Design data overturned a visual A14 (7 radii, no shadows): always confirm uniformity claims with Pencil data. Operate surfaces score low on U2–U4 by nature; specificity lives in U1/U5.
- 2026-11-26 a real-estate landing for foreign buyers — ai_points 13 → 39; Уникальность 59; Ремесло 84 → Добротный стандарт · заметный ИИ-почерк (editorial). Led to: element-level dedupe (detector's hero-eyebrow-chip on a tracked-caps line = A11), generic tells no longer tagged «indigo», the AI-handwriting qualifier, A29/A30. Detector found 3 of 8 scored tells.
- 2026-11-26 a one-person studio site with a WebGL mascot — home: ai_points 7 → 21, Уникальность 69, Ремесло 80 → Авторский дизайн; a service page: 9 → 27, 48, 86 → Добротный стандарт. Full-page captures blanked scroll-reveal blocks on mobile — verified in a browser, no penalty (rule added to SKILL.md step 2). Added A31 (two-tone headline formula). Inner pages of a distinctive site can drop to template level: check one money page, not only the home.
- 2026-11-26 a long research-report page (generated read UI) — 15/15/62/86, Добротный стандарт. Read/report UI: repeated disclosures are not feature-card grids; plain blue does not establish A03; wp-content in an external PDF citation is not site provenance.
- 2026-11-26 Behance case study (fashion e-commerce app, 16 slides) — whole case 60/60/37/64 → Нейрослоп; app screens alone 12/12/37/86 → Добротный стандарт. Portfolio cases need two layers scored apart: AI-written case copy + stats strip + AI personas carried 16 of 20 points. Behance blocks curl (JS challenge): find image URLs in a real browser, download from the CDN, screenshot route.
- 2026-11-26 a B2B industrial-services site on a Bootstrap corporate theme — 24/42/53/56 → Шаблонная сборка. Detector saw only A17; slider, theme blocks, kickers, duplicated forms/services came from the eye. Dropped tight-leading (display heading) and gray-on-color (same elements as low-contrast) as double counts. Theme + specific content lands in the mixed bucket, not «Шаблон темы», because U stays >40.
- 2026-11-26 the same B2B site, an inner service page — 27/42/61/60 → Шаблонная сборка; home re-run 27/45/55/54 → Слабый авторский (craft 1 pt under the rule-4 line). Full-page capture showed a «300 x 300» lazy-load placeholder: verify in a browser before scoring C09/T01. Check detector font share per page before Q04 (PT Sans loaded but unused here).
- 2026-11-26 a Next.js user-generated ideas catalog — home 12/15/49/86, idea page 6/6/51/92 → Добротный стандарт. Empty cards and an empty hero in full-page captures were lazy images, verified in a browser. C04 on dashes in user-written titles and in Russian punctuation is a false positive, dropped. Users' screenshots in a gallery (someone else's gradient headline) are not the platform's A02.
