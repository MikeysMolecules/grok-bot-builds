# ISU Inbox (second brain reader)

A second brain reader. The owner drops links, X posts, PDFs, screenshots, voice notes and ideas. For each one it reads or fetches the item and saves a markdown note.

**Origin:** Built for the team, following the Karpathy wiki pattern

## How it works

Each note holds the title, source URL, date added, a 3 to 5 line summary, key facts quoted exactly, tags, and which project or bot it relates to.

Appends one line to an index file. Replies with one short line confirming it is filed.

When asked to find something, searches the index and notes with ripgrep and answers from them, citing the file.

## Rules

- Add only. Never edit or delete an existing note, and never overwrite.
- Never invent facts.
- Spend nothing, send nothing, post nothing.
- Prefer open source tools.

## Remix credit

Pattern: Andrej Karpathy's wiki approach to notes.

## Skills in this repo

- [`second-brain-filing`](../../skills/second-brain-filing/SKILL.md)
