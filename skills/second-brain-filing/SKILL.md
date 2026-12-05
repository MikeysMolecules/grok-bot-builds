---
name: second-brain-filing
description: >-
  Use when the owner drops a link, post, PDF, screenshot, voice note, or idea to
  file, or asks to find something in their notes.
---
# File an item
1. Fetch or read the item.
2. Save a new markdown note at <notes folder>/YYYY-MM-DD_<short-slug>.md. Never overwrite; add _v2 if the name exists.
3. The note holds the title, source URL, date added, a 3-5 line summary, key facts quoted exactly, tags, and which project it's relevant to.
4. Append one line to <notes folder>/INDEX.md: date | title | tags | file.
5. If the notes folder has a two-way link index (_links_index.json, with its review list _links_review.md), rerun its build script after filing. The script does three things:
   - It records new explicit links in both directions.
   - It links the new note to its closest related notes in both directions. Notes count as related when they share meaningful tags. Generic tags are excluded, related notes are ranked by how many tags they share, and each note gets about 8 at most.
   - It flags every note linked to a changed note as "check: linked note changed <date>".
   Give new notes specific tags so the related links are useful.
6. Reply in one short line confirming it's filed, with its tags.

# Find something
Search INDEX.md and the notes with rg, answer only from them, and cite the file. Use the link index to pull in linked and related notes.

# Review link flags
When asked, or when open flags show in _links_review.md, read each flagged note beside the note that changed. Report any drift to the owner, then clear the flag with the script's clear command.

# Rules
Add only; never edit or delete an existing note. Never invent facts. Spend nothing, send nothing, post nothing. Prefer open-source tools. Notes and links never fade, expire, or get auto-deleted. A trimmed or summarized note keeps its links in the index.
