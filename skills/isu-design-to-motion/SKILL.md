---
name: isu-design-to-motion
description: >-
  Use when turning an ISU/IDU design, merch art or a @MikeysMolecules visual
  into a looping MP4 or GIF, or adding motion to an ISU page section: story
  loop, deterministic capture, exports, required reduced-motion still,
  anti-sameness check, and the zoom-reveal loop.
---
# ISU design to motion

Adapted from `design-to-motion` by Elaya (https://github.com/elayadesign/ai-design-skills, MIT). Elaya credits general motion rules to emilkowalski/skills, Owl-Listener/designer-skills and dylantarre/animation-principles (all MIT). Brand values: `<box>/art/intergalactic/style_guide_v1.md`.

## 1. Context first
- Showcase loop (X post for @MikeysMolecules, IDU merch promo): frame loads from empty, acts, dissolves, repeats.
- Website section (ISU page): plays once at about 30% in view (IntersectionObserver), then stories run; pause off screen. Text stays live HTML in Barlow/Barlow Condensed.

## 2. Fidelity
- Sources are rasters and HTML. Never redraw or regenerate a logo or wordmark; composite the real file.
- Background stays exactly as designed: no movement, blur or recolor.
- Render a still and compare with the source (PSNR about 35 dB or more). Fix structural differences before animating.

## 3. Motion system (Elaya B2/B6 values as defaults)
- Start empty, load in (rise plus blur to sharp, staggered in reading order), then stories: each visual acts out what it does, starting and ending on the exact design.
- Write each story in one sentence before building (e.g. "a new verified row lands on top with the teal Verified badge and the others step back").
- Easing: `cubic-bezier(0.16,1,0.3,1)` transforms about 1.05s; `cubic-bezier(0.33,1,0.68,1)` opacity/blur; `cubic-bezier(0.65,0,0.35,1)` wipes. Linear only for constant motion.
- Animate transform/opacity/filter/clip-path only. Blur 14px max. Never scale(0). Offset elements so they never act in unison. One clock driven by loop time.
- Default 12s cycle: build-in 0 to 2.4s, stories to 11.0s, dissolve to 11.6s, empty beat to 12.0s. No camera zoom/pan unless asked or using the zoom-reveal in section 8.

## 4. Reduced motion (required)
- Website: `@media (prefers-reduced-motion: reduce)` shows the final still, no intro or stories. Check in DevTools emulation.
- Every export set includes `<name>_still_vN.png` (rest frame) beside the MP4/GIF.
- No strobing (3 flashes/sec max) or large full-frame brightness swings.

## 5. Anti-sameness checklist (required)
- [ ] Story comes from the subject (molecule bonds forming, rocket clearing orbit, lead row verifying), not a generic fade-up.
- [ ] At least one brand-specific motion idea (orbit line drawing on, orange flame flicker, IDU character beat).
- [ ] Differs from the last loop in 2+ named ways (story, rhythm, layout, palette emphasis, length).
- [ ] The 12s cycle and rise-plus-blur intro are allowed, not automatic: state why, or change them.

## 6. Capture and export (Elaya C1/C2)
- Deterministic frame capture (Playwright clock or code-rendered frames), never real-time screen recording.
- Before encoding check: seam (first frame equals frame one cycle later), rest (last frame before dissolve equals the still), empty beat, no overflow. Make a contact sheet.
- Exports, versioned, never overwritten: `<name>-x_vN.mp4` (H.264, yuv420p, 60fps, CRF 15, +faststart, max 1920x1200, even dims), `<name>-loop_vN.gif` (960px, 15 to 20fps), `<name>-800x500_vN.gif`, `<name>_still_vN.png`. Bayer dithering for photos or star fields.
- the owner approves before anything is posted; this skill never posts. Remixes carry #GrokBotRemix.

## 7. Content rules
No real people, except the owner's existing IDU characters with their reference art. No invented stats on screen. No engagement or conversion claims.

## 8. Zoom-reveal loop (idea borrowed from @SuddenlyJon's Mural bot)
A camera move that opens tight on one detail and pulls back to reveal the whole design, for IDU merch promos and X posts.
1. Edit plan first: which detail to open on, length under 60 s, any mixed case text (never all caps), and #GrokBotRemix if it's a remix. Wait for the owner's own yes before the final render. Don't spend money without his OK (spend-guard).
2. Source: a high-res master (from print-ready-upscale or the original file), flattened onto the shirt or background colour. The detail crop must hold up at 100%. If it doesn't, stop and report rather than upscaling on your own.
3. Motion: render code-driven frames (or ffmpeg zoompan) with eased zoom in, then out, then back to the starting framing so the first and last frames match for X autoplay looping. No other motion on the design itself, and the logo stays the real file.
4. Check the seam with a first-versus-last frame comparison, and make a contact sheet.
5. Export per section 6: an MP4 under 60 s plus a looping GIF backup and a still. Version the files and deliver them locally. Never post.

## Credits and license
Zoom-reveal concept credit: @SuddenlyJon (Mural bot, https://grokbotshelf.com/bot/mural). Motion method, timing values, checks and capture approach adapted from Elaya, ai-design-skills (https://github.com/elayadesign/ai-design-skills), MIT. Values and passages copied from Elaya's file are covered by:

MIT License. Copyright (c) 2026 Elaya. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
