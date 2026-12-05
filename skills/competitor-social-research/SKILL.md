---
name: competitor-social-research
description: >-
  Use when comparing competitors' public social strategy (profile, cadence,
  formats, outliers, gaps) across TikTok, Instagram, YouTube, LinkedIn,
  Facebook, X, Threads, or Bluesky, and producing a practical brief. Uses Treg,
  not a ScrapeCreators key. Estimate cost and get a yes before any paid call.
---
# Competitor Social Research

Analyze what competitors are doing on social and what appears to be working. Combine profile data, recent posts, outlier analysis, and optionally transcripts or comments into a practical competitor brief.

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

- compare competitors on TikTok, Instagram, YouTube, LinkedIn, Facebook, X, Threads, or other social platforms
- find what content is working in a niche
- benchmark posting frequency, formats, topics, and engagement
- identify content gaps or opportunities
- build a social strategy from competitor research

## Starting endpoints

Profile first, then a comparable recent feed per competitor. Prefer cheaper reliable profile and feed tools when they have the needed fields.

| Platform | Profile start | Feed start |
|---|---|---|
| TikTok | search `tiktok.user.profile` | `crawl4ai.tiktok.user.videos` or `scrapecreators.x.v3-tiktok-profile-videos` |
| Instagram | search `instagram.user.profile` | `crawl4ai.instagram.user.posts` / `scrapecreators.instagram.user.posts`; reels as needed |
| YouTube | search `youtube.channel.profile` | channel videos / `scrapecreators.x.v1-youtube-channel-shorts` |
| LinkedIn | `crawl4ai.linkedin.company.profile` or `scrapecreators.x.v1-linkedin-company` | search `linkedin.company.posts` |
| Facebook | search `facebook.profile` | search profile posts / reels |
| X/Twitter | `crawl4ai.x.user.profile` or `scrapecreators.x.user.profile` | `crawl4ai.x.user.posts` or `scrapecreators.x.user.posts` |
| Threads | search `threads.profile` | search `threads.user.posts` |
| Bluesky | search `bluesky.profile` | search `bluesky.user.posts` |

For outlier scoring, follow `outlier-post-finder`. For comment themes, follow `comment-mining`. Each add-on needs its own cost estimate and owner yes.

## Workflow

1. Define competitors and platforms. Use provided handles or URLs. If only company names are provided, search profiles first and confirm likely matches when names collide.
2. Fetch profile snapshots: followers or subscribers, bio or positioning, links, and public metadata.
3. Fetch recent content in comparable windows. Track source URLs, dates, captions, formats, and metrics.
4. Find outliers per competitor using each account's own median baseline. Do not compare raw views between a huge brand and a small brand without context.
5. Analyze content strategy: pillars, formats, hook styles, posting cadence, offers or CTAs, founder or creator presence, and comment patterns.
6. Find gaps and opportunities: topics competitors avoid, formats that overperform but few use, unanswered audience questions, weak or repetitive hooks, and platform whitespace.

## Output Format

```markdown
# Competitor Social Research Brief

## Executive Summary
- Biggest opportunity:
- Competitor to study closest:
- Content format to test first:
- Treg spend: {actual} (estimate was {estimate})

## Competitor Snapshot
| Competitor | Platforms | Audience size | Posting cadence | Best-performing format | Notes |
|---|---|---:|---|---|---|

## What Is Working
### Competitor A
- Content pillars:
- Outlier examples:
- Hooks/formats:

## Cross-Competitor Patterns
1. ...

## Gaps and Opportunities
| Opportunity | Evidence | Suggested test |
|---|---|---|

## Recommended Content Tests
1. ...

## Sources
- [Post/profile](url)
```

## Common Pitfalls

- Do not compare competitors only by follower count. Engagement and outlier lift matter more.
- Do not mix platforms without platform context. A good LinkedIn post and a good TikTok are different artifacts.
- Do not assume a profile match from a company name if several brands share the name.
- Present inferred strategy as inference ("appears to" or "suggests"), not as inside knowledge.
