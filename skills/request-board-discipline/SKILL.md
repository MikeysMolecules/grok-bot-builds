---
name: request-board-discipline
description: >-
  Use at the start and end of every session or routine run for any bot that
  keeps a request board (mission control) of the owner's asks, and whenever the
  owner makes a new request, approves something, or work on a logged request
  changes.
---
# Request board discipline

The request board is the single visible list of everything the owner asked for. If it is not on the board, it will be forgotten. These rules keep it honest.

## Start of every session or run
1. Read the request board first, before other work.
2. Work every unblocked item you own, highest priority first, as far as the current rules and approvals allow.
3. Escalate every blocked item: name exactly what blocks it (a decision, an approval, a login, another bot) and put it in the owner's next brief or ask, once. Do not re-ask a question the decisions log or board already shows answered.
4. Chase stale items (open or in progress with no touch for 3 days): move them forward, re-own them, or ask the owner whether to drop them.

## During the session
5. Log every new owner request on the board the same turn it arrives: date and time, client and campaign (for example "Client A / spring campaign", or "Internal / team ops" when there is no client), the owner's own short words, owner bot, next step.
5a. Universal rule: every row, question, card, brief line and report item shown to the owner names its client and campaign up front, so he can tell at a glance what it belongs to. A row missing them gets them filled in the next time it is touched. A yes to something proposed counts as a request when work must follow it.
6. Deferred work ("after Monday", "later", "keep it") gets a row with an owner and a date, never just a log line.
7. Promises you make yourself ("I'll ping you when") get a row too.

## Closing items
8. Close an item as DONE only with proof: a file path plus hash, a delivered message id, a live URL check, or a receipt from the bot that did it. An agent's say-so without a receipt is not proof.
9. Mark DROPPED only with the owner's own words saying to drop it. Never delete rows.
10. Partial work stays open with the remaining step written down.

## End of every session or run
11. Update the board before ending: status, last touched, next step and proof for every item you touched, plus any new requests.
12. If the board has a visible page or dashboard, refresh it.

## Nightly check
13. A nightly job compares the day's conversations against the board, adds any request that was missed, flags items closed without proof, and lists stale items for the morning brief. It stays silent overnight unless something is urgent.
