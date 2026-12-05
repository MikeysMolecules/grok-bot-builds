---
name: comment-mining
description: >-
  Use when mining public comments and replies for questions, objections, pain
  points, buying intent, and exact audience language from TikTok, YouTube,
  Instagram, Facebook, Reddit, or Rumble. Calls Treg endpoints, not a
  ScrapeCreators key. Estimate cost and get a yes before any paid call.
---
# Comment Mining

Mine public comments for what people actually ask, complain about, want, misunderstand, or repeat. The output should help with product research, content ideas, copywriting, objection handling, and audience understanding.

## Data layer (Treg only)

Do not set or request a ScrapeCreators API key. All live social and ad data goes through Treg: `catalog_search`, then `catalog_get` for the exact price and parameters, then `call`.

Before any paid Treg call:

1. Load `spend-guard`.
2. `catalog_get` the endpoint and use that listed price (prices drift).
3. Estimate the job total, show the plan and a cap, and get the owner's yes for that exact run. A yes to *build* these skills is not a yes to *run* them.
4. Prefer a $0 or cheaper reliable provider of the same capability when it returns the needed fields. As of 2026-11-25, ScrapeCreators catalog calls were about $0.00188; `crawl4ai.web.scrape` and routed `treg.web.extract` were about $0.00025; some crawl4ai social recipes were cheaper than ScrapeCreators (TikTok profile videos about $0.0005, Instagram posts or reels about $0.0009, X posts about $0.00045). Official Meta ad library tools on Treg can be $0. Confirm at run time.
5. Log each spend (tool, units, cost, job) to `<box>/state/job_log.csv`. If the log cannot be written, stop before further spend. If the Treg balance check fails, stop and ask; do not call paid tools blind.
6. Failed 4xx or 5xx provider calls are free. Do not retry a 4xx on another provider. Send an Idempotency-Key when a call may need a safe retry.
7. Public data only. Never promise logged-in or private data. Do not invent quotes, spend, targeting, or metrics.

IDs below are starting points as of 2026-11-25. Always search and `catalog_get` at run time; IDs and prices change. Pass handles without `@` and hashtags without `#`.

Adapted from ScrapeCreators social-media-research-skills (MIT License, Copyright (c) 2026 ScrapeCreators), https://github.com/ScrapeCreators/social-media-research-skills, rewritten to use Treg instead of a ScrapeCreators key.


## When to Use

Use this skill when the user asks to:

- analyze comments on a TikTok, YouTube video, Instagram Reel, Facebook post, Reddit post, or Rumble video
- find audience questions, objections, complaints, or buying intent
- extract voice-of-customer language
- find content ideas from comments
- understand sentiment around a post, creator, product, or topic

## Starting endpoints

| Platform | Start here | Typical price (2026-11-25) |
|---|---|---|
| TikTok comments | search `tiktok.video.comments` (ScrapeCreators path `/v1/tiktok/video/comments`) | confirm; ScrapeCreators about $0.00188 |
| TikTok replies | search `tiktok.video.comment.replies` | confirm |
| YouTube comments | `crawl4ai.youtube.video.comments` or official `youtube.youtube.video.comments` ($0 when available) or `scrapecreators.youtube.video.comments` | about $0.0009 / $0 / $0.00188 |
| YouTube replies | search `youtube.video.comment.replies` | confirm |
| Instagram comments | `scrapecreators.instagram.post.comments` | about $0.00188 |
| Facebook comments / replies | search `facebook.post.comments` | confirm |
| Reddit comments | search `reddit.post.comments` | confirm |
| Rumble comments | search `rumble.video.comments` | confirm |

Use the post or video URL when possible. Paginate when the user wants depth; each page is a billed call unless the catalog says otherwise.

## Workflow

1. Fetch comments. Preserve comment text, public author, like or upvote count, timestamp, and source URL.
2. Clean lightly. Remove obvious spam and duplicates. Keep slang, misspellings, and emotional wording when it is useful customer language. Do not over-normalize exact quotes.
3. Classify each useful comment: questions, objections, complaints or pain points, praise, confusion, requests or feature ideas, buying intent, controversy or debate, jokes or culture signals.
4. Cluster themes. Group similar comments. Score themes by frequency and intensity. Highlight exact quotes for each theme.
5. Turn insights into actions for the user's goal: content ideas, FAQ ideas, landing page copy angles, product ideas, objection-handling bullets, or sales and support notes.

## Output Format

```markdown
# Comment Mining Report

## Summary
- Source(s): {urls}
- Comments analyzed: {count}
- Confidence: High/Medium/Low
- Treg spend: {actual} (estimate was {estimate})

## Top Themes
| Theme | Type | Frequency | Intensity | Representative quote |
|---|---|---:|---|---|

## Audience Questions
- "..."

## Objections and Concerns
- **Objection:** ...
  - Evidence: "..."
  - Response angle: ...

## Buying Intent / Demand Signals
- "..."

## Exact Language to Reuse
- "..."

## Content Ideas From Comments
1. ...
```

## Quality Guardrails

- Label sample size and confidence.
- Separate one loud comment from a repeated pattern.
- Preserve exact quotes for useful language.
- Avoid claiming broad market sentiment from one post's comments.
- Call out moderation or platform bias when relevant.
- Do not include personally identifying details unless they are already public and necessary.
- Do not treat bot or spam comments as audience signal.
- For Reddit, read both the original post and the comments.
