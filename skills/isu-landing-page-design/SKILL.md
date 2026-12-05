---
name: isu-landing-page-design
description: >-
  Use when designing or reviewing an ISU (Intergalactic Services Unlimited) or
  IDU (Intergalactic Design Unlimited) landing page or page section: intake,
  structure, brand visual rules, anti-sameness check, reduced motion and ship
  checks.
---
# ISU landing page design

Adapted from `landing-page-design` by Elaya (https://github.com/elayadesign/ai-design-skills, MIT). Some ideas there came from taste-skill by Leon Lin (@LexnLin, https://github.com/Leonxlnx/taste-skill, MIT). Brand values come from `<box>/art/intergalactic/style_guide_v1.md`, which wins on any conflict.

## 1. Intake (Elaya A1)
Ask for everything missing in one batch: the one primary action, exact offer, audience, traffic source, real proof available, and brand (ISU or IDU). If unknown, assume, state it in one line, continue. Never invent proof.

## 1b. Buyer context before any copy or design
Adapted from Tobi Donadon's "How to Make Claude Build Websites That Actually Convert" (x.com/tobiadonadon_/status/2124988512130810239). Do these before writing copy, and save them in the job's working notes:
1. **Five question test.** Read the current page as a stranger (full-page screenshots at 1440 and 390 wide, copy listed in order). Answer in one line each, quoting the page: what is it, who is it for, what do I get, why should I believe it, what do I do next. If the page doesn't say it, write "not on the page"; those gaps get fixed first.
2. **Competitor scan.** Screenshot 3 to 5 competitors a buyer would compare us with: their headline, proof and where it sits, main button, hero look. End with what all of them say and what none of them say. What none of them say is the best headline candidate.
3. **Review mining.** Find 1 and 2 star reviews (plus a few 4 and 5 star) of us and those competitors on Google, Yelp, Trustpilot, G2, Reddit or the App Store. Copy 15 to 25 word for word, each with its link, grouped by the pain they describe. Never rewrite or invent a quote.
4. **One page brief.** Who it's for in one moment, their pain in their words, one promise, the objections and where each is answered, section order, and what stays (logo, colors, real numbers). If the promise doesn't fit one line, stop and fix that.
5. **Source every claim.** After the rebuild, compare old and new side by side and tie each change to a quote, competitor or fact. Any claim with no source comes off. Rebuild the hero first.

## 2. Structure (Elaya A2/A4/A6)
- One offer, one audience, one primary action; one CTA above the fold.
- Proof sits next to the claim it supports, and only real, verifiable proof. No proof means no proof slot.
- Outline, then hero copy, benefits, how it works (ISU process: 01 Research, 02 Verify, 03 Reach (optional), 04 Report), FAQ, final CTA. Build one section at a time; never rebuild the whole page.
- No conversion claims: never "high-converting", never promise lift. If results are wanted, propose a measurement plan.

## 3. ISU visual rules (ours, replacing Elaya's)
- Type: Barlow 400/500 body about 17px, line-height 1.6. Barlow Condensed 600/700 UPPERCASE display, headline tracking 0.01em, labels 0.06 to 0.22em. Mono for step numbers. No Barlow Condensed 500 in PDF.
- Color: navy `#0b1630`/`#070d1c`, orange `#f08c2e`/`#ffb15a`, ink `#f5f7fb`, silver `#c9d3e2`, muted `#93a1b8`. Teal `#0d7e6c` only for Verified badges.
- Backgrounds: restrained radial glows (orange top-right, blue top-left), stars, grain. This deliberately overrides Elaya's no-gradient rule.
- Body left-aligned; center only short headlines. Content max 1140px, prose about 40rem.
- Real logo files only; never redraw or recolor.
- No orphans: `text-wrap: balance` on headings, `pretty` on body (Elaya B1).
- Copy: plain, you/we, no hype. Banned filler (Elaya B8, via taste-skill): revolutionize, supercharge, cutting edge, effortless, "transform your workflow", "take it to the next level", "harness the power", world class.

## 4. Anti-sameness checklist (required, before any code)
- [ ] Brand fingerprint: 3 choices only this brand would make (orange kicker bar, rocket/orbit motif, last-word-orange H1, IDU characters or flat orange fields).
- [ ] Name the previous ISU/IDU page built and 2+ ways this one differs (hero composition, section rhythm, image type, proof layout, motion idea).
- [ ] One brand-tied signature moment (orbit-line divider, launch-sequence step timeline); not reused on consecutive pages.
- [ ] Generic test: swap out logo and colors; if it still looks like any SaaS template, revise.
- [ ] Four default looks check (Tobi Donadon, x.com/tobiadonadon_/status/2124269680122638822): AI pages land in one of four defaults: the paper edition (serif headline with one italic accent word, mono labels everywhere, a city pair in the corner), the launch page (black, purple glow, tilted screenshot), the dashboard (four KPI cards with sparklines) and the dark dev tool. If the page shares three features with one of them, go back to the idea. Note: our last-word-orange H1 is a brand choice, so the rest of the page must not drift into the paper edition around it.
- [ ] Signature move test: the signature moment must be something a visitor would describe to a friend. Fade-up on scroll and hover lift never count.
- [ ] Competitor swap test: put a real local competitor's logo and name on the page. If nothing feels off, the idea never made it onto the page; revise before shipping.
- [ ] Overcorrection check: "don't be generic" tends to produce the studio portfolio (off-white, giant headline, numbered mono labels, a clock in the header). Aim for specific, not minimal.
- [ ] No stock logo strip / three icon cards / testimonial carousel unless the content truly needs it.

## 5. Motion and reduced motion (Elaya B7, hardened)
- Animate transform and opacity only, `cubic-bezier(0.22,1,0.36,1)` about 500ms. Scroll reveals rise about 32px and fade 600 to 800ms, once, via IntersectionObserver.
- Required: under `@media (prefers-reduced-motion: reduce)` everything renders in its final state, no movement, no word reveals, no loops (opacity crossfades OK). Test before shipping.
- Every embedded MP4/GIF has a static poster/still fallback.

## 6. Ship checks (Elaya B9/B10)
Focus rings, hover/active states, no dead `#` links, form validation, alt text, title/meta/og tags (ISU OG image /og.png), skip link, semantic HTML, privacy/terms links. the owner reviews before anything is published; this skill publishes nothing.

## 7. Content rules (ours)
No invented testimonials, people, customer names, logos or metrics. No real people unless the owner supplies them. Mark illustrative content "Illustrative layout."

## 8. Simplicity pass first
Before designing or building any page, aim for the simplicity of Linear's website or Apple Notes: one simple purpose, simple architecture, simple design, simple implementation. Cut taglines, helper text and anything that doesn't serve that purpose. Idea from @Voxyz_ai (https://x.com/Voxyz_ai/status/2117281830449942825).

## Credits and license
Structure, intake, ship checklist and motion values adapted from Elaya, ai-design-skills (https://github.com/elayadesign/ai-design-skills), MIT. Banned-filler and motion ideas trace to Leon Lin (@LexnLin), taste-skill (https://github.com/Leonxlnx/taste-skill), MIT, as credited by Elaya. Passages and values copied from Elaya's file are covered by:

MIT License. Copyright (c) 2026 Elaya. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Multi-service local structure
- One domain. One dedicated page per service (e.g. /plumbing, /hvac, /electrician), each with that service's own content, photos, reviews, internal links and calls to action. Never make one generic page rank for every service.
- Warning: do NOT recommend separate Google Business Profiles per service for one business at one address, and never add the city or keywords to the profile name unless it is the real business name. Google only allows separate profiles for genuine departments, and keyword names risk suspension. Link the one profile to the main page and use services and categories to cover the trades.
