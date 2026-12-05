# SOP: Outreach pipeline

One short path takes a cold lead from "found" to "emailed" without a bad address, a duplicate or an unapproved send. Each stage has one owner and one gate. Nothing moves to the next stage until the gate passes.

## The stages
1. Research. A research bot finds the lead: a named decision maker, a current title, and the fit with a source link. Every claim used to qualify the lead or personalize a draft needs a live source link. A claim with no link is held for a manual check. Each lead is tagged with what it was developed for.
2. Verify. Only the verification bot checks email addresses. It looks the address up in the verified ledger first, uses the cheapest method first, and adds a second deliverability check before a pass. Each lead ends as PASS, HOLD or FAIL, with the method. Role inboxes on a company domain do not count as a lead email, except a published shop address for an owner run small business where the owner is named and confirmed.
3. Dedupe. Drop repeats against earlier batches and the verified ledger while researching. The one full prior contact check runs once, right before the batch is locked. It covers the CRM, the ledger, the lead index and the Sent folder of the account the batch sends from, and no other account.
4. Draft. Only PASS leads get a draft. Copy the project's locked template and change only the greeting, the one product line and the pointer line. Vary the hook shape across the batch. Never write a hook from an unsourced signal. Edit in place and add one changelog line per fix.
5. The owner's yes. The owner sees the exact text and says yes in his own words for that exact batch. A bot's relay does not count. The project manager bot signs the final list, and the Chief of Staff reads it end to end. The send times are part of what he approves.
6. Paced send. The batch is locked, so a changed draft or queue stops the sender. The first send is at least 10 minutes after his yes. Each email gets its own random send time inside the usual window, new every day, and no two days share a pattern. A routine wakes only at those times, sends exactly one locked email per wake, and never retries a failed send.
7. Bounce watch. After the first send, check its log and look once for a bounce. At the end of the day, search the sending inbox, spam and trash for bounces, delivery failures and replies. Bounces, delivery failure notices and any send error halt the day. A contact who left is handed back to verification for a replacement, and nothing goes to the replacement without the owner's yes.
8. Replies and opt outs. A real reply never pauses the other sends. It is logged once, flagged to the team with a short summary and never auto answered. An opt out goes on the do not email list the same day and cancels only that lead's follow ups.
9. Log. After a successful send, record the send in the CRM and stamp the lead index with the date, the sender and the client. A bounce marks the lead dead. One summary at the end of the day is the only routine message.

## Rules that hold at every stage
- Nothing sends without the owner's own yes for that exact item.
- Paid lookups are reused from saved results before any new paid call.
- A suspended business or campaign is refused at every stage, including drafting.
- Never name an internal tool or method in a draft or any client facing file.
- A separate read only check confirms a batch is done by opening the proof: the Sent folder, the queue row and the CRM log. The bot that did the job does not mark it done.
- After five failed tries at one step, stop, log the last error and escalate. Do not work around it.
