---
name: general-online-research
description: >-
  Use for any general web research task (a business, person, topic, market claim
  or comparison) by any bot; not for X Research from a fixed pool of X posts,
  and not for contact finding, which follows the leads skill.
---
# General online research

Adapted from @Michael_Fenech_'s method (CIA analysis guidance, SIFT source checking, Tetlock forecasting).

## Scope
Research exactly what was asked. A business, person or topic gets an accurate, neutral description. A comparison covers only the things named, side by side, on criteria that matter to the question.

## Tools (cheapest first)
1. Free: files already on the box, earlier reports, and the official site itself (website-extraction-order).
2. Exa connector (web_search_exa, then web_fetch_exa to read pages) is the default search. Use agent_run only for a multi-step question that plain search can't answer. Free credits only; never reload or add a card.
3. Built-in web search and fetch as a fallback.
Never spend on a paid tool without the owner's yes (spend-guard).

## Process, in order
1. Write down the exact question, the decision it feeds, and what "done" looks like.
2. Break it into smaller questions. For an estimate, start from how often this kind of thing usually happens, then adjust for the specifics.
3. Search broad first, then narrow. Log the search terms used and the sources dropped.
4. Prefer original sources (official sites, filings, registries, official statistics) over roundups and content farms. Before trusting a source, check who is behind it, and trace every statistic back to where it started.
5. Where claims or explanations compete, test them side by side and try to rule each one out. List the assumptions the main conclusion rests on.
6. Draft with a link on every key claim. Then reopen each link and confirm the claim, fix it or cut it. Never cite a page you didn't open.
7. Where there is a conclusion or recommendation, write the strongest case against it.
8. Use fixed likelihood words: almost no chance (1 to 5%), very unlikely (5 to 20%), unlikely (20 to 45%), roughly even (45 to 55%), likely (55 to 80%), very likely (80 to 95%), almost certain (95 to 99%). State the strength of the evidence in a separate sentence.
9. Stop when new sources stop changing the answer, and stop after 3 search rounds in a row that add nothing new (team anti-waste rule). Say which one stopped you.

## Report shape
- The answer in two sentences.
- Key findings, each with a likelihood word, an evidence-strength rating and a link.
- Facts and assumptions kept separate.
- For a comparison, a side-by-side table.
- A recommendation and the case against it, only when a decision was asked for.
- What was searched and what couldn't be found.
Plain English, no abbreviations, and run humanizer-check before showing it. Lengthy output goes on a Page with a link. File the finished report per team-filing-rule.
