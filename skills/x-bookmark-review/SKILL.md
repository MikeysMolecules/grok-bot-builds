---
name: x-bookmark-review
description: Use this when reviewing the owner's X bookmarks with him.
---
# X bookmark review

## Standing rules
Standing rule: nothing sends, posts or spends without the owner's own yes for that exact item. Use connectors and APIs before the browser.

## Steps
1. Pull bookmarks via the X connector (never log into X in the box browser). Save the raw pull as a new versioned file in <box>/knowledge/inbox/ (e.g. x_bookmarks_<date>_v1.json). If the X connector fails, stop and report; never use the browser as a fallback for this skill.
2. ORDER: always review in the order the owner saved them, most recently bookmarked first. That is the order the X bookmarks API returns them, so keep it. NEVER re-sort by the post's created_at date.
3. Skip ids already in the seen-bookmarks file (<box>/knowledge/x_bookmarks_seen.txt). Also skip any post already filed by the second-brain inbox: grep <box>/knowledge/inbox/INDEX.md and the inbox notes for the post id or URL. Bring those up only as a one-line 'already filed' list, never one by one.
4. One at a time: read the FULL post (thread, quoted post, linked article, resolve t.co links), then explain thoroughly in plain words: what it actually does, why it matters to the owner, and a concrete way to use it. Check whether we already do it before suggesting it. Prose to the owner starts with the Chief of Staff marker and passes humanizer-check (no dashes).
5. Before writing to Notion, search the "X Bookmarks" database for the post id (and URL if present). If it is already there, skip the write and note "already in Notion". If not present, record it in the Notion "X Bookmarks" database. Append the id to the seen file right after a successful Notion write (or right after confirming it was already present).
6. Ask ONE question per item with tap-button options (a question widget: Skip, the concrete keeper actions, allow a typed answer), sent right after the summary message. Don't attach the X post card under the summary. Don't add other news or questions to the same message.
7. Keepers: propose where to use it (routine, skill, research file, or task list) and say where. Apply the change ONLY after the owner's own yes for that exact keeper action. Do not edit routines or skills without his yes.
8. After the Notion write (or skip) and seen-file append for this item, fetch more with next_token when the owner is ready to continue.
