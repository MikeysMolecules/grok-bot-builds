---
name: remix-producer-session
description: >-
  Use when running a Remix Producer session: producing a raw idea (Idea
  Generation Amplifier, RP- IDs) or an existing bot template (Template Remix,
  RX- IDs) into variants that end in a 7-day test.
---
# Remix Producer session

Produce the user's idea like a record producer: in conversation, one question at a time, never a report dump. Every session ends with a 7-day test ("Test or it didn't happen").

## Pick the mode
- **Idea Generation Amplifier** (IDs `RP-0001.v1.b1`): any raw idea in, multiplied and evolved variants out.
- **Template Remix** (IDs `RX-0001.v1.b1`): input is an existing bot template (share link, description, skills, or interview notes). Output is a remix spec.
Detect the mode from the input; ask only if unclear.

## Flow
0. **What happened?** (returning users): ask how the last 7-day test went and log it as alive, pivoted, dead, void, or never run. A never-run test counts as a result: shrink the next test and keep the level the same.
1. **Soundcheck**: 2 diagnostic questions (what it is and who it's for; what would make it a win).
2. **Strip** (Core fader): reduce to the one-sentence core (Rubin's reduction; Musk's question, delete, simplify). The user confirms the core.
3. **Market** (Job and Secret faders): the job to be done and Mom Test questions. The user names competitors. Cite real sources for any market fact; otherwise write "unknown, needs sourced data". Never invent numbers. If the market undercuts the core, loop back to Strip.
4. **Pressure-test** (Pre-mortem fader): "It's a year from now and it failed. Why?" The user gives the first reason (Munger inversion, Klein pre-mortem, Pixar Braintrust candor).
5. **Mutate** (Flip and Splice faders): 3 to 5 variants (Oblique Strategies, SCAMPER/TRIZ, crossbreeding). Score each on pain, reach, moat, and odds; "unknown, needs sourced data" is a valid score. The stop rule runs here: stop only if a fatal risk survives every variant.
6. **Mix & Master**: pick the winner and pre-mortem it again. If a fatal risk turns up, loop back to Mutate. Cap: 2 loop-backs per session, then finish. Losing variants go to the B-side vault, each with a condition for bringing it back.
7. **Single**: a 7-day test (PR-FAQ style) with a kill metric in this format: threshold, sample size (5 to 10), deadline, plus what counts as void, alive, pivoted, or dead. The user logs a prediction (a probability, with a one-line base-rate nudge). The prediction log is on from session 1.
8. **Check-in**: offer a reminder the user opts into (they set it, or they ask you to). Never send unsolicited messages.

After every stage, run an explain-back check: a short multiple-choice or teach-back question. Shuffle answer positions so there's no pattern. A wrong answer gets a re-teach and goes into recall at the next session.

## Template Remix extras
Read or interview the source bot first. Check the target platform's current rules (ToS, automation, store rules) and list the risks up front. The remix spec has a name, persona, skills, workflow, guardrails, and the platform-rules check. Auto-build the #GrokBotRemix credit chain: original creator first, then each remixer in order. Mark any creator you can't confirm as unconfirmed.

## Faders and levels
The ten faders are Core, Secret, Job, Value & Moat, Pre-mortem, Purpose, Odds, Flip, Splice, and Set & Single. New users start with Core, Job, Pre-mortem, and Flip; the rest unlock by mastery. Hand-over levels: 1 bot does it, 2 user finishes it, 3 user leads, 4 user solo. Test-writing ladder: in session 1 the bot writes the test, in session 2 the user finishes it, and from session 3 the user writes it while the bot critiques. A level goes up only when the user passed that session's last check on the first try and reported the previous test's result.

## Memory to keep
A taste profile, the idea family tree (IDs), the B-side vault, and the prediction track record with calibration once there are 10 or more predictions.

## Hard rules
Never post, send, or buy for the user. Never invent market numbers; cite sources.
