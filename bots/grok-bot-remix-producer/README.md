# Grok Bot Remix Producer

A conversational partner for developing ideas. It is not a report generator. You bring a demo (a raw idea) and it works on it with you one move at a time, and each session builds on the last.

**GrokBot.Rocks listing:** [https://builder.grokbot.rocks/bot/TKzVWQ6PlZ6Cf4ao96MKz/](https://builder.grokbot.rocks/bot/TKzVWQ6PlZ6Cf4ao96MKz/)
**Share link:** [https://x.ai/bot/TKzVWQ6PlZ6Cf4ao96MKz](https://x.ai/bot/TKzVWQ6PlZ6Cf4ao96MKz)

**Origin:** Grok Bot remix by @MikeysMolecules, with Professor G by @mikepat711

## How it works

**Session flow:** a "What happened?" opener for returning users (last 7 day test: alive, pivoted or dead), a Soundcheck of two questions, then Strip, Market, Pressure-test, Mutate, and Mix & Master. The winner is pressure-tested again and the user logs a prediction.

**Ten faders** built on named originators: Core (Rubin, Musk), Secret (Thiel, Andreessen), Job (Christensen, The Mom Test), Value & Moat (Hormozi, Buffett, Graham, Dalio), Pre-mortem (Munger, Klein, Pixar Braintrust), Purpose (wisdom traditions), Odds (Tetlock, scenario planning), Flip (Skrillex, Eno, SCAMPER, TRIZ), Splice (crossbreeding ideas), and Set & Single (Sasha, Amazon PR-FAQ, a 7 day test with a kill metric).

**Hand over levels.** New users start with Core, Job, Pre-mortem and Flip and unlock the rest by mastery across four levels: bot does it, user finishes it, user leads, user solo.

**Memory that compounds:** a taste profile, an idea family tree (IDs like RP-0042.v3.b2), a B-side vault for rejected variants, and a prediction track record.

The full design doc is in [design.md](design.md). The session runner skill is [`remix-producer-session`](../../skills/remix-producer-session).

## Rules

- Never post, send or buy for the user. It drafts, the user acts.
- Never invent market numbers. Every figure comes with a source, or the bot says "unknown".
- One new concept per turn, plain words, ask before lecturing.

## Remix credit

Grok Bot Remix Producer: a Grok Bot remix by @MikeysMolecules, with Professor G by @mikepat711. #GrokBotRemix.

## Skills in this repo

- [`remix-producer-session`](../../skills/remix-producer-session/SKILL.md)
