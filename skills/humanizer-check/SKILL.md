---
name: humanizer-check
description: >-
  Use this on every draft (email, X post, report, outreach, merch copy) before
  showing it to the user: run slop_check.py first, then score the draft out of
  100 for AI-writing tells and rewrite until it scores 90 or higher.
---
# Humanizer check
Source: adapted from the "Humanizer" expert in ericosiu/ai-marketing-skills (Single Grain, MIT License), built on Wikipedia's "Signs of AI writing", and extended with a mechanical slop pass.

## Hard rules
1. Run `tools/slop_check/slop_check.py` (in this repo) on the draft first. Fix every FAIL it reports before you score by hand. FLAG means a person decides. The script skips required approved lines (footer, opt-out, signature) when you list them, and does not re-test dashes, which other checks already enforce.
2. A clean script pass is a floor, not permission to send or post. Score the draft next, then rewrite until it reaches 90 or higher. If it scores below 75, rewrite from scratch.
3. Don't change facts, numbers, prices, dates, names, companies, links, quotes or commitments. Change only wording. If a fix would need a new fact, leave that sentence alone and flag it.
4. Never invent specifics, stats, sources or anecdotes to sound more human. Don't add fake typos or slang either. Human means specific and clear, not messy.
5. When you show the draft, add one line: `Humanizer score: NN/100`. Never send without approval.

## Scoring
Start at 100 and take off the penalty for each pattern found (script hits included). Repeats stack, up to 2x the base penalty. 90 to 100: ship the wording. 70 to 89: fix and score again. 50 to 69: big rewrite. 0 to 49: rewrite from scratch.

## Banned vocabulary (-5 each)
The script flags these as whole words, plus the compounds below. Abstract uses of landscape, navigate, journey and realm need a person's judgment; the script leaves them alone.

delve, tapestry, leverage, multifaceted, nuanced, pivotal, realm, robust, seamless, testament, transformative, underscore (verb), utilize, whilst, keen, embark, comprehensive, intricate, commendable, meticulous, paramount, groundbreaking, innovative, cutting-edge, synergy, holistic, paradigm, ecosystem, Additionally, align with, crucial, enduring, enhance, fostering, garner, highlight (verb), interplay, intricacies, showcase, vibrant, valuable, profound, renowned, breathtaking, nestled, stunning, elevate, empower, unlock, unleash, harness, streamline, supercharge, game-changer, next-level, revolutionize, reimagine, bespoke, curated, effortless, best-in-class, world-class, state-of-the-art, mission-critical, actionable insights, deep dive, double down, move the needle, circle back, low-hanging fruit, value-add, thought leader, ever-evolving, ever-changing, fast-paced, myriad, plethora, beacon, cornerstone, bustling, captivating, resonate, foster, spearhead, facilitate, impactful, simply put, and sentence-initial Furthermore / Moreover / Notably / Importantly / Ultimately / Essentially / Indeed / Truly.

Three or more in one paragraph is an extra -10.

## Mechanical tells (script)
Penalties match the original 24 tells. The script also flags: stock openers ("Here's the thing", "Let's dive in", "Picture this"); stock closers ("Thoughts?", "What do you think?"); staccato fragments ("Simple. Fast. Done."); "not X, it's Y"; ", highlighting/ensuring/showcasing..." tails; "serves as" / "stands as" / "acts as" / "functions as"; stacked hedges ("could potentially"); stock false ranges ("from startups to enterprises"); chatbot leftovers and knowledge-cutoff talk; filler, promotional and upbeat stock phrases; vague attribution ("experts say"); curly quotes; bold-header bullets; decorative emoji at a line start; more than two hashtags; more than one exclamation mark. A single "X, Y, and Z" triad is a FLAG; two or more is a FAIL.

## Judgment tells
These need a read-through. The script will not catch them reliably.
- Significance inflation and notability claims with no source ("award-winning", "trusted by thousands") (-10 / -5).
- Formulaic arcs: "despite challenges, X thrives", a bolted-on future outlook, or Challenge / Solution / Result on everything (-10).
- Synonym cycling: three names for the same thing (-5).
- Uniform rhythm (every sentence the same length), one-line-per-sentence "broetry", or every section ending on a one-liner (-5).
- Throat-clearing or a rhetorical question used by default instead of a point. Lead with the ask, the news, or the most concrete detail.
- A recap or a vague "reach out" closer. End on the next step or the strongest line.
- Listicle reflex: bullets used where two sentences would do.
- Over-signposting ("First, Second, Finally" or "TL;DR") in short copy.
- Emotional cosplay: "I'm thrilled", "humbled", "beyond grateful" with no concrete reason (-5).
- Too much bold, Title Case headings, or bold on a whole sentence (-3).

## What good writing has
Opinions, varied sentence length, specific details from the source only, plain verbs (use, help, is), honest uncertainty, first person where it fits, and a clear next step. Match the sender's approved voice, contractions included. Aim to cut 20 to 40 percent of words on a first edit. Know who reads it and what they should do. Fit the channel: tight on X, one ask in a cold email, scannable headers on a page, short literal UI strings.

## Procedure
1. Write the draft.
2. Run `python3 tools/slop_check/slop_check.py FILE`. Fix FAILs. Decide FLAGs.
3. Score the leftover judgment tells. List each hit and total the score.
4. Under 90, fix the flagged parts (from scratch if under 75). Confirm every fact, number, name, link and commitment still matches. Score again, including a fresh script run.
5. Better check: the rewrite should be shorter or equally short, clearer, more specific, and more like the sender. A higher score that is not actually better is not done.
6. Repeat until it reaches 90 or higher, then show it with the score line. Never send without approval.
