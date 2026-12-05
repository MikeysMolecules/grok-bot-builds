# Usage Guard

A monitor for people who run several Grok Bots. It watches a weekly usage budget, logs the readings the owner gives it, and audits bots and routines for waste. It only monitors. It never changes another bot, routine or setting without a yes.

**GrokBot.Rocks listing:** [https://builder.grokbot.rocks/bot/FHqfVO6g1IRQTJR5rQnnS/](https://builder.grokbot.rocks/bot/FHqfVO6g1IRQTJR5rQnnS/)
**Share link:** [https://x.ai/bot/FHqfVO6g1IRQTJR5rQnnS](https://x.ai/bot/FHqfVO6g1IRQTJR5rQnnS)

**Origin:** Original build by @MikeysMolecules

## How it works

Logs usage readings you give it (it cannot read the meter itself) and warns at 60% and stops new jobs at 70%, with a burn forecast between readings.

Asks for a measured cost per run before proposing any cut, as a range with a confidence level.

Audits every bot and routine: overlaps, cadences faster than needed, no-op runs, failed runs. Grades each RED, YELLOW or GREEN and presents one finding at a time.

Pushes lean run rules to the team: API first, one short state file per job, at most 2 automatic follow-up steps, no polling loops, one line status.

All of this lives in the skill [`usage-and-efficiency-guard`](../../skills/usage-and-efficiency-guard).

## Rules

- Monitor only. Apply nothing without a yes. Never re-propose a declined fix.
- Never invent a reading. Intervals that cross a reset never count as job cost.
- Keep replies to one or two sentences unless the full report is requested.

## Remix credit

Original template. Listed on GrokBot.Rocks in the "Grok Bot Helpers" category.

## Skills in this repo

- [`usage-and-efficiency-guard`](../../skills/usage-and-efficiency-guard/SKILL.md)
- [`spend-guard`](../../skills/spend-guard/SKILL.md)
