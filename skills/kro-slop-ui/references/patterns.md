# Pattern catalog

Every tell has an ID, a weight (template points: 3 strong, 2 medium, 1 weak) and, where one exists, the impeccable detector rule that catches it (`det:`). Count each **element** once: when you and the detector name the same element — even under different IDs (e.g. a tracked-caps line above the h1 is your A11, the detector's hero-eyebrow-chip) — keep the ID that describes it accurately and its weight.

Weights reflect how specific the tell is to AI defaults, not how ugly it is. Prevalence figures: Adrian Krebs, 500 Show HN sites, 2026 (via GIGAZINE).

Contents: A — AI-default family · D — app and dashboard UI · C — copy · I — imagery · T — builder/theme template family · Q — craft problems · Waves

Every ID has a matching fix direction in fixes.md.

## A — AI-default family (visual)

| ID | Tell | W | det | How to see it |
|---|---|---|---|---|
| A01 | Pill/capsule badge above the hero title ("✨ New: …", "Now in beta") | 3 | hero-eyebrow-chip | First viewport; prevalence ~5% but very specific |
| A02 | Gradient text in headline or stat numbers | 3 | gradient-text | `background-clip:text`; 28% had gradients in bg/title |
| A03 | Indigo/violet/purple→blue palette, purple CTA (`#7c3aed→#3b82f6`, `indigo-500→purple-600`) | 3 | ai-color-palette | Purple CTA in ~11% |
| A04 | Dark-by-default page (#0a0a0a–#1a1a1a) with neon glow, cyan (#00d4ff) accents, radial halos/spotlights | 2 | dark-glow, radial-halo, radial-spotlight-glow | "Always dark" ~20% |
| A05 | Glassmorphism: blurred translucent panels on many elements | 2 | — | `backdrop-filter` on 3+ elements; ~17% |
| A06 | Icon in a tinted tile/circle stacked above every feature heading | 3 | icon-tile-stack | ~20% have 3/6 identical icon cards |
| A07 | Row of 3 (or 6) identical cards, equal size, same inner structure | 2 | — | No large+small variation |
| A08 | Hero stats strip: "10,000+ users · 99.9% uptime · 24/7" | 3 | — | ~12% |
| A09 | Tiny numbered section labels ("01 — Features") | 2 | numbered-section-labels | |
| A10 | "How it works" in exactly 3 numbered steps | 1 | — | ~9% |
| A11 | Uppercase letter-spaced kicker above each section heading (FEATURES, PRICING) | 2 | kicker-above-heading | ~10–20% |
| A12 | One-sided colored accent stripe on cards (top/left ≥3px) | 2 | side-tab, border-accent-on-rounded | ~13% |
| A13 | Cards nested in cards; everything wrapped in a card | 2 | nested-cards | |
| A14 | Same radius (8–16px, `rounded-2xl`) + same soft shadow on every box | 1 | — | |
| A15 | Hairline border + wide soft shadow on cards | 2 | gpt-thin-border-wide-shadow | detector attributes it to GPT/Codex output |
| A16 | Decorative grid-line / dot / stripe background | 2 | codex-grid-background, repeating-stripes-gradient | Codex signature |
| A17 | Default font as display face: Inter, Geist, Roboto, system-ui; or the next-most-likely set: Space Grotesk, Plus Jakarta Sans, Syne | 1 | overused-font | ~16% for the "trendy" set |
| A18 | Cream/beige background + italic serif display (Instrument Serif, Fraunces) | 2 | cream-palette, italic-serif-display | "editorial" wave, see Waves |
| A19 | Oversized hero headline with crushed tracking | 1 | oversized-h1, extreme-negative-tracking | |
| A20 | Flat type hierarchy, one spacing value everywhere, every section the same height | 1 | flat-type-hierarchy, monotonous-spacing | Also an amateur trait: weight low |
| A21 | Decorative motion: pulsing "live" dot, blinking cursor, bounce easing, logo marquee, same fade-in on every block | 1–2 | pulsing-dot (2), blinking-cursor (2), bounce-easing, marquee | |
| A22 | Illustration assembled from CSS shapes / gradient blobs | 2 | shape-assembled-illustration | |
| A23 | Emoji doing the job of icons (🚀 ✨ ⚡), esp. in nav or features | 1 | — | ~4% |
| A24 | Everything centered, including long text | 1 | — | ~24% centered titles |
| A25 | Three pricing tiers, middle one "Most popular" highlighted | 1 | — | own observation |
| A26 | Fake product UI: dashboard mock with metric cards, donut chart top-right, decorative sparklines | 2 | — | |
| A27 | shadcn/ui components visibly untouched (default radius, gray borders, default buttons/dropdowns) | 2 | — | ~24% |
| A28 | Every button primary; arrow "→" on every CTA | 1 | — | |
| A29 | Floating info/stat card overlapping the hero image (price, "Example", metric) | 1 | — | own observation; count only when the card's content is decorative or generic |
| A30 | Same content shown twice under different headings (services ↔ "why us" / "how we protect") | 1 | — | filler sections; counts as C08 if it is copy-level |
| A31 | Every section headline two-tone: plain start + accent-colored tail ("Work you can *inspect.*") | 1 | — | own observation; once in the hero is a choice, on every section it is a formula |

## D — App and dashboard UI

Tells specific to product interfaces (dashboards, admin, app screens), where the A family under-detects. Adapted from the signs list of [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0), regrouped and weighted for scoring.

| ID | Tell | W | det |
|---|---|---|---|
| D01 | Emoji as nav icons, status or label decoration (🏠 📥 🚀 💰 ⚠️) | 2 | — |
| D02 | Glowing pills for counts, plans, shortcuts or status; `PRO` / `New ✨` / `Beta 🚀` badges everywhere | 2 | — |
| D03 | A sparkline or mini-bar chart on every stat card | 2 | — |
| D04 | Rainbow, glowing or pill-shaped chart bars; every series in a shade of the accent so nothing leads | 2 | — |
| D05 | Equal cards side by side, each with the same chart or layout | 2 | — |
| D06 | Mixed number formats on one screen (`$48,210` next to `$124,860.40`, `07`), no tabular figures | 1 | — |
| D07 | Greeting headline instead of a title («Welcome back, Damir! 👋») | 2 | — |
| D08 | Exclamation marks and changes without a reference («+12%!!», «3 less!!») | 2 | — |
| D09 | Arbitrary spacing values (`mt-[13px]`, `h-[31px]`), rows of one list with different heights or paddings | 1 | — |
| D10 | Headings at weight 800–900; many sizes and weights on one screen | 1 | flat-type-hierarchy (partly) |
| D11 | ✨ sparkle next to anything AI; stock robots, glowing brains, circuit lines as AI imagery | 2 | — |
| D12 | Logo as a gradient tile with a sparkle, a glossy orb or a glowing dot | 2 | — |
| D13 | Text, fake buttons or a fake logo baked into an image | 1 | — |
| D14 | `transition-all` + `hover:scale` on every card and button; animating width/height/top/left | 1 | — |
| D15 | Wordy placeholders («Search anything…»), trailing periods on buttons and labels | 1 | — |

## C — Copy

| ID | Tell | W | det |
|---|---|---|---|
| C01 | Buzzwords: seamless, unlock, supercharge, empower, streamline, cutting-edge; RU: «раскройте потенциал», «на новый уровень», «всё в одном», «бесшовный» | 2 | marketing-buzzword |
| C02 | Aphoristic cadence, triads: «Быстро. Просто. Надёжно.», "Build. Ship. Scale." | 2 | aphoristic-cadence |
| C03 | Theater framing: "Not just X — it's Y", «Это не просто X — это Y» | 2 | theater-slop-phrase |
| C04 | Em-dash overuse | 1 | em-dash-overuse |
| C05 | Round, unsourced stats (47%, 10,000+, 99.9%) | 2 | — (fingerprint `stats_like`) |
| C06 | Placeholder people/brands: Sarah Johnson, Michael Chen, Acme, Globex, TechCorp | 3 | — (fingerprint) |
| C07 | Empty headline: "Build the future of work", "Scale without limits", "Your all-in-one platform" | 2 | — |
| C08 | Subtitle restates the title | 1 | — |
| C09 | Leftovers: Lorem ipsum, Coming soon, [Insert…], `href="#"`, last year's © | 2 | — (fingerprint) |
| C10 | Nothing specific anywhere: no real clients, prices, limits, numbers, names | 2 | — |
| C11 | Same paragraph skeleton in sibling blocks: cards/sections whose texts have near-equal length, the same sentence count and the same build (claim → benefit → reassurance), often the same first word | 2 | — (copy-scan `uniform_groups`) |
| C12 | AI phrasebook: «в современном мире», «мы понимаем, как важно», «комплексный/индивидуальный подход», «играет ключевую роль», «погрузитесь в», «надёжный партнёр», «широкий спектр»; EN "in today's fast-paced world", delve, tailored, robust, unleash, "harness the power", "whether you're…", "look no further", "peace of mind" | 2 | — (copy-scan `phrasebook`) |
| C13 | Question headings as section titles: «Почему выбирают нас?», «Готовы начать?», "Why choose us?", "Ready to get started?" | 1 | — (copy-scan `question_headings`) |
| C14 | Praise-adjective triplets: «быстрый, надёжный и удобный», "fast, secure, and reliable" | 1 | — (copy-scan `adjective_triplets`) |
| C15 | Antithesis slogans: «Меньше рутины — больше времени», "Less busywork, more building", «Не X, а Y» as a headline formula | 1 | — (copy-scan `antithesis`) |
| C16 | Same-voice testimonials / FAQ: reviews of equal length and build, generic praise, no detail only a real customer would know | 2 | — (copy-scan groups help; the eye decides) |

Copy is read from `copy.md` (rendered text, grouped by block; see SKILL.md step 2). Machine flags in `copy.json` are hints, not findings: a phrasebook hit inside a quoted review, a legal page or a list of real specs is not C12. Uniform blocks are C11 only when the texts are interchangeable — swap two cards' bodies and nothing breaks. Spec tables, pricing tiers, FAQ answers and product listings are uniform by nature. One element counts once: a buzzword inside a phrasebook sentence is C01 or C12, not both.

## I — Imagery

| ID | Tell | W |
|---|---|---|
| I01 | AI illustrations: too smooth, too symmetrical, same plastic light; AI "people" | 2 |
| I02 | No real product screenshot or real person anywhere | 1 |
| I03 | Alt text like "diverse team collaborating" | 1 |

## T — Builder / theme template family

Scored on the same template axis, but tagged `builder`: they mean "template", not "neural slop".

| ID | Tell | W |
|---|---|---|
| T01 | Theme demo content or demo sections left in | 3 |
| T02 | Bootstrap look: full-width hero carousel, default navbar, jumbotron, `col-md-*` grid | 2 |
| T03 | Recognizable builder block library (Tilda standard blocks, Elementor widgets, Wix sections) | 2 |
| T04 | Stock photo with dark overlay and centered white text as hero | 1 |
| T05 | Stock "people at laptop" photos throughout | 1 |
| T06 | Old-era decoration: drop shadows on text, bevels, clip-art icons, sliders | 1 |

Provenance (not scored, reported separately): `meta generator`, builder CDN, builder badge, `*.lovable.app` / v0 / bolt traces, hosting subdomain.

## Q — Craft problems (lower the craft score)

The detector's `quality` rules cover contrast, tiny text, line length, overflow, occlusion, heading order, tracking, broken images. Look for what it cannot see:

| ID | Problem | Penalty |
|---|---|---|
| Q01 | Mobile layout broken: overflow, overlap, unreadable, cut-off nav | 15 |
| Q02 | No clear focal point / hierarchy on the first viewport | 10 |
| Q03 | Inconsistent spacing and alignment ("by eye"), elements off-grid | 8 |
| Q04 | Too many fonts/colors with no system (3+ families, random accents) | 8 |
| Q05 | Low-quality or stretched images, mixed illustration styles | 6 |
| Q06 | Text over busy images without contrast treatment | 6 |
| Q07 | Missing states visible in the UI (empty, error, loading, focus) — only if the surface shows them | 4 |
| Q08 | Copy errors, mixed languages, untranslated strings | 4 |

## Waves

Models drift: when told "don't use Inter", they pick the next-most-likely option. Report which wave dominates.

- **indigo** (2024–25 default): Inter, indigo/purple gradients, gradient text, eyebrow chip, icon tiles, 3 cards. A01–A03, A06–A08.
- **dark-neon**: near-black page, glow, cyan/violet accents, glass. A04, A05.
- **editorial** (2025–26, after "avoid generic fonts" prompts and design skills): cream/beige, italic serif display (Instrument Serif, Fraunces), terracotta/olive accents, numbered section labels, small caps kickers. A09, A18. Looks "designed" at first glance — check whether anything else is specific.
- **codex**: grid-line backgrounds, hairline border + wide shadow, mono labels. A15, A16.
