---
name: leads
description: >-
  Use when the owner asks for new leads for a business or client: one brief in,
  research, verify (cheapest contact tools first, saved results first), dedupe,
  one report out. Ends at a report and drafts. Nothing is sent.
---
# Leads

A lead job is a pipeline with three owners: a researcher finds companies and named decision makers, a verifier checks every contact before anything is drafted, and an outreach bot drafts only from leads that passed. This skill covers research and verification and stops at a report.

## Rules
1. Nothing sends without the owner's yes. This skill ends at a report and drafts.
2. A paused business or a suspended outbound program stays paused. Do not research or draft for it unless the owner reopens it in writing.
3. Data gathering follows the website-extraction-order skill (cheapest method first).
4. Spend nothing without the owner's OK (see spend-guard). A brief that says "paid is OK" covers only that brief.
5. Lead purpose tag: every lead gets a short note saying what it was developed for, in a `lead_for` column in every research, verified and queue file, in the CRM record, and in the report. Set it when the lead is first researched. A lead reused for a new purpose keeps its old tag and adds the new one with the date.
6. Contact finding tool order: the verifier sources contacts cheapest first and moves down only for misses. Log the tool and cost on every row.
   1. Free: the company's own site and published addresses, earlier batch files, and the CRM.
   2. A prepaid people search connector in its cheapest mode (empty results free), then enrich with name plus company domain.
   3. Free or near free decision maker lookups.
   4. Per email finders at fractions of a cent.
   5. Expensive finders only as a fallback, when no named decision maker turns up.
   Never buy credits or top up any tool without the owner's yes. A web search connector is for company discovery and live site research, never as an email verifier.
   Every found address then gets a second check from a different verifier before PASS. Check the balances before a big batch and stop and report when a balance or the brief's cap runs out.
7. Verified ledger: each client or business has one folder, `leads/verified/`, holding:
   - `verified_ledger.csv`: one row per email address ever checked, with columns email, company, contact, lead_for, bank (the batch it came from), check_tool, result (deliverable, undeliverable, risky), accept_all (yes or no), checked_at, raw_file, verdict (READY, READY-ACCEPT-ALL, HOLD, REJECT), hold_reason, outreach_status, crm_contact_id.
   - `raw/`: every verifier result as JSON, named after the address.
   - `README.md`: what the folder is and these rules.
   Before any email find or check, look the address up in the ledger. An address already in the ledger is never re-checked or paid for unless the owner asks or the result is older than 30 days. Every new check appends a ledger row in the same step. The project manager bot confirms the ledger lookup before relaying any spend request and blocks a handoff that calls an address "unchecked" without it.
8. Paid lookup reuse: before any paid find, enrich or verify, key the call by lead, field and tool (plus the attempt number when a replacement find is in play) and check for a saved result first. On a hit, reuse it at $0. After a paid call, save the raw result in the same step. A retry after a crash, or a rerun of the same batch, must reuse saved results. Keep sending idempotency keys where a tool supports them.
9. One prior contact check per batch. The full check runs once, at lock time. It covers the CRM, the verified ledger, the contacted stamp in the lead index, and only the Sent folder of the mailbox the batch sends from. Research dedupe uses only free local files. Drafting does no Sent or CRM search. Right before each send, the only check is a read of the contacted stamp, which catches duplicates across bots.
10. Keep the lead index organized by client or business. Every new index row gets its client field set. The change is additive: never edit, archive or delete existing rows.

## Steps
1. Write the brief in the owner's own words at the top of the job file: client, count, filters, lead purpose (the `lead_for` tag), paid OK or not, due time. If any of these is missing, ask once before starting.
2. Dedupe first against earlier batch files and the verified ledger. Drop repeats and anything on a do not contact list.
3. Research: named decision maker, current title from a current source, product or project fit with a source URL, phone where it matters, and the `lead_for` tag. Every signal used to PASS a lead or personalize a draft (fit, title, hiring, funding or any other claim) must cite a live source URL. A signal with no URL is marked HOLD for a manual check and is not used in the verdict or the draft. Generic inboxes (info, support, hello) do not count: upgrade to a named contact or hold and replace.
4. Verify: every email find and every email verify goes to the verifier bot only, using the tool order above, after a ledger lookup. Mark each contact PASS, HOLD or FAIL with the method. Keep the `lead_for` tag on every row.
5. Save research as v1 and verified as v2. Never overwrite. Later fixes are v3 and up.
6. Do not message the owner mid batch. Deliver one message: report file, short summary, holds with reasons, spend used (zero unless approved).
7. Only PASS leads get outreach drafts. They wait for the owner's yes.

## Variant: call first sales
When the owner wins work by phone, put phones first. For every decision maker find a direct line or mobile before email. If none, give the main line plus extension. Mark each number direct, mobile or office, with its source, and never invent one. Open the report with a one page call sheet: lead number, project, name, title, phone, type, best angle.

## Example
A brief asks for "5 more for today" and then widens the filter. Correct run: the brief is logged with both lines and a `lead_for` tag, earlier lead files are checked for repeats, five companies are researched, emails go to the verifier, and one report comes back with PASS leads and holds, with drafts queued unsent.
