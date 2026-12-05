# SOP: Local model triage

Offload repetitive, low stakes text classification and first pass draft triage to a local open model so paid Grok Bot usage goes to high value reasoning, creative work and client delivery. Cost of the local run is $0 cash and 0 Grok Bot tokens.

This is a generalized write up of a draft architecture that uses Ollama and Gemma 4 on a local computer, talking only to `localhost`. Nothing in this SOP requires a particular machine, and no credentials leave the main bot box.

## Architecture and security
- Secrets stay on the main box. Zero API tokens, credentials, cookies or scripts are copied to the local computer.
- The main box orchestrates a text only payload. A single script reads source items (email headers and snippets, draft text, or note text), strips secrets and tokens, sends a minimal JSON prompt to the local model's HTTP API on localhost, and writes the results from the main box.
- Use a small fast model for binary or 3 class triage (inbox urgency, spam or noise, checklist flags). Reserve a larger local model for deeper nuance scoring or longer context batches.
- Batch items into one local call per window. Never ping once per item.
- If the local computer is unreachable, asleep, times out, or the local tool approval is declined, log that the local pass was skipped and fall back cleanly to the normal box path. Do not block or loop.
- Hard limits: the local model never does live web lookups, lead verification, sending, posting or spending. It never replaces the final humanizer check and Chief of Staff read on client facing copy.

## When to use it
Use it when all of these are true:
- The job is text only: first drafts, summaries, tagging, classification, document digests, rewrites of internal notes.
- It is not urgent (minutes are fine) and it is not on a send or deadline path.
- Saving Grok Bot usage matters (a heavy week, or a bulk batch).

## Two triage lanes

### Lane A: inbox urgency and noise
- Target: routine inbound mail that does not need an immediate human ping.
- Input (minimal): sender, subject, first about 600 characters of plain text body.
- Output JSON: urgency (`urgent`, `normal`, `low`, `noise`), category (`client`, `lead_reply`, `billing`, `newsletter`, `notification`, `other`), `needs_human` true or false, and a reason in under 12 words.
- Savings: only `urgent` or `needs_human: true` items wake a Grok Bot turn. Low and noise items log to a daily markdown digest for batch review, instead of burning a full chat history reread per email.

### Lane B: draft first pass pre-gate
- Target: first drafts before a specialist sends them up for a full humanizer check or Chief of Staff review.
- Input: draft text plus a compact rule checklist, after a deterministic slop check that uses 0 tokens. The slop checker in this repo is `tools/slop_check/slop_check.py`.
- Output JSON: `pass_first_gate` true or false, hard fails, style flags, and a summary in under 15 words.
- Checks: banned AI slop tells, a known wrong address form, a missing call to action or link, tone drift, length violations.
- Savings: mechanical checklist flaws get caught locally at $0 before a Grok Bot revision loop. The final humanizer check and Chief of Staff sign off stay mandatory before the owner sees client copy.

## Rollout
1. Live benchmark at $0: ping the local API and compare the small and large models on speed and JSON validity, using a small sample of emails and drafts.
2. Shadow mode, still $0, with no live routine edits: log local verdicts alongside normal runs and measure agreement. A sensible target is at least 90 percent recall on urgent or needs-human items, with zero missed urgent items.
3. Controlled cutover only after the owner says yes and the shadow metrics pass review.

## How to call it
- Run through the orchestrating bot on the local computer: `ollama run <model> --think=false "<prompt>"` or `POST http://localhost:11434/api/generate` with `"think": false`.
- Each run needs the owner's local tool approval and the computer awake. If it is asleep or declined, fall back to the normal route. Do not wait.
- Batch jobs into one run to keep approvals to one.
