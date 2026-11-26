# Fix directions

Read before writing the report's «Технические рекомендации» section. One direction per pattern ID in patterns.md.

These are **directions, not decisions.** The report goes to an agent or developer who knows the project's design system; they decide whether and how to apply each item. So:

- Name *what* to change and *where*, and the direction of the change. Point at the project's own tokens and components ("the project's body text color token", "the existing secondary button") instead of inventing values, unless the site has no visible system — then give one neutral example value and label it an example.
- Never apply anything yourself. This skill does not edit the target.
- If a tell is the brand's deliberate choice (a pinned brief, a documented system), say "keep if intentional" instead of a fix.

Fix directions for the D family and several A/C/I items are adapted from the signs list of [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0. Changes: rephrased, merged into this catalog's IDs, made design-system-neutral.

## A — AI-default family

| ID | Fix direction |
|---|---|
| A01 | Remove the pill above the title; if it carries real news, make it a quiet text link |
| A02 | Solid text color for headings and numbers |
| A03 | Replace the violet/indigo accent with the brand's own; accent only where it means something |
| A04 | Remove glows, halos and radial washes; depth from surface steps and hairlines |
| A05 | Plain raised surfaces instead of blurred glass; keep blur only for real overlays |
| A06 | Drop the icon tiles above headings, or use inline icons from one set where they explain |
| A07 | Vary the grid: one lead item larger, the rest compact; or a list instead of cards |
| A08 | Replace round stats with sourced, specific numbers, or remove the strip |
| A09 | Remove decorative section numbering |
| A10 | Steps only if order matters; otherwise a plain explanation; real durations if kept |
| A11 | Sentence-case section labels at normal tracking, or none — the heading carries itself |
| A12 | Remove one-sided accent stripes; status via text or icon |
| A13 | Unwrap: containers only where they group or separate something real |
| A14 | Radius by component size from the system; shadow only on elevated layers |
| A15 | Either a hairline border or a shadow, not both; shadow tight and low |
| A16 | Plain background, or one product visual |
| A17 | A display face chosen for the brand; keep the default sans for UI text if it fits |
| A18 | Background tinted toward the brand's world instead of cream; serif italic only if the brand calls for it |
| A19 | Headline size from the type scale; tracking near zero |
| A20 | Introduce hierarchy: fewer sizes with bigger steps, varied section density |
| A21 | Static by default; motion only for state changes, one ease-out curve |
| A22 | Replace shape-assembled art with the product or one concrete image |
| A23 | Emoji → one line-icon set, or nothing |
| A24 | Left-align body text; centered only for short headings or a single CTA block |
| A25 | Pricing layout from the actual plans; highlight only if one plan is genuinely recommended |
| A26 | Show the real product UI, or remove the mock dashboard and decorative sparklines |
| A27 | Restyle components with the brand's tokens (radius, border, color, density) |
| A28 | One primary action per view, secondary styled as secondary; arrows only on links that navigate |
| A29 | Floating card only if it carries a real argument; otherwise remove |
| A30 | Merge duplicated sections or replace the second one with proof |
| A31 | Accent-colored headline tail once at most; plain headings elsewhere |

## D — App and dashboard UI

| ID | Fix direction |
|---|---|
| D01 | One line-icon set at one size and stroke in the text color, or no icons |
| D02 | Counts and plans as quiet text or a keycap; at most one quiet text badge per screen |
| D03 | Stat cards show the number, its label and its change; one chart where a trend matters |
| D04 | One or two series, muted grid, one highlight color; neutral steps for the rest |
| D05 | One main chart, compact stats, varied widths |
| D06 | One number format per metric type; tabular figures |
| D07 | Page or period as the title (`Overview · November`) |
| D08 | Plain statements; every change with its reference (`+12% vs last month`) |
| D09 | Spacing from the system's scale; one row height and one padding per list |
| D10 | Weights 400–500 with size for hierarchy; a few sizes from the scale |
| D11 | Remove ✨ and AI clichés; show what the AI actually produces |
| D12 | Product name as text plus a flat mark in one color |
| D13 | Real text in the page; images without baked-in text |
| D14 | Hover: color or surface step; press: tiny scale down; animate transform and opacity only |
| D15 | Short placeholders (`Search`); no trailing periods on labels and buttons |

## C — Copy

| ID | Fix direction |
|---|---|
| C01 | Replace buzzwords with what the product actually does |
| C02 | Rewrite aphoristic triads as one concrete sentence |
| C03 | State the claim directly, without "not just X — it's Y" |
| C04 | Fewer em dashes; commas, colons or two sentences |
| C05 | Source the number or remove it |
| C06 | Real names with permission, or remove the testimonial block |
| C07 | Headline that names the product's job for its audience, with its own nouns |
| C08 | Subtitle adds information instead of restating the title |
| C09 | Remove leftovers; real links; current year |
| C10 | Add specifics: clients, prices, limits, numbers, names |
| C11 | Vary the blocks by what each one has to say: different length, one concrete detail per card (a number, a case, a limit), drop cards that only restate the others |
| C12 | Cut the stock phrase and say the fact it stands in for (who, what, how long, for how much) |
| C13 | Statement headings that carry the answer («Ремонт за 14 дней с фиксированной сметой») instead of a question |
| C14 | Keep one adjective and prove it (a measurement, a guarantee, a comparison) |
| C15 | Replace the slogan with the concrete before/after it implies |
| C16 | Real reviews with name, role and a specific detail; varied length; link to the source (Google, Яндекс Карты, 2ГИС) where possible |

## I — Imagery

| ID | Fix direction |
|---|---|
| I01 | Real product, people or work; if illustration, one consistent style made for the brand |
| I02 | At least one real product screenshot or photo where the claim is made |
| I03 | Alt text that describes the actual image |

## T — Builder / theme template

| ID | Fix direction |
|---|---|
| T01 | Remove leftover demo content and sections |
| T02 | Replace carousel/jumbotron hero with one clear statement and one visual |
| T03 | Restyle stock blocks with the brand's tokens; drop blocks that do not serve the page |
| T04 | Real image or none; if text sits on a photo, a scrim that meets contrast |
| T05 | Replace stock people with real ones or with the product |
| T06 | Remove dated decoration (text shadows, bevels, clip art, sliders) |

## Q — Craft

| ID | Fix direction |
|---|---|
| Q01 | Fix the mobile layout at the reported width: overflow, overlap, navigation |
| Q02 | One focal point per first viewport: the offer and the primary action |
| Q03 | Align to the grid; spacing from the scale |
| Q04 | Reduce to the system's families and colors |
| Q05 | Replace low-quality images; one illustration style |
| Q06 | Scrim or solid band under text on images until contrast passes |
| Q07 | Design the missing state (empty, error, loading, focus) |
| Q08 | Fix copy errors and untranslated strings |

Detector quality findings (contrast, tiny text, line length, overflow…) carry their own fix in the finding's description; restate it with the element and the measured value.
