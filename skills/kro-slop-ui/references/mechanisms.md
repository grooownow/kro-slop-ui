# Mechanisms: why AI UI converges, and how to tell it apart

Use this to write the "why" part of a report and to avoid false verdicts.

## Why it happens

1. **Distributional convergence.** Asked for "a landing page" with no direction, a model samples the most probable design: the average of its training data. Anthropic's own write-up (Nov 2025) names the result: Inter, purple gradients on white, minimal motion. The output is fluent and correct, and belongs to no one.
2. **Shared defaults in the stack.** Most public React code is Tailwind + shadcn/ui + Radix + Lucide. Their defaults (indigo-500, `rounded-lg`, gray borders, Inter/Geist via next/font) become the model's defaults. Tailwind UI and Vercel templates are over-represented.
3. **Feedback loop.** Vibe-coded sites are published, scraped, and train the next models; the median gets stronger.
4. **Ban → next favorite.** Telling a model "not Inter, not purple" moves it to the next-most-likely choice (Space Grotesk; then cream + italic serif). That is why tells come in waves (see patterns.md) and why a single font or color never proves anything.
5. **No brief, no content.** The model knows only what the prompt said about the business, so it fills gaps with generic claims, round numbers and placeholder people. Copy often gives a site away faster than visuals.
6. **Desktop-first, happy-path.** Generated layouts look right at the size they were checked at and with demo text; they break on mobile, with long strings, and have no empty/error/loading states.

## Three things that look alike

| | Neural slop (AI defaults) | Template (builder/theme) | Weak authored (human) |
|---|---|---|---|
| Craft | Clean, even, consistent | Clean but dated or block-like | Uneven: spacing by eye, misalignment |
| Decisions | Almost none — defaults | Chosen from a catalog, lightly edited | Many, some bad |
| Era feel | 2024–2026 | Bootstrap/Tilda/WordPress era or builder trend | Any; often older |
| Typical tells | A/C families, gradients, eyebrow chip, icon tiles | T family, demo content, stock photo heroes | Q family, 3–5 fonts, loud colors |
| Copy | Fluent, empty, round numbers | Theme placeholders or real but plain | Clumsy but specific to the business |
| Provenance | Tailwind/shadcn/Lucide; Lovable/v0/Bolt traces; *.vercel.app | `generator` meta, builder CDN/badge | Anything |
| Fix | Add direction and real content | Customize beyond the theme | Learn craft basics |

**Good design** (by anyone): decisions you can explain, a clear focal point, rhythm with intentional variation, its own palette/type, real content. The test: cover the logo — can you still tell whose product this is?

Mixed cases are common: AI-generated then hand-patched (clean defaults + a few crooked fixes), or a template restyled with AI. Name the mix instead of forcing one label.

## False positives — do not count as slop

- A single default (Inter, dark mode, cards, a centered hero) is a legitimate choice. Only accumulation matters.
- The originals: Linear, Vercel, Stripe, Raycast and similar systems are where many patterns came from. Their sites are dense with specific product content and precise craft; judge specificity, not resemblance.
- Developer tools, docs and dashboards legitimately look restrained and conventional (Operate/Read surfaces). Score specificity in details, not in spectacle.
- A brief that explicitly asked for a trend (e.g. "editorial serif on cream") earns it — if the brief is known.
- Copy that is uniform by nature: spec tables, pricing tiers, FAQ answers, legal text, product listings, UGC. Translated sites inherit a translator's cadence; a human copywriter can also write clichés — C11–C16 count only next to other tells.
- Over-decoration to "not look AI" is also a failure of taste, but a different one: report it as craft/judgment, not as slop.

## Confidence

- **High:** URL with screenshots + detector at 2 viewports + fingerprint.
- **Medium:** Pencil frame (design data and render, no live DOM, no copy context beyond the frame), or a SPA where served HTML was thin.
- **Low:** screenshot only — visual and visible copy only; no detector, no provenance, no mobile unless provided.

## Sources

- Anthropic, "Improving frontend design through Skills" — claude.com/blog/improving-frontend-design-through-skills
- Adrian Krebs, 15 patterns on 500 Show HN sites (via GIGAZINE, 2026-04-23)
- pixelslop AI Slop Pattern Catalog (thresholds, CLEAN/MILD/SLOPPY/TERMINAL bands)
- Laith0003/ux-skill wiki, "How to detect AI slop in your design"
- Skillbox, «Дизайн за один промпт: 6 признаков…» (asymmetric grids, line-height, "can each decision be explained")
- Built In, "AI Makes Bad Design Look Good Enough" (the cover-the-logo test)
- dev.to/alanwest, Tailwind indigo-500 as the root default
- impeccable detector rule catalog (`impeccable detect --list-rules`)
