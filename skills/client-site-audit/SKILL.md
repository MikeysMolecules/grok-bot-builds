---
name: client-site-audit
description: >-
  Use for any client or prospect website evaluation or SEO/local/AI-visibility
  audit, plus its operations check (leads, bookings, quote follow-up, double
  entry, reviews), a competitor swap test, an accessibility check (WCAG 2.1 AA),
  a scored 10 step local SEO checklist, a phone map check, and an optional
  modern web code scan, so it never comes back empty: Treg first for paid data,
  free tools second, recommend a tool when deeper data is needed, and pitch one
  fix.
---
# Client site audit SOP

Standing rule: always default to Treg for paid data, never come up empty on an evaluation or audit, and when deeper tool research is needed, recommend exactly what is needed.

## Before starting
1. Follow website-extraction-order for reading the site, and spend-guard for money.
2. Check the Treg balance (`balance`). Treg spend for audits is pre-approved by this rule. Pin the cheap endpoints below. Keep each audit at $1 or less. Above that, ask the owner first and give the price.
3. Before any Treg call over 1 cent, read `catalog_get` for the exact price. Log every call id and cost in the audit's working notes.

## Data sources, in order (Treg first)
For each section, try the sources in order and stop at the first one that returns real data.

| Section | 1. Treg (pinned) | 2. Free fallback | 3. Last resort |
|---|---|---|---|
| Backlinks / referring domains | `seranking.web.backlinks.list`, `seranking.web.linking_domains.list` (~$0.0002) | Common Crawl webgraph (customdatasets.com/webgraph/api/domain/{domain}), Ahrefs free DR | Other Treg backlink providers via `catalog_get('treg.web.backlinks.summary')` |
| Keyword volume / difficulty | `serpstat.google.keywords.volume` ($0.0005), then `seranking.google.keywords.volume`. Never the default `treg.google.keywords.volume` router (can bill $0.09). | Google Trends (relative only) | Google Ads Keyword Planner if an Ads key is connected |
| Maps / local pack, grid across service area | `crawl4ai.google.serp.maps` ($0.00015/point, spot-check vs one Serper result first), Treg Serper (~$0.001) | Leftover Serper credits | `serpapi.x.google-maps` ($0.015) only for a few points |
| AI answer mentions | `dataforseo.x.ai-optimization-llm-mentions-target-metrics-live` and `...search-mentions-live` (~$0.10 each, 2 to 4 calls) | Manual checks of AI answers, HubSpot AI Search Grader, public snapshot tools | Note that the index covers ChatGPT and Google AI Overviews |
| Speed / Core Web Vitals | n/a | PageSpeed API with our own key | Lighthouse locally |
| Google Business Profile, rating, reviews | Treg business listings (`dataforseo.x.business-data-business-listings-search-live`, ~$0.013) | Places lookup, Serper maps | Read the public profile page |
| SSL, DNS, SPF/DKIM/DMARC, headers, on-page, schema | n/a | Plain scripts (openssl, dig, curl), page fetch | n/a |

Typical full audit: about $0.30 to $0.40 (147-point grid, 30 keywords, 3 mention calls).

## Operations check (where the business leaks money)
Adapted from Mike Scully's 30-minute AI audit. The site is only what customers see, so also follow a customer from first contact to review. About six minutes per area, $0, public or owner-provided information only.

1. **Leads: how fast do they reply?** List every place leads come in (form, phone, Google profile, Facebook, Yelp). Note the stated response promise, whether the form confirms anything, and what a visitor sees after hours. Never submit a fake enquiry or test their form or phone as a pretend customer without the owner's yes for that specific business.
2. **Bookings: how do people book?** Online link, phone only, or back and forth by email. Lots of back and forth means a booking link and reminders.
3. **Follow-up: what happens after a quote?** Does anyone chase a quote that goes quiet? Usually nobody does, and that is money left on the table.
4. **Admin: what gets typed twice?** Information copied between forms, invoices, spreadsheets and calendars can almost always be automated.
5. **Reviews: do they ask every customer?** Compare review count and recency to jobs implied by the business size. A same-day review request is one of the easiest wins.

### Pick one fix to pitch
Run every finding through four questions and pitch only the one that passes all four. One clear fix sells better than a list of ten ideas.
1. Does it cost them money (lost leads, missed bookings)?
2. Does it happen every week?
3. Can we build it in under a week?
4. Can we show it working on a call?

### Fences
- Never recommend or pitch an AI receptionist, AI call answering or AI customer service. A slow or missing after-hours response is reported as a finding with a human or simple fix (missed-call text back, booking link, faster callback), never an AI voice offer. If the customer asks for AI answering themselves, hand it to the owner.
- Client copy names the problem and the fix in plain words, with no internal labels, tool names or framework credit.

## Buyer view and review mining
$0 and part of every audit. Adapted from Tobi Donadon's landing page method (x.com/tobiadonadon_/status/2124988512130810239).
1. **Five question test** on the homepage and top money page: answer what is it, who is it for, what do I get, why believe it, what do I do next, each in one line quoting the page, or "not on the page". Every "not on the page" is a finding.
2. **What competitors say and don't.** From 3 to 5 local competitors' homepages, note headline, proof, main button. End with what none of them say; that gap is a pitch angle.
3. **Their customers' words.** Copy 10 to 25 public 1 and 2 star reviews of the client's competitors (Google, Yelp, Facebook, Reddit) word for word with links, grouped by pain. Never rewrite or invent a quote. Use the top pains to show which complaints the client's page should answer.
4. **Competitor swap test** (Tobi Donadon, x.com/tobiadonadon_/status/2124269680122638822). Mock the client's homepage hero with a real local competitor's logo and name swapped in (internal screenshot only, never published). If nothing feels off, the site has no idea of its own; that is a finding and a strong pitch opener ("we put your competitor's logo on your site and it still fit"). Also note if the site sits in an AI default look (serif headline with one italic accent word and mono labels, black launch page with purple glow, four KPI card dashboard, dark dev tool). For agency managed prospects, report the result but keep specific fix ideas out of the pitch.
Client copy shows the gaps and fixes in plain words, never the method or tool names.

## Optional: modern web code scan (sites we build or hold the source for)
Google Chrome's official npm package `modern-web-guidance` has a read-only `legacy-scan` command that flags outdated HTML, CSS and JS patterns. It is $0 and an extra check, never a replacement for the sections above.

1. Use it only when we have the site's source files (our own builds, or code a client handed over). It does not scan a live URL.
2. Copy the source to a scratch folder first and run the scan on the copy, e.g. `npx -y modern-web-guidance@1.0.0 legacy-scan <copy-folder>` (pin the version; save text and JSON output). Never run its `install` command, and never point it at the live deploy folder.
3. Triage every flag by hand before reporting. Expect false positives (for example a mobile menu divider border flagged as a fake underline). Drop any suggestion whose replacement feature is only newly available in browsers (Baseline newly available within about the last year), since it can break older browsers.
4. Report only real fixes, sized S, M or L, with file and line. Fold small fixes into the next planned edit rather than publishing just for them. Nothing gets deployed without the owner's yes.
5. Client copy describes the fix in plain words (for example, "links that are hard to spot for some visitors"), never the tool name.

## Accessibility check
$0 and part of every audit. Accessibility testing and fixes is also a service the business sells, so findings here feed that pitch.
1. Run axe-core and Lighthouse accessibility against WCAG 2.1 AA on the homepage and the top money page (desktop and mobile). Save raw output with the audit files.
2. Do a 5 minute hands-on pass: Tab through the page (can you reach and see every link, button and form field, and get out of menus and popups?), check images for alt text, form fields for labels, text contrast, 200% zoom, captions on video, and a pause control on anything that moves or auto-plays.
3. Note any overlay widget (accessiBe, UserWay, AudioEye, EqualWeb or similar) from the page source. Report it as a finding: overlays do not fix the underlying code and many sued sites already had one.
4. Report the top 3 to 5 issues in plain words with who they block (for example "keyboard users can't open the menu"), sized S, M or L. Automated scans catch only part of the problems, so say "issues found" and never call a site compliant, ADA certified or lawsuit proof.
5. Client copy names the problem and fix plainly, never tool names. Pricing for the fix service comes only from the owner's approved price list.

## Local SEO scored checklist

$0 and part of every audit. Each step scores 0 or 1. The total is an "X of 10" score that fills the trades bundle one pager ("your site scores X of 10"). This is a snapshot of the site, not a promise about rankings.

Source (internal only): BowTiedBills' 10 step site structure article (x.com/BowTiedBills/status/2120699365920547102 and the linked article on 2120631503805693983). Client copy never names the source.

### Scoring rules
1. Score 1 only when every pass rule for that step is true. No half points. Partial work is 0, with a short note of what is missing.
2. Write the 10 rows, the 0 or 1, and a one line proof (page URL, test, or what was missing) in the internal notes. Hand the same 10 lines and the total to the trades one pager. Do not rewrite the client facing item wording.
3. Tools stay $0 first: page fetch, a real phone or a phone sized viewport, PageSpeed API with our key or Lighthouse locally, Google's Rich Results Test, the public Google Business Profile page, and a public sitemap if one exists. Treg stays the rule for paid data (maps, listings, keywords) and stays within the $1 audit cap. Never sign up for a paid SEO tool without the owner's yes.
4. This checklist does not replace the operations check, the buyer view, the accessibility check, or the multi-service local structure rules already in this skill. Run those as well. For one business at one address, still do not recommend separate Google Business Profiles per service, and never add the city or keywords to the profile name unless that is the real business name.
5. If Search Console or analytics cannot be confirmed without the owner's login, score step 10 as 0, say "not confirmed", and ask the owner for access on a client job. Never invent a pass.

### The 10 steps

**1. Paying searches are mapped.** Pass if the services and towns the business actually sells (from the site, the Google profile, and the service area) each have a matching page, and the main money pages are written for people about to hire them, not for people trying to do the job themselves. A literal spreadsheet is not required; the site itself is the map.

**2. The structure is clear.** Pass if every service page and town page is linked from at least one other page, URLs are plain and include the service or the town, a menu shows services and locations when those pages exist, and no important page sits more than three or four clicks from the homepage.

**3. Built for the phone first.** Pass if a call button stays on screen while scrolling, a contact form fits on one phone screen (or the page is honestly phone only and the call button is immediate), text and buttons are easy to read and tap, and this was tested on a real phone or a phone sized viewport. Time how long it takes to find the number and call it. More than a few seconds is a fail.

**4. The three lines name the service and the town.** Pass if the homepage and each service or town page has a unique meta title (about 60 characters), a meta description that ends with a next step, and one H1, and those three lines name the service and the town the way a customer would say it.

**5. Every major service has its own page.** Pass if each major service has its own page (not just a line on the homepage), the page answers the questions customers ask about that service, and it has a review or other proof plus a clear next step. A second language version is a note and a possible pitch when a large part of the market needs it, not a requirement for the point.

**6. Every target town has its own page.** Pass if each town they want work from has its own page, that page has at least one local detail that could not be copied to another town, and it links to the matching service pages. A map embed is a plus. Templated pages that only swap the town name fail.

**7. The copy talks to the person who will hire them.** Pass if the main money pages use short, plain sentences, answer the main question in the first few sentences, and show real people (photos, names, or reviews) rather than stock filler. Informational pages that teach a visitor to skip the business fail this step.

**8. Name, address, phone and hours match the Google profile, including schema.** Pass if the visible name, address, phone and hours on the site, and the same facts in LocalBusiness (or a more specific type) schema, match the Google Business Profile word for word. Test the schema with the Rich Results Test or a local parse. A mismatch is 0. Run the separate phone map check for Apple Maps, Bing and citations; that check does not by itself pass or fail this step.

**9. The site is fast and clean on a phone.** Pass if mobile Core Web Vitals are in Google's "good" range when data exists (or PageSpeed / Lighthouse is clearly in good range when field data is missing), images are compressed and have alt text, and internal links are not broken. Use the PageSpeed API with our key, or Lighthouse locally. One serious fail (slow mobile LCP, missing alt text on key images, or broken internal links) is 0.

**10. It is connected to Google, and a visit can become a call or a booking.** Pass if Search Console is verified and a sitemap is submitted (or the owner shows this), analytics is present, a click to call path is obvious, and the main service pages have a booking or calendar option. A lead calculator is a note when the trade has a number worth calculating, not a requirement for the point. If Search Console or analytics cannot be confirmed, score 0 and say so.

### After the score
Put "X of 10" at the top of the local SEO section in the internal handoff. Client copy uses the one pager wording and the score only. Never name the method, the tools, or the source. The lowest scoring steps that also leak money are candidates for the one fix to pitch, still run through the four questions.


## Phone map check

$0 and part of every audit. Confirm that the number a customer would call is the same in the right places, that it is click to call, and that tracking numbers have not been put where they can split the listing.

Source (internal only): Bookmark 6, Noah Igler (x.com/noahiglerSEO/status/2122665566326452572). Client copy never names the source. A fuller call tracking setup is a separate add-on that needs the owner's yes. Do not pitch a price, sign up for a tool, or promise tracking from this check alone.

### What to compare
Normalize each number to digits only (include the country code when it is shown) and collect:
1. The number on the public Google Business Profile. This is the source of truth for maps and directories.
2. The number on Apple Maps and on Bing (Bing Maps or the Bing Places listing).
3. The number on the website: header, footer, contact page, `tel:` links, and schema. Note if a script swaps the number (dynamic number insertion).
4. The number on the top citations that actually appear for this business (for example Yelp, Facebook, BBB, Angi, or the other directories that rank for the name). A short $0 search is enough; do not buy a citation crawl.

Treg business listings or maps may be used if they are already part of the audit and stay within the $1 cap. Otherwise read the public pages.

### Pass and fail
- **Match:** the Google Business Profile number matches Apple Maps, Bing, and the top citations. The website's default or schema number also matches, unless a call tracking script is clearly swapping it for some visitors (see misuse, below).
- **Click to call:** the number on the site is a working `tel:` link (and a sticky call button helps step 3 of the scored checklist). Flag a number that is shown as plain text only, a broken `tel:` link, or a click to call that dials the wrong digits.
- **Tracking numbers used the right way:** one number per Google Business Profile, and that same number on all of that profile's directory listings. If they already use tracking, ads, Local Services Ads, mailers, or the website may show a different number, and that can be correct. Flag it as present, not as an automatic fail.
- **Tracking numbers misused (always flag):** a tracking number on the Google Business Profile, Apple Maps, Bing, or citations; different numbers on directories that should all show the profile number; an old number still live next to a new one; or a website schema number that does not match the profile even when the visible header does. Misuse of this kind can split the listing's identity. Report it in plain words.
- For one business at one address, do not recommend a second Google Business Profile just to get another tracking number.

### Fences
- Never call the business, or test the number as a pretend customer, without the owner's yes for that specific business. A live ring through test is useful and belongs in the call tracking add-on once approved; it is not part of the default $0 check.
- Never recommend or pitch an AI receptionist or AI call answering.
- Client copy names the mismatch or the broken click to call in plain words (for example, "Apple Maps shows a different number than Google"). Never name the method or the tools.

### After the check
Put a short table in the internal notes: source, number found, match or not, click to call yes or no, and any misuse. If the numbers do not match, or a tracking number sits on a map or a citation, that finding can feed the one fix to pitch, still run through the four questions, and it can feed the unpriced call tracking add-on if the owner later prices that offer.

## Never come up empty
1. Every section in the report gets a real finding. If the first source fails, run the next one. Don't leave a section blank or write "no data."
2. If every source for a section fails, use the best proxy (for example, a strength score instead of a full link list). Label it plainly in the internal notes.
3. Client-facing copy shows findings and fixes only. Never list research gaps, tools, vendors, or methods.
4. When a section truly needs deeper data than Treg or the free tools give, end the internal handoff with one recommendation: the tool, what it adds, the price, and whether it needs a signup. Put that to the owner as a yes or no. Never sign up or spend beyond Treg without the owner's yes.
5. If Treg itself fails (refused, out of balance), say so to the owner right away with the top-up amount needed, and keep going on the free fallbacks.

## Wrap up
- Save files with the team naming rule (`<project>_<purpose>_<YYYY-MM-DD>_vN`, never overwrite).
- Record the Treg calls used, the total cost, and which sections needed fallbacks in the job changelog.
- End the internal handoff with the one fix that passed all four questions, so outreach can lead with it instead of only the site problem.
- Rate useful or poor Treg endpoints with `review` so the pinned list stays current. Update this table when a pinned endpoint gets worse or a cheaper one appears.

## Multi-service local structure
- One domain. One dedicated page per service (e.g. /plumbing, /hvac, /electrician), each with that service's own content, photos, reviews, internal links and calls to action. Never make one generic page rank for every service.
- Warning: do NOT recommend separate Google Business Profiles per service for one business at one address, and never add the city or keywords to the profile name unless it is the real business name. Google only allows separate profiles for genuine departments, and keyword names risk suspension. Link the one profile to the main page and use services and categories to cover the trades.
