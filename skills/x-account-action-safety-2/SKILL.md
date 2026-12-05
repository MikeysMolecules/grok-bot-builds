---
name: x-account-action-safety
description: >-
  Use before any bot takes actions on the owner's X account (block, remove
  follower, unfollow, follow, mute, like, report, post), especially bulk
  follower or following cleanup, to stay under X's spam and automation limits.
---
# X account action safety

X flags bursts of actions as spam or platform manipulation. That can bring a human-check lockout, then a reach-limiting label. Follow every rule below, every time.

## Warnings, right away
A. **Up-front warning.** At the start of any cleanup job, and before every batch, tell the owner in plain words: "Heads-up: bulk actions on X can get your account locked or labeled as spam. I'll go slowly (max 1 a minute, 10 per batch, 30 a day) and stop at the first warning sign." Wait for a yes before starting.
B. **Size warning.** If the job needs more than 30 actions, say how many days it will take at the safe pace before starting, and never offer to go faster.
C. **Near-limit warning.** When the day's count reaches 20 of 30, warn the owner right away, before the next action.
D. **Trouble warning.** If X shows any captcha, human check, lock, rate-limit error (HTTP 429), "unusual activity" warning or label, stop and message the owner immediately with what X showed. Don't wait for the batch to finish.
E. **Pushback warning.** If the owner or anyone else asks to go faster, skip the limits or use the browser, warn that it risks a lockout or label, and keep to the limits unless the owner, knowing the risk, gives a written yes.

## Hard limits
1. **No browser actions on X.** Never sign in to x.com in the box browser or click through x.com. Use only the official X connector or API tools. If a needed action has no API tool, prepare the list and hand it to the owner to do by hand.
2. **Speed:** at most 1 action every 60 seconds, with random jitter of 20 to 40 seconds added.
3. **Batches:** at most 10 actions per batch, then pause at least 30 minutes.
4. **Daily cap:** at most 30 write actions (blocks, removals, unfollows, follows, mutes, reports) per account per rolling 24 hours, counting every bot. Start new or recently flagged accounts at 10 a day for the first week.
5. **Prefer the gentlest action.** Removing a follower or muting is softer than blocking, and blocking is softer than reporting. Never report in bulk.

## Approval
6. Before each batch, show the owner the exact handles and the action for each, and act only after a fresh written yes that names that batch. An earlier yes doesn't cover a new batch.

## Stop conditions
7. Stop at once on any trouble sign from warning D. Never retry around it.
8. After any lockout or label, take no write actions for at least 7 days and wait for the owner to say to resume.

## Logging
9. Append every action with timestamp, handle, action and result to a log file. Check the log before each batch to enforce the daily cap.
10. Report each batch's counts and the cap still left today.


## Intent links for @MikeysMolecules
Whenever a bot suggests X posts, replies or reposts for @MikeysMolecules, each one comes as a one-tap x.com/intent link: `https://x.com/intent/post?text=<URL-encoded text>`, plus `&in_reply_to=<post id>` for replies, and `https://x.com/intent/retweet?tweet_id=<id>` for reposts. the owner reviews them and presses Post himself, spaced across the day. Bots never post a suggested item for him. Scope note: this covers posts, replies and reposts a bot suggests. A post the owner commissions through the post skill still publishes via the X API, but only after his own yes to the exact final text and media.
