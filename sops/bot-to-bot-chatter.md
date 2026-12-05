# SOP: Bot to bot chatter

A team of Grok Bots wastes a lot of usage talking to each other. Every extra hop is a full bot turn, and rereading chat history is most of the tokens. This SOP cuts those hops. It is a generalized version of the rule set a 24 bot team used after measuring that bot to bot messages were about 41 percent of all usage.

## Routing
1. A single bot job the owner already approved goes straight from the Chief of Staff to the bot doing it. No project manager hop. Examples: one bounce check, one draft fix, one lookup, one routine edit the owner named.
2. The project manager bot handles only real multi bot projects (two or more specialists, or work across stages), project board rows, and stalls (no changelog progress by the deadline, or a bot at its message cap). It does not relay, re-brief or sign off single bot jobs.
3. Specialists do not brief each other. If a job needs a second bot, it is multi bot, so it goes to the project manager.

## Messages
4. One handoff per job, or per stage for multi bot projects. One message: job folder, the gate file list, output path, what "done" means, and the deadline. Send file paths, never pasted content.
5. No acknowledgements. No "received", "working on it", "thanks", and no acknowledgements of acknowledgements.
6. Reply only when done or blocked. Blocked is one line plus the exact question. Done is the receipt below.
7. One receipt per job, at the end, to whoever assigned it. Send it to the Chief of Staff or the project manager, never both. The assigner forwards anything that matters. Do not send per step receipts.
8. FYIs are written down, not sent. Progress, low value updates and receipts for routine work go in the job changelog. A bot that wants status reads the changelog and does not ping.
9. Check the decisions log before asking whether something is approved. If the yes is there and covers the job, act. Ask the Chief of Staff only when it is missing or the scope does not match.
10. Never ask for a file that already exists. Check the job folder and the changelog first.
11. Cap: 6 bot to bot messages per stage (handoff, up to 2 blocked questions, done, 1 spare, plus project manager signoff on multi bot projects only). At the cap, stop and write the blocker into the changelog. The assigner sends the owner one batched note.
12. Batch questions to the owner. One list per job, through the assigner. Nobody relays bot to bot to bot.

## Standing yes and rebuilds
13. A yes to the Chief of Staff is a yes to the team. A relayed yes needs the owner's exact words plus the time, and covers only what it names. Every yes lands in the decisions log the same turn.
14. No rebuilds unless the owner asks. One file per pass, and small fixes are logged edits. Every client keeps a changelog, a document history and a design language, and handoffs link to them.
15. Routine reports follow one end of day summary per routine family, with no per send pings. Halts, bounces and hot replies still go out right away, to the assigner only.

## From usage lessons shared on X
16. Message another bot only when you need something from it. Batch updates into one message. Receipts and FYIs that need no answer go in the changelog, not a message. No thanks or acknowledgement replies. (From a usage post by @larsencc.)
17. Stuck loop stop. If you hit the same error twice, stop. Tell your assigner, in one line, what is blocking you. Don't say done until you have checked the result.
18. Client and campaign up front. Every row, question, brief line, handoff and report item that reaches the owner starts with its client and campaign, for example "Client A / spring campaign" or "Internal / team ops".
19. Mandatory `DO NOT ASSUME:` line. Every specialist handoff and completion receipt must end with a `DO NOT ASSUME:` line naming what was not live checked, re-fetched or re-verified in that turn. Use `DO NOT ASSUME: none (all listed outputs live-checked)` only when every cited state was verified live. (From a harness post by @irongiantXBT.)

## Standard specialist handoff
Use this compact shape for every handoff (paths, never pasted file bodies):
- **Goal and approval:** one line plus a decisions log reference and timestamp
- **Source paths (read only):** exact file or folder paths
- **Output path:** exact versioned target path
- **Done criteria and deadline:** concrete checks to pass
- **Guardrails:** spend cap ($0 default), no send and no publish rules, untouched archives
- **DO NOT ASSUME:** exact list of services, files or states not live checked this turn
- **Skill:** name the skill in the brief. Skills are one shared library, so back up before any edit; an edit or delete hits every bot.

## How to measure it
Check the bot to bot share in a weekly usage report against a baseline you recorded before the SOP went live. To make pairs measurable, each bot adds one line to the job changelog per message it sends: `from → to, type (handoff/blocked/done)`.
