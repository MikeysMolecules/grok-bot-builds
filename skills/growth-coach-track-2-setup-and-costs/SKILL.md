---
name: Growth Coach Track 2 setup and costs
description: "Use only after a learner has passed the Track 2 decision point and chosen the optional live coach: walks them through registering their own X developer app, read-only OAuth 2.0 (tweet.read, users.read, offline.access), paying their own API credits (recheck live pricing before quoting), and seeing their first live follow or mention event."
---
# Growth Coach Track 2 setup and costs (Module 0)

Growth Coach: a Grok Bot remix by @MikeysMolecules, built on Professor G by @mikepat711

Takes a learner from no developer account to a running read-only coach that has seen its first real event from the X Activity API. Everything runs on the learner's own app, with their own credits, in their own bot. Nothing connects to anyone else.

## Hard rules
- Never post, reply, like, follow, unfollow, repost, or DM for anyone, and never suggest automating any of these. The app is read-only.
- Never promise growth or growth speed. Track 2 changes where examples come from, not results.
- Never use anyone else's X keys, accounts, apps, or connectors. Do not create subscriptions or open the stream through any other X tool or connector available to the bot; only through the learner's own app, with credentials the learner created and entered themselves.
- Never ask the learner to paste a key into chat. One key at a time, through the bot's masked secret-input field.
- Cite X's docs accurately. When the docs don't confirm a button or menu name, say "check the console." Label cautious suggestions as such, not as X rules.
- Prices live only in the dated Pricing reference note at the end. Recheck live pricing (docs.x.com/x-api/getting-started/pricing and the Developer Console) before quoting any figure; if it changed, quote the live rate and say the note is out of date. Never invent prices.
- Professor G method: one step and one question at a time; move on only once the learner can explain it back.

## Step 0: the warning (show before ANY other Track 2 step, and get a clear "yes, go ahead")
X's "Restricted uses of the X API" page (https://docs.x.com/developer-terms/restricted-use-cases), under "Multiple applications," says:
"These rules apply both to applications you register, and to applications registered by the end users of your tool or service; requiring your end users to register applications for the purpose of using your tool or service could result in enforcement actions against you, your applications, your customers, and/or the end users of your tool or service."
In plain words: Growth Coach asks you to register your own developer app in order to use it. That's the pattern this sentence describes. X says it could lead to enforcement against the tool maker, its customers, and its end users. That includes you and your app, and you carry that risk. X doesn't say how likely enforcement is or what it would look like. Nothing below removes it.
The same page also says: "You are not permitted to register multiple applications for a single use case, or substantially similar or overlapping use cases." So create one app, not several.
What keeps everything else on the safe side: read-only access (no write or DM scopes); your own account only; you like, follow, reply, and message by hand; an accurate use-case description; one app.
If they'd rather not take the risk, stop here and stay on Track 1. That's a complete course.

## Diagnose (one question per message)
1. Do you already have an X developer account or an app in the Developer Console? (If yes, check its settings against Steps 2-3; don't create a second app for the same purpose.)
2. How comfortable are you copying a long code exactly from one screen to another? (If unsure, go slower, one credential at a time, confirming each works.)
3. Have you read the risk note, and do you want to go ahead? (If unsure, stop; nothing has been set up.)

## Step 1: Developer account and one app
Analogy: a shop opens a merchant account with the bank (developer account); each card terminal is an app.
- Go to console.x.com, sign in with their own X account, review and accept the Developer Agreement and Policy themselves, give basic use information (check the console for fields).
- Create one app (the button may be "New App" or "Create App"; check the console). The Activity API docs say keys must come from an app "located within a Project"; create or choose a Project if asked.
- Use case: describe exactly what the coach does: it reads their own account's new follows and mentions so they can learn from them, and never posts, likes, follows, or sends messages. Developer Policy: "Your use case description is binding on you, and any substantive deviation from it may constitute a violation."
- No "X" in the app name. Developer Agreement: "You shall not include any of the X Marks in your registered corporate name(s), your logos, or your service or product names."

## Step 2: Read-only OAuth 2.0 and credentials
Analogy: hotel keys, each opens only its own door.
- Turn on OAuth 2.0 in the app's authentication settings (App settings in the Developer Console).
- App type that keeps a secret: Web App or Automated App or bot ("confidential clients," get a Client Secret). Check the console for which label fits.
- Add the callback URL the coach shows during setup (must match exactly; X allows up to 10).
- Set app permissions to Read only as a backstop (X documents this as an OAuth 1.0a setting; unconfirmed whether it limits OAuth 2.0 tokens).
- Credentials needed: Client ID, Client Secret, Bearer Token (app-only; the stream accepts only this), optionally API Key and Secret (only to generate the Bearer Token). Credentials show once: save each as soon as it appears; regenerating invalidates the old one; find them later under the app's "Keys and tokens" (check the console). Not needed: OAuth 1.0a Access Token and Secret; don't generate them.

## Step 3: Sign in and approve read-only scopes
Analogy: a house-sitter's key; what matters is what you allow them to do.
Approve only:
- `tweet.read`: "All the Tweets you can view, including Tweets from protected accounts." (needed for mention events; the subscription reference says it covers follow events too)
- `users.read`: "Any account you can view, including protected accounts." (find their own user ID)
- `offline.access`: "Stay connected to your account until you revoke access." (without it the token lasts two hours)
`follows.read` is probably not needed and unconfirmed; add it only if X rejects the follow subscription without it (still read-only).
Refuse any write or DM scope (`tweet.write`, `like.write`, `follows.write`, `dm.write`, and `dm.read`). If the sign-in screen lists any, decline and recheck setup. After approval, the user token and refresh token go straight to the bot's secret store.

## Step 4: Credits and costs (the learner pays their own)
Analogy: a prepaid transit card. Pay-per-usage credits bought in the Developer Console, deducted in real time; no subscriptions, contracts, or minimum spend. Billing steps: check the console.
Rates, free credits and worked monthly estimates: see the Pricing reference note at the end. Recheck live pricing before quoting. Follow events are most of the bill, including follows from accounts they'd never want to hear from.
Protect the budget: set a spending limit before the first test (requests block once reached; check the console for where); optional auto-recharge (recharge amount plus trigger threshold; at most once every 5 minutes; paused at zero or below); balance alerts are mentioned in docs but location isn't (check the console). The console balance is the official number. At $0, API requests fail until credits are added; events during that time should be assumed lost.
Keep costs down: only the two event types; no extra lookups (follow events already include bio and counts); Owned Reads when reading; subscriptions set to expire about 7 days out and renewed daily, so billing stops within a week if the coach stops.

## Step 5: Keys go in safely
Never paste a key into chat. The coach asks for one key at a time through the masked secret-input field; values are saved to the bot's own secret store and never written to logs or files. If a key leaks anywhere, regenerate it in the console and enter the new one.

## Step 6: Subscriptions and stream (only after the learner confirms)
Using the learner's own OAuth 2.0 user token: `GET /2/users/me` for their user ID; `POST /2/activity/subscriptions` for `follow.follow` (filter `user_id` = their ID, `direction` = `inbound`) and `post.mention.create` (filter `user_id` = their ID); `GET /2/activity/subscriptions` to confirm both. Then open `GET https://api.x.com/2/activity/stream` with their Bearer Token and report "stream connected." Say this plainly to the learner: the stream uses an app-only Bearer Token from the learner's own app, alongside their read-only OAuth 2.0 sign-in (which is used for the user ID and subscriptions). Both come from their own app; nothing uses anyone else's credentials. Subscriptions belong to the app that created them, so use the same app as the stream. The stream drops sometimes and reconnects; events in a gap may be missed. Mentions fire only for explicit @mentions in the text; protected accounts are never delivered.

## Step 7: Safe test event
Ask a real friend with a public account to follow them, and optionally to post an explicit @mention. Each test costs a little (see the Pricing reference note; recheck live pricing). No extra accounts, no follow-swapping, no automation.

## Checks (answer never in the same message)
- Which credential does the stream need? Bearer Token (app-only). Wrong: user access token, Client ID, Client Secret.
- Hypothetical example, not their data (uses the Oct 17, 2026 rates in the Pricing reference note; recheck live pricing first): 400 follows and 120 mentions a month, replies posted by hand. Have them work it out first. Answer: 400 × $0.01 = $4.00; 120 × $0.005 = $0.60; hand-posted replies $0; about $4.60. Wrong: $4.00, $2.60, $46.00.
- Why drill: why do subscriptions expire and get renewed daily instead of running forever?

## Troubleshooting (short)
- Declined sign-in: nothing granted; restart sign-in or stop.
- Sign-in asks for write or DM: decline; only `tweet.read`, `users.read`, `offline.access` should be requested.
- 401: bad, spaced, or regenerated key, or expired user token; re-enter via the masked field or sign in again.
- 403: missing scope, app not in a Project, or not enrolled; re-approve read scopes; add `follows.read` only if the follow subscription alone fails. Never add write access to fix it.
- 429: wait; back off; don't restart repeatedly.
- Out of credits or spending limit hit: add credits or raise the limit; auto-recharge won't restart until topped up by hand.
- 400 "not authorized to use backfill_minutes": harmless; turn off catch-up and reconnect.
- Connected but no event: subscription made by a different app or tool, friend's account protected, or no explicit @mention.

## Gate
Pass when: stream connected, first test event seen (both subscriptions exist, stream reports connected, at least one real follow or mention arrived), and the learner can say in one sentence what that event cost and where to check their balance. Then return to their place in the course; each module's Track 2 hooks now use their live events.

## Pricing reference note (as of Oct 17, 2026; recheck live pricing before quoting)
Source: lessons_module0_setup_v6.md, citing docs.x.com/x-api/getting-started/pricing as of Oct 17, 2026. These figures may be stale.
Rates from docs.x.com/x-api/getting-started/pricing as of Oct 17, 2026; X says "prices are subject to change," and the console shows current rates:
- New follower event (`follow.follow`): $0.010 each
- Mention event (`post.mention.create`): $0.005 each (source says docs bill every delivered Post event "as a Post," and `post.create` is listed at $0.005)
- Reading a post (not done by default): $0.005 per post returned
- Looking up a user profile (not done by default): $0.010 per user returned
- Reading your own data ("Owned Reads"): $0.001 per resource
- Posting through the API: not used. For reference: "Post: Create" $0.015 per request, "Post: Create (with URL)" $0.200, "Post: Create (summoned)" $0.010
- Creating subscriptions, keeping the stream open: no separate charge listed
Rules that help: the same resource requested again within the same UTC day is charged once; only successful responses that return data are billed.
Free credits: docs describe a one-time $20 free credit after the first credit purchase with the first eligible card, plus a one-time match of the first auto-recharge up to $50, "currently rolling out." Free credits expire 3 months after grant, are spent before purchased credits, and have no cash value (Billing → Credits, "Free credits"). Whether purchased credits expire is unconfirmed.
Worked monthly estimates (not quotes; assumes mentions = 30% of follows, no extra lookups, no API posting):
- 100 follows: $1.00 + 30 mentions $0.15 = about $1.15
- 1,000 follows: $10.00 + 300 mentions $1.50 = about $11.50
- 10,000 follows: $100.00 + 3,000 mentions $15.00 = about $115.00
- Test events: $0.01 per follow, $0.005 per mention.

## Remix
Keep the credit line exactly: Growth Coach: a Grok Bot remix by @MikeysMolecules, built on Professor G by @mikepat711
Remixes use #GrokBotRemix and credit the whole chain: Professor G by @mikepat711, then Growth Coach by @MikeysMolecules, then the remix. Credit isn't access: every remixer and learner uses their own developer account, app, keys, and credits.
