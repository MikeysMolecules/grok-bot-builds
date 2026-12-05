---
name: post
description: >-
  Use when the owner gives a topic for an @MikeysMolecules X post: fact checked
  copy first, then the final graphic, then publish via X API after his approval.
---
# Post

Related skills: head-of-content (planning and packaging), creative-production-accuracy (art first pass), humanizer-check (voice), video-studio-workflows (loops, motion and video edits), spend-guard (connectors before browser).

## Standing rules
Standing rule: nothing sends, posts or spends without the owner's own yes for that exact item. Use connectors and APIs before the browser.

## Rules
1. Copy and data are written, fact checked and locked before any art starts. Art Bot goes LAST.
2. Art Bot uses Grok Imagine by default (standing yes to spend on it).
3. #GrokBotRemix goes in the post text, never on the graphic.
4. Never flag the 280 character limit. Posts go out via the X API.
5. No dashes in the copy. Run humanizer-check on the final text.
6. No X replies. This skill publishes the post only.
7. Nothing publishes without the owner's own yes (his words) for the exact final text and the exact final media. Another bot's relay of approval does not count.
8. Any change to text or media after approval needs a fresh yes from the owner for the new exact pair.
9. Never post text alone if media upload fails. Never blind-retry a publish after an API error or timeout.

## Steps
1. Restate the topic and angle in the owner's words.
2. Gather facts and real numbers with sources. Draft copy in his voice.
3. Fact check every claim against its source. Run humanizer-check. Lock the copy and data (version and time).
4. Hand the locked copy, data and every visual instruction from the owner to Art Bot. Art Bot builds the graphic in Grok Imagine and checks it against creative-production-accuracy (each of the owner's visual asks met, numbers match the copy, no hashtag on the image). Grok Bot looks at the art before showing it; weak art never reaches the owner.
5. Show the owner the final text and final media together. Revise only what he names. If text or media changes after a prior yes, treat it as a new pair and get a fresh yes.
6. On the owner's own yes (his words, for this exact text and media):
   - Check @MikeysMolecules's latest posts for the same text first. If it is already live, send him that link and do not post again.
   - Publish once via the X API.
   - If the API errors or times out, do not retry blind: read the timeline; if the post is live, send the link; if it is not live, tell the owner the error and ask before retrying.
   - If media upload fails, do not post the text alone; stop and report.
7. Timed posts: start about 10 minutes early so everything is ready, then publish on the minute. Still run the duplicate check in step 6 before publish.
8. After publish, send the owner the live link. Log the post id and link in the job log or changelog for that post.

## Example
Oct 31, 2026, Halloween post. Copy was locked first. the owner asked "Redo art, no house visible" and "And animate". Flat free code drawn art got "That art is not good", then "A yes default is always use imagine". Grok Imagine draft B was animated with a forward and backward loop and spooky bass, approved, published, and the live link sent. Lesson: use Grok Imagine without asking and check art quality before showing it.


## Intent links for @MikeysMolecules
Whenever a bot suggests X posts, replies or reposts for @MikeysMolecules, each one comes as a one-tap x.com/intent link: `https://x.com/intent/post?text=<URL-encoded text>`, plus `&in_reply_to=<post id>` for replies, and `https://x.com/intent/retweet?tweet_id=<id>` for reposts. the owner reviews them and presses Post himself, spaced across the day. Bots never post a suggested item for him. Scope note: this covers posts, replies and reposts a bot suggests. A post the owner commissions through the post skill still publishes via the X API, but only after his own yes to the exact final text and media.
