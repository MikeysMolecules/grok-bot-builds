---
name: paced-outreach-sends-and-bounce-watch
description: >-
  Use when an approved, signed-off outreach batch needs to go out one email at a
  time at that day's own random send times, with CRM logging and a bounce watch,
  run by a routine dated for that day that wakes only at those send times plus
  one final report (never a fixed every-few-minutes check).
---
# Paced outreach sends and bounce watch

## Standing rules
Nothing sends, posts or spends without the owner's own yes for that exact item. Another bot's relay does not count. Use connectors and APIs before the browser.

## Day sender script
- A small script owns the queue state. Commands: `lock`, `next`, `mark`, `final-report`, `cron-times`.
- The script never sends mail itself. The bot sends through the named connector after `next` returns a payload.
- If the script is missing or unreadable, stop and tell the owner. Do not invent another sender.

## Before any send
1. Confirm the owner's own yes for this batch's exact queue file, in his words. An agent's say so is not approval.
2. Confirm the project manager bot has signed the final list. The first send is at least 10 minutes after the owner approved it.
3. Use only PASS leads. Respect suspended lists, holds and content rules, such as no pricing when the client forbids it.

## Random send times, new every day
1. Give each row its own send time inside the usual window (default late morning to mid afternoon local, with a hard deadline).
2. Generate the times fresh each day so no two days share a pattern: random gaps of roughly 35 to 45 minutes, never round numbers, a random first send within the first minutes of the window, a minimum gap of 10 minutes, and never a fixed shift of the previous day's times.
3. Check the new times against the last few days and reroll if they match or nearly match.
4. Store the times in the queue before the owner approves it, so they are part of what was approved.

## Lock and schedule
0. Run the one full prior contact check right before `lock`: every queued address and domain against the CRM outreach status, the verified ledger, the lead index contacted stamp, and only the Sent folder of the mailbox the batch sends from. If a search fails, HOLD that row with the error. Never invent a clear status. Save the result with the lock receipt.
1. Lock the approved queue with `lock`. This fingerprints the queue, drafts and images, and the script refuses to run if anything changes afterwards.
2. Use `cron-times` to get one dated cron entry per send time.
3. Create one routine dated for that day only, as a group trigger: the send time entries plus one entry about 10 minutes after the deadline for the final report.
4. Never use a repeating every few minutes schedule.

## Replies never pause sends
Every routine prompt built from this skill carries this rule.
- A real reply from an already contacted lead (interest, question, objection) is flag only. Log it once by message id in the day's replies file, notify the Chief of Staff and project manager bot, never auto reply, and keep sending the other leads on schedule.
- An opt out goes on the do not email list the same day and cancels only that lead's follow ups. It never halts the day.
- A "contact left" reply is logged, never halts, and triggers the replacement rule.
- These still halt: bounces, delivery failure notices, "Undeliverable", mail server "Access denied" rejections, a duplicate check hit, a payload mismatch, and any connector error, approval card or block on a send.

## Each wake
1. Run `next`. If it says WAIT or DONE, stop silently. If it says HALT, send nothing and tell the owner.
1b. Pre send duplicate check: read only the contacted stamp for that email. If another send has stamped it since the lock, HALT the row and tell the owner. After a successful send and `mark`, write the contacted stamp. On a bounce, set the dead lead flag. Never overwrite existing values.
2. If it returns a payload, send exactly that one locked email, once, through the named connector, with no edits.
3. Connector or sign in failure: if the send call errors, times out, the mailbox sign in has expired, or an approval card or block fires, STOP. Do not retry that row. Do not claim it was sent. Halt the day, log HOLD with the error, and tell the owner in the same wake. Never blind retry.
4. After a successful send, run `mark` with the message id before the next claim or the next "sent" report. It updates the one state file in place, adds one line to the day's log, and logs to the CRM as attempted contact. Make no new versions per row and no one off scripts. Never resend a row that was handed out but not marked.
5. After the first send, verify its CRM log and search once for a bounce.

## Final report wake
1. Run `final-report`.
2. Search the sending inbox, spam and trash for bounces, delivery failures and replies from the day's recipients.
3. Tag "Access denied" bounces as contact left and hand them to the verifier for a replacement. Nothing goes to a replacement without the owner's yes.
4. List every reply from the day's replies file in the report. Never auto reply.
5. Report the send table, then delete that day's routine.

## Harness
1. Done needs someone else's check. The bot that did the job does not mark the batch done. A separate read only check opens the proof itself: the message id in the Sent folder, the queue row marked sent, and the CRM log. It writes pass or fail plus the proof link into the day's log.
2. Five try stop. Count only failed tries at the same step. After 5 failed tries at one step, stop, log "STOPPED at step X after 5 tries" with the last error, and escalate. Do not try a sixth time or work around it.
3. The budget guard bot records checker cost and stop events in its waste audit.

## Platform routine limits (from the Grok Bot docs)
Schedules are at least 5 minutes apart. Each bot has at most 50 routines. All routines together run at most 300 times an hour, and each routine at most 200 times an hour. A rate limit failure is not auto retried: report it and rerun manually once.
