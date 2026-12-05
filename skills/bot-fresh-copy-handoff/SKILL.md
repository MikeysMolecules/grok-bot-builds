---
name: bot-fresh-copy-handoff
description: >-
  Use when a bot's conversation has grown long and costly and the owner approves
  moving it to a fresh copy: write a one page handoff, set up the new bot, test
  it, then retire the old one. Also use when the owner approves a fresh chat on
  the same bot: write a short pointer-only handoff (60 lines or fewer), open a
  new empty conversation with that bot, and have the new chat read the handoff
  and confirm. Do not use the same-bot path on Chief of Staff.
---
# Fresh copy handoff

Run this only after the owner says yes for this specific bot. Do one bot at a time.

Pick the path the owner approved:

- **New bot copy** (steps 1-6): create a numbered copy, test it, then retire the old bot.
- **Same-bot fresh chat** (steps A-D): keep the same bot, memory and routines. Write a short pointer-only handoff, open a new empty conversation, and have that chat read the handoff and confirm. Do not create or retire a bot. Chief of Staff is exempt.

## New bot copy

1. **Write the handoff.** Ask the old bot to write `handoff.md`, under one page, covering: its role and responsibilities, standing rules and instructions, open tasks and where each one stands, important links and files, scheduled routines, and key things it has learned about the owner. Leave out the chat history. Save it with the team filing rule, and back up the old bot's profile JSON next to it.
2. **Check the handoff.** Compare it with the old bot's profile, memory and routines. Add anything that's missing, such as a rule, a routine or a file path. Keep secrets out: point to where credentials live and never paste their values.
3. **Create the fresh bot** with the same name plus a number, give it the handoff and the old profile description, and add it to the same group chats.
4. **Test before the switch.** Run about 10 checks that cover its real jobs: it knows the rules, finds its files, and recreates or takes over its routines. Write the results to a test results file. Anything below a full pass gets fixed and tested again.
5. **Switch with the owner's yes.** Mark the new bot LIVE in its description, pause or move the old bot's routines, swap it in the group chats, and mark the old bot RETIRED in its description. Mute it, don't delete it.
6. **Wait a clean week.** After a week with no problems, ask the owner whether to delete the old bot. Only the owner deletes bots.

Nothing in these steps sends, posts or spends anything.

## Same-bot fresh chat

Run this only after the owner says yes for this specific bot and Chief of Staff has confirmed the start time with the owner. Do one bot at a time. Do not start mid-task. Do not use this path on Chief of Staff.

A. **Write the handoff.** The current chat writes a pointer-only file of 60 lines or fewer. Include paths, sha12s, open-item one-liners, and the rules files to reread. No payloads, no pasted bodies, no secrets. Use the template below. Save it with the team filing rule, for example `<ops>/fresh_chat_handoffs/<bot>_fresh_chat_YYYY-MM-DD.md`.

B. **Check the handoff.** Confirm it is 60 lines or fewer, pointers only, and that every open item has a path or a "waiting on owner" line. Add missing paths. Keep secrets out: point to where credentials live and never paste their values.

C. **Open the fresh chat.** In the Grok Bot app, pick the same bot and start a new empty conversation. The old conversation stays where it is. Memory and routines belong to the bot, not the chat, so they carry over. Do not create a new bot, change the profile, move or pause routines, or mute or delete the old chat.

D. **Read and confirm.** The first message in the new chat points at the handoff file and asks the bot to read it, reread the listed rules files, and confirm in a short receipt: the handoff path and sha12, the open items it sees, and any path it cannot find. If the receipt is wrong, fix the handoff and confirm again before any new work starts. Leave the old chat open for rollback until the new chat has handled at least one real job cleanly.

Rollback: if the new chat is lost or wrong, go back to the old conversation and continue there. Do not delete the old chat. Do not create a replacement bot on this path.

Nothing in these steps sends, posts or spends anything.

### Same-bot handoff template (60 lines or fewer)

```markdown
# Same-bot fresh chat handoff
- Bot: <name> (id: <uuid>)
- Old chat: leave open for rollback; do not delete
- Written: <YYYY-MM-DD hh:mm ET>
- Trigger: <one line, between-job pause>
- Approved by: <path to the decisions log entry>
- Start time: Chief of Staff confirms with the owner first; do not start before that

## Rules files to reread (paths and sha12s only)
- <path> (sha12: )
- <path> (sha12: )

## Key files (paths and sha12s only)
- Job log: <box>/state/job_log.csv
- Decision log: <ops>/team_decisions_log.md
- Project changelog: <path>
- Latest deliverable or queue: <path> (sha12: )
- This handoff: <path>

## Open items (one line each, with a path)
- 1. <item> - <path or "waiting on owner">
- 2. <item> - <path or "waiting on owner">

## Do not
- Do not send, queue, schedule, or write to HubSpot or Notion unless the owner already approved that exact action in the decision log.
- Do not paste bodies, drafts, or secrets here. Point to the file.
- Do not start mid-task. Finish or park the old chat's in-flight job first.

## Confirm
New chat reads this file and the rules files, then replies with: handoff path, sha12, the open-item list it sees, and any missing path.

DO NOT ASSUME: <one line of what this chat must not guess>
```
