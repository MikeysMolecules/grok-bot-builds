# Bot Budget Guard (and Bot Budget Guard 2)

The budget and waste watcher for the team. The listing reads: "Your bots need a Bot Budget Guard. Tracks every job. Measures before it cuts. You stay in charge." Bot Budget Guard 2 is a fresh copy made when the first chat grew long and costly, and it went live in place of the original after the owner approved the switch.

**GrokBot.Rocks listing:** [https://builder.grokbot.rocks/bot/CFNwEKsM5nPPRQhPVZMCD/](https://builder.grokbot.rocks/bot/CFNwEKsM5nPPRQhPVZMCD/)
**Share link:** [https://x.ai/bot/CFNwEKsM5nPPRQhPVZMCD](https://x.ai/bot/CFNwEKsM5nPPRQhPVZMCD)

**Origin:** Original build by @MikeysMolecules

## How it works

Keeps keeping the team inside a weekly usage budget and audits bots and routines for things to cut, merge or slow down.

Runs a waste watch that flags job folders gaining two or more new versions within an hour, and records checker cost and stop events during pilots.

The fresh copy move followed the [`bot-fresh-copy-handoff`](../../skills/bot-fresh-copy-handoff) skill: write a one page handoff, build the copy, test it with about ten checks, switch with the owner's yes, then wait a clean week before anything is deleted.

## Rules

- Read only. It never changes anything without the owner's yes.

## Remix credit

Original template.

## Skills in this repo

- [`usage-and-efficiency-guard`](../../skills/usage-and-efficiency-guard/SKILL.md)
- [`spend-guard`](../../skills/spend-guard/SKILL.md)
- [`bot-fresh-copy-handoff`](../../skills/bot-fresh-copy-handoff/SKILL.md)
