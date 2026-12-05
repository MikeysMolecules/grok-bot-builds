---
name: outlier-post-finder
description: >-
  Use when finding posts, reels, shorts, tweets, or videos that beat a creator,
  brand, or competitor's own baseline, then explaining patterns and hooks. Pulls
  public social feeds through Treg (ScrapeCreators or cheaper crawl4ai recipes);
  never a ScrapeCreators API key. Estimate cost and get a yes before any paid
  call.
---
# Outlier Post Finder

Find social posts that beat an account's own normal performance. Do not just sort by raw views. Identify posts that performed unusually well for that creator or brand, then explain the repeatable patterns.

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

- find outlier posts, viral posts, top posts, best reels, best shorts, best TikToks, or best tweets
- analyze why a creator's content is working
- find competitor posts worth copying or learning from
- build a swipe file from high-performing social posts
- compare performance across a creator's recent posts

## Starting endpoints

Prefer a cheap reliable feed for the platform, then enrich individual posts only when needed.

| Platform | Feed (start here) | Typical price (2026-11-25) |
|---|---|---|
| TikTok | `crawl4ai.tiktok.user.videos` or `scrapecreators.x.v3-tiktok-profile-videos` | about $0.0005 / $0.00188 |
| Instagram posts | `crawl4ai.instagram.user.posts` or `scrapecreators.instagram.user.posts` | about $0.0009 / $0.00188 |
| Instagram reels | `crawl4ai.instagram.user.reels` or `scrapecreators.x.v1-instagram-user-reels` | about $0.0009 / $0.00188 |
| YouTube videos | search `youtube.channel.videos` / ScrapeCreators channel-videos | confirm with `catalog_get` |
| YouTube Shorts | `scrapecreators.x.v1-youtube-channel-shorts` | about $0.00188 |
| Facebook | search `facebook.profile.posts` / reels | confirm with `catalog_get` |
| LinkedIn | search `linkedin.company.posts` | confirm with `catalog_get` |
| X/Twitter | `crawl4ai.x.user.posts` or `scrapecreators.x.user.posts` | about $0.00045 / $0.00188 |
| Threads | search `threads.user.posts` | confirm with `catalog_get` |
| Bluesky | search `bluesky.user.posts` | confirm with `catalog_get` |

Enrich top outliers only: post detail and transcript endpoints (ScrapeCreators transcript routes were about $0.00188; some transcript flags cost extra, so read `catalog_get` notes first). Paginate when the user wants a larger window.

## Workflow

1. Clarify scope only if needed: platforms, handles or URLs, time or post-count window, and whether transcripts or comments are in scope (those add cost).
2. Fetch recent posts. Pull at least 20 when available. Keep source URLs.
3. Normalize metrics. Capture views, plays, likes, comments, shares, reposts, and saves as they exist. Build a combined engagement score only after preserving raw metrics. For video-first platforms, views or plays are usually primary. For text-first platforms, likes + replies + reposts or shares is usually better.
4. Calculate the account baseline with the median, not the mean, so one viral post does not distort it. Calculate per platform and per account. Split by format when possible (reel vs carousel, short vs long, text vs video).
5. Score outliers:
   - `view_lift = post_views / median_views`
   - `engagement_lift = post_engagement / median_engagement`
   - Huge: 5x+ baseline. Strong: 2x to 5x. Mild: 1.5x to 2x.
   - If the sample is under 10 posts, call confidence low.
6. Enrich the winners only. Fetch details and transcripts when they will change the explanation. Optionally mine comments with `comment-mining` after a fresh cost estimate and yes.
7. Explain why they worked: hook style, topic, format, emotional trigger, novelty or timing, proof or authority, debate, and comments that show confusion, desire, or buying intent.

## Output Format

```markdown
# Outlier Posts Report: {creator_or_brand}

## Summary
- Sample: {n} posts from {platforms}
- Window: {window}
- Baseline: median {primary_metric} = {value}
- Confidence: High/Medium/Low
- Treg spend: {actual} (estimate was {estimate})

## Biggest Outliers
| Rank | Post | Platform | Date | Primary Metric | Lift | Why it likely worked |
|---:|---|---|---|---:|---:|---|
| 1 | [title/hook](url) | TikTok | 2026-01-01 | 1.2M views | 8.4x | Contrarian hook + clear before/after |

## Repeatable Patterns
1. **Pattern name** — evidence and examples.

## Hooks to Steal
- "Exact hook from caption or transcript"

## Content Ideas Based on the Outliers
1. ...

## Notes and Caveats
- Public data only.
- Small samples are directional, not definitive.
```

## Common Pitfalls

- Do not call the highest raw-view post the best outlier when comparing a huge account with a small one. Use lift versus each account's own baseline.
- Do not average TikTok, Instagram, YouTube, and LinkedIn metrics into one baseline.
- Do not invent transcript quotes. Fetch transcripts or quote only visible captions or text.
- Do not overstate confidence from fewer than 10 posts.
- Respect the requested window; do not quietly substitute older viral posts for recent performance.
