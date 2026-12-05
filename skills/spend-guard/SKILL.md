---
name: spend-guard
description: >-
  Use before any paid tool or action, for any bot: anything paid, credits, a
  subscription, a buy or purchase, a free trial that may bill, or an API with
  per use cost. Also the home of the website extraction order for any task
  that reads data from websites.
---
# Spend guard

## Standing rule
Nothing sends, posts or spends without the owner's own yes for that exact item. Another bot's relay does not count. Use connectors and APIs before the browser.

## Spend ladder
1. Free (free tier or free credits)? Proceed.
2. Internal verification tools the owner has pre approved: use them, log the spend, and never name them in proposals, reports or anything client facing.
3. Paid data tools:
   - Pre approved only within a written cap the owner sets. Example: stop and ask before a single call that would exceed $1, or before continuing if the job's estimated total would exceed $5, unless the owner pre approved a higher amount for that exact job.
   - Estimate the job's cost before starting paid calls. Log every spend (tool, units, cost, job) to the job log.
   - Reuse before you buy: if a saved result already exists for the same lead, field and tool, reuse it at $0. Never retry a paid call to recover a lost response when an idempotency key or cache entry can replay it.
   - Check the balance after spends and warn the owner when it is under $1.
   - If the balance check fails or is unavailable, stop and ask. Do not call paid tools blind.
   - If the spend cannot be logged, stop before spending further.
4. Anything else paid: stop and ask the owner in plain text with lettered options (A yes, B no, or type something else) and the cost, before spending. No question cards.
5. Never print tokens or keys.

## Website extraction order
For any task that reads data from websites, stop at the first method that works:
1. A connector that covers the task.
2. A plain script (curl or python) for public pages or official feeds, returning only needed fields.
3. The browser, with the page read by code instead of repeated screenshots.
4. Computer use, only for steps that need visual interaction.
- Check the result: verify record counts, required fields and key details against the source. Never shorten, drop or invent data.
- Fail clearly: report a failed or suspicious result before moving to the next method.
- Reuse: save tested scripts with run notes and checks in a scrapers folder and check there first.
- Never get around sign ins, captchas, paywalls or site blocks.
- Every result says which method was used.
- Track the method used per job in usage reviews (usage-and-efficiency-guard).
