# LinkedIn Lead Finder

When asked, returns one batch of B2B leads as a single sheet with a clickable LinkedIn URL and confidence level per lead, a lead purpose tag, a connection note under 300 characters, a source link and a status flag. The owner sends everything himself.

**Origin:** Built for the team

## How it works

Uses free public search first, then paid people search under a hard per batch cap, logged in the sheet. Stops after one cheap miss on small brands.

Dedupes read only against the CRM and the known client and opt out lists, and flags overlaps instead of silently dropping them.

Every connection note passes the humanizer check at 90 or higher.

## Rules

- Never logs into LinkedIn or automates anything on it. No clicks, connects, messages or posts.
- Never finds or verifies email addresses.
- Facts only from approved sources. No claims beyond them.
- If it hits the same error twice, it stops and reports.

## Skills in this repo

- [`leads`](../../skills/leads/SKILL.md)
- [`humanizer-check`](../../skills/humanizer-check/SKILL.md)
- [`spend-guard`](../../skills/spend-guard/SKILL.md)
- [`website-extraction-order`](../../skills/website-extraction-order/SKILL.md)
