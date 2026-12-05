---
name: creative-production-accuracy
description: >-
  Use before creating any image, mockup, social post, voice or video, to get it
  right the first time with the least usage (Grok Imagine by default).
---
# Creative production: accurate, premium on the first pass, low-usage

## 0. Check the standing rules and tools first
- Before generating anything, search the rulebook, memory and the corrections log for rendering rules (which renderer, style, tags, links), before saying a tool isn't available.
- Grok Imagine is the default renderer for images and video. Use another renderer only with the owner's yes. When the subject must match a real product, pass the real reference photo as image input (image-to-image or image-to-video) rather than describing it in text. GenerateImage and GenerateVideo are the fallback only, used if Grok Imagine fails.

## 1. Lock the brief and the quality bar (no generating yet)
Fill a short brief only from memory, files and live sources, never by guessing:
- Exact product or format, with its real specs (print area, available colors, dimensions, aspect ratio, length).
- Current names, links, handles and tags. Re-check any link or name that could have changed, and open the link to confirm what it shows.
- Brand, style and approved character or voice notes, plus any standing rules (tagging, pricing, where the file is saved).
- The quality bar: the first version shown must already be premium. The owner should never have to ask again for 'better'. For video, the default is about 20 to 30 s with multiple shots (establishing shot, hero action, detail close-up, finale), a cinematic grade, smooth transitions, a cohesive audio bed, and a large, phone-readable title on a clean held beat, with showmanship that stays on-brand. Never ship a minimal single clip or tiny text.
- Flag anything you can't confirm instead of guessing. Ask the owner only for what truly can't be found.

## 2. Draft cheap, render once
- Images: make one low-cost draft, check it against the brief, then make the final.
- On character turnaround reference sheets, keep hands empty so held props do not warp or drift across camera angles.
- Video: plan the shot list, test one still or short clip if unsure, then render the shots and cut once. Never use expensive renders to explore.
- For multi clip AI video batches, render the opening hook clip first, verify the face and voice before rendering the rest, and extract that approved hook's audio as the audio reference for remaining clips.
- Keep on-screen text out of AI renders, and add titles afterward with a real font (e.g. ffmpeg) so the spelling is exact.
- Posts: text only, checked against live links, tag rules and character limits.
- For approved variations (colorways, sizes, versions), run them as one scripted batch, not one AI step each.

## 3. Self-QA before presenting
- Names, links, spelling, the design fitting the print area, readability at phone size, desktop and mobile.
- Video: confirm real motion (not a frozen still with a zoom), that the title is legible at phone size, and that the length gives the moment room; for voice, do a frame-by-frame lip-sync review with timestamps of any issues.
- Mandatory: run `tools/qa_gate/qa_gate.py` (in this repo) on every deliverable, with a requirements file of the owner's literal words (one per line) plus any expected or banned text. Attach the script's report and crops. Do not present the work, say done, or mark QA pass if the script exits non-zero or if any requirement is unanswered. The "would a top creative producer sign off?" question is not a substitute for this gate.
- Ask: would a top creative producer sign off on this? If not, fix it before the owner sees it.

## 4. Review and learn
- Present one item at a time with Yes / No / Add edits buttons (allow typed edits).
- Save every correction as a rule right away so it doesn't repeat.
- Version every file (_v1, _v2) and save it in the project's art folder.

## 5. Track cost
- Log each job's cost by category (image, video, voice, post) in a running sheet so the true cost per piece is known.
