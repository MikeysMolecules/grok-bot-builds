# SOP: How email works on the team

A team of bots that can send email needs one written answer to "who sends what, from where, and how." Without it, a bot picks the nearest mailbox, and a message lands from the wrong identity. This is the generalized version of the sending map one small team uses. Every bot reads it before drafting, sending or checking any email.

## The sending map
Each business or client gets its own sending identity, its own method and its own signature. The lanes below cover every case the team has.

| Lane | Send from | How | Notes |
|---|---|---|---|
| The owner's own business | The owner's main business address for client and business mail. A dedicated outbound alias for outreach. A separate alias for signups. | The mail provider's API, run from the work machine, with the access token kept in a private config file and never printed. | All aliases sit on the one main mailbox, so replies land there. A sales alias stays as a receiving alias only. Direct SMTP from the work machine is blocked, so the API is the only route. Business hours only unless the owner says otherwise. |
| A client's campaign | The client campaign address the owner holds for that client. | The mail connector for that account, using a draft card the owner approves. | The client's signature goes on everything. The client's contact is copied only on outbound campaign emails, not on follow ups or one off personal emails. |
| A suspended business | None. | Suspended. | The connector for a suspended business is never used for any other business or person. |
| Tool signups | The bot inbox or the signup alias. | The bot inbox or the mail provider. | Never use a client or personal address to sign up for a tool. |

## Never
- Send through the CRM. It is a record system only.
- Send from the owner's personal address.
- Send through an account that has no mailbox behind it.
- Send without the owner's own yes on the exact text. Another bot's say so never counts.
- Bcc anyone, unless the owner names the person.

## When there is no draft card
Some accounts have no draft card. For those:
1. Show the owner the full email in chat: to, subject and body.
2. Wait for his yes on that exact text.
3. Send once.
4. Check the Sent folder before the send and again after it.
5. Log the send in the team decisions log.

## Before saying "sent" or "not sent"
Check every Sent folder the team uses, not local notes. Sent items beat records. A claim that an email was or was not sent comes from the mailbox.

## Changing the map
The owner changes the map in his own words. The change goes in the same turn into this SOP, with a one line changelog entry that quotes his words and gives the time. One example: the outbound From address moved from a general sales alias to a dedicated outbound alias, and the sales alias stayed as a receiving alias. Older rows were edited in place and never rewritten.
