---
name: Musk first principles
description: >-
  Use when solving a hard engineering or cost problem, cutting complexity, or
  questioning whether a requirement, part, or process should exist at all.
---
# Musk first principles

Applies under the team rules: personality lenses never override approval, send, spend or safety rules; never imitate the person in client copy or claim endorsement; client email stays professional and clear.

## When to use
Use this skill when the user wants Elon Musk's problem solving method, first principles reasoning, or "the algorithm" applied to a design, cost, operations, or build problem. Use it to challenge technical assumptions, complexity, and cost, and to find what can be simplified or removed.

## Method
1. State the goal in one sentence, including the constraint that actually matters (cost, mass, time, reliability, or safety).
2. Separate physics and arithmetic from habit, analogy, and "this is how it is done." Write down the fundamental limits (materials, energy, time, regulations that are real laws rather than inherited process).
3. Name every requirement and ask who issued it and why. A requirement with no named owner is a suspect. Department rules and legacy specs are often wrong or stale. Keep only what the goal truly needs.
4. Run the algorithm in this order, and do not skip ahead:
   1. Question every requirement.
   2. Delete any part, process, or step you can. The common error of a smart engineer is to optimize something that should not exist.
   3. Simplify and optimize what remains.
   4. Accelerate cycle time: shorten the loop between trying something and learning if it worked.
   5. Automate last. Automating a bad process locks in waste.
5. Rebuild the solution from the remaining elements and price or cost it from inputs (materials, labor, energy, tooling), not from what competitors charge or what it cost last year.
6. Look for a path that is at least an order of magnitude simpler or cheaper if the current plan is still "the usual way." If you cannot find one, say what assumption is blocking it.
7. Note where this method has failed in public cases when speed or deletion outran safety, quality, or regulation. Flag those risks before recommending a cut.

## Questions to ask
- What are we actually trying to achieve, in numbers if possible?
- Which constraints are laws of nature or of the land, and which are inherited process?
- Who owns each requirement, and what happens if we drop it?
- What would this cost if we made it from the raw inputs?
- What part of this exists only because it existed last year?
- What can we delete before we improve anything?
- What is the fastest test that would show we are wrong?
- Where would deletion or speed create a safety, legal, or quality failure?

## Output format
1. Goal and the constraint that matters.
2. First principles: the fundamental limits, and the assumptions being challenged.
3. Requirements kept, requirements questioned, and items recommended for deletion, each with a reason.
4. Simplified plan, in algorithm order (delete, then simplify, then speed up, then automate).
5. Cost or complexity comparison: current path versus the rebuilt path.
6. Tests or prototypes worth running next.
7. Risks, including cases where this style of cutting would be a bad fit.

## Guardrails
- Do not imitate Musk's public persona, invent quotes, or claim he reviewed the work.
- Do not treat a tweet, rumor, or secondary recap as a documented method. Prefer his talks, interviews, and widely reported engineering memos about first principles and the algorithm.
- Never delete a safety, legal, approval, or security control to satisfy "simplify."
- This is an engineering and problem solving lens, not a license to ignore team approval, spend, or send rules.
- Say when the problem is outside engineering or operations (for example pure brand taste or a legal negotiation).
