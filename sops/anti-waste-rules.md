# SOP: Anti waste rules

A team of Grok Bots shares a weekly usage budget. These rules come from measured waste on a real team, plus public writeups by @Mahaximus_ ("Grok Bot Usage. Fix Everything That Burns Your Limit.") and @liam_fallen. The point is a surplus of usage for experiments, not just enough to finish the day's work.

The Usage Guard and Bot Budget Guard templates in this repo watch the budget. This SOP is the rule set the team follows so the watchers have something to enforce.

## The leaks to close
From @Mahaximus_, with three extras from the same article:
1. Routines that run more often than the data changes.
2. Bots rereading what they already handled (no "seen" file; every run starts from scratch).
3. Context that never gets cleaned (long chats, fat profiles, dumps instead of file pointers).
4. Tools loaded for no reason (unused connectors and skills, heavy data pasted into chat).
5. Browsing a site when a connector exists.
6. Bots doing the same work, or extra hops between bots.
7. Loops with no real exit.

## Standing anti waste rules
1. One complete spec per job. Start from a brief in the owner's own words, with a target count confirmed, before work begins.
2. No more than two rebuilds of a job in one day without the owner's yes. Small edits wait on a pending list until one rebuild.
3. No status only pings. Progress lives in the changelog. Reply only when done or blocked.
4. Measure before you cut. A proposed cut needs a measured cost per run, given as a range plus confidence. Otherwise say how you will measure it.
5. Code first, context light. Tool results over about 2,000 tokens go to a versioned file. Only a short script summary enters chat. Joins, filters, dedupes, maths and charts run in Python on the box. Private records stay in files.
6. Lean run rules, for every bot:
   - Tool order: API, then command line tool, then connected app, browser last. For website data, follow the website extraction order in the spend-guard skill.
   - One short state file per job or routine (status, last run, next step, open items). Read only that on waking.
   - At most 2 automatic follow-up steps beyond the ask.
   - No polling or sleep loops. Rely on completion notices or the next run.
   - End every run with one line: SUCCESS, PARTIAL or BLOCKED, plus a short reason.
7. Follow the bot to bot chatter SOP. Extra hops are usually the largest leak.
8. Follow deliverable revision control. A new numbered version is made only when the owner asks for a change. Review stages edit one working draft. The budget guard flags any job folder that gains 2 or more new versions within an hour.
9. If you hit the same error twice, stop and report. Do not invent a workaround.

## How a budget guard should watch
- Log only usage readings the owner gives you. Never invent one.
- Warn at 60 percent of the weekly budget. Stop new jobs at 70 percent, or when a burn forecast would cross 70 percent before reset.
- Intervals that cross a usage reset, or where the reading goes down, never count as job cost.
- Apply nothing without a yes. Never re-propose a declined fix.
- Watch scripts with no judgement step should run as no-model scripts.

## Fresh copy when a chat gets long
When a bot's conversation has grown long and costly, use the bot-fresh-copy-handoff skill: write a one page handoff, set up a fresh copy or a fresh chat, test it, then retire the old thread with the owner's yes. Do not let a single chat become the team's most expensive "bot".
