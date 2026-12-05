---
name: ad-library-teardown
description: >-
  Use when tearing down active Meta, Google, or LinkedIn ads for hooks, offers,
  CTAs, transcripts, landing-page claims, and test ideas. Uses Treg (prefer the
  $0 Meta ad library when it works; ScrapeCreators and crawl4ai otherwise);
  never a ScrapeCreators key. Estimate cost and get a yes before any paid call.
---
# Ad Library Teardown

Analyze public ads to understand a competitor's messaging, offers, creative strategy, and testing angles. The output should be a practical teardown a marketer can use to write better ads or decide what to test.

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

- analyze a competitor's active ads
- search Meta/Facebook, Google, or LinkedIn ad libraries
- extract ad hooks, CTAs, claims, offers, and landing page angles
- compare ad messaging across competitors
- summarize video ad transcripts
- generate ad test ideas from competitor ads

## Starting endpoints

Prefer $0 official libraries when they return the needed fields.

| Library | Search or list | Detail / transcript | Typical price (2026-11-25) |
|---|---|---|---|
| Meta / Facebook | Official `meta-ad-library.meta-ads.library.advertiser` or `.search` ($0); fallback `scrapecreators.x.v1-facebook-adlibrary-company-ads`, `...-search-ads`, `...-search-companies` | ScrapeCreators ad detail / `...-facebook-adlibrary-ad-transcript` | $0 official; ScrapeCreators about $0.00188 |
| Google | `scrapecreators.x.v1-google-adlibrary-advertisers-search`, `scrapecreators.x.v1-google-company-ads` | ScrapeCreators Google ad detail | about $0.00188. `get_ad_details=true` on company ads can be much more expensive (historically 25 credits). Read `catalog_get` and get a fresh yes before turning that flag on. |
| LinkedIn | `scrapecreators.x.v1-linkedin-ads-search` | `scrapecreators.x.v1-linkedin-ad` | about $0.00188 |

Landing pages: `crawl4ai.web.scrape` or routed `treg.web.extract` (about $0.00025). Do not use `crawl4ai.web.crawl` for a few landing pages; that job was about $0.13.

## Workflow

1. Find the advertiser. Use company search when the user gives only a brand name. Use domain, advertiser, or page IDs when available.
2. Fetch active ads unless the user asks for historical analysis. Capture platform, advertiser or page, ad ID, start date, creative type, text, headline, CTA, destination URL, and source URL.
3. Fetch details for representative ads only. For video Meta ads, fetch transcripts when hooks or claims are the goal.
4. Cluster messaging: pain point, persona, offer, proof, feature or benefit, objection handled, comparison, urgency or discount.
5. Extract swipeable elements: hooks, headlines, primary text patterns, CTAs, claims, offers, and visual concepts.
6. Read destination landing pages with the cheap page extract, then pull claims and offers from the page itself.
7. Recommend tests from repeated patterns and gaps, not random ideas.

## Output Format

```markdown
# Ad Library Teardown: {brand}

## Summary
- Ads analyzed: {count}
- Platforms: Meta / Google / LinkedIn
- Main positioning:
- Strongest repeated offer:
- Treg spend: {actual} (estimate was {estimate})

## Messaging Angles
| Angle | Evidence | Example ads | Notes |
|---|---|---|---|

## Hooks and Headlines Swipe File
- "..."

## Offers and CTAs
| Offer | CTA | Platform | Example |
|---|---|---|---|

## Video Transcript Notes
- [Ad](url): summary, hook, best quote

## Landing Page Claims
- [Page](url): ...

## What They Appear to Be Testing
1. ...

## Recommended Tests for Us
1. ...

## Sources
- [Ad](url)
```

## Common Pitfalls

- Do not claim an ad is winning just because it is active. Say it is active or repeated; performance is not public unless the endpoint returns it.
- Do not ignore repeated ads. Repetition is often a useful signal.
- Do not invent spend, conversion rate, or targeting unless public data includes it.
- Do not skip video transcripts when the user asks for hooks or messaging from video ads.
- Do not turn on expensive detail flags without a listed price and a yes.
