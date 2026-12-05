---
name: deliverable-revision-control
description: >-
  Use whenever any bot revises a client deliverable over several rounds (emails,
  flyers, images, sheets) or packages files for review, so fixes stick, locked
  client rules are reread every round, and rejected versions never resurface.
---
# Deliverable revision control

Why this exists: a review package once mixed drafts the client had already rejected with the one built for him, a fix landed in the copy notes but never in the rendered images, and a missing photo was covered by relabeling another product's photo. A later audit found more redo loops: a restyle reverted in a later version, a layout changed after approval, and a long article saved as four new versions in seven minutes when the owner had only asked a question about it.

## No rebuild rule
This rule comes before every other rule here and wins over any skill or routine line that says "version files".
- **A new numbered version (`_v2`, `_v3`) is made only when the owner asks for a change**, in his own words. The changelog entry for that version quotes his words and gives the time.
- **A question is not a change request.** "Does it follow the previous formatting?" or "did you check X?" gets a written answer, never an edit or a rebuild. If the answer shows a fix is needed, list the fix and wait for his yes.
- **Review stages edit one working draft.** Drafting, humanizer, fact check, blind review and the final read all edit the same single working file in place. Each fix is one changelog line (who, what, why), not a new file. Only the final file the owner approves is frozen as the shipped version.
- **An add on request touches only what was asked.** "Add more graphics" adds graphics. The copy, layout and earlier art stay as they are.
- **Enforcement:** the project manager bot blocks any handoff whose folder has a new numbered version without a quoted owner request in the changelog. The budget guard flags any job folder that gains 2 or more new versions within an hour.

## Rules
1. **Client feedback is the spec.** Before any revision, reread the client's latest message and list each instruction. The newest feedback overrides older drafts and plans.
2. **One live folder per job.** Each job has exactly one live folder, with one changelog.md and one manifest.json. When a direction is chosen, move every superseded or rejected draft to an archive folder inside it (never delete).
3. **Manifest.** manifest.json lists every live file, its sha256 and its source. Review packages are built only from the manifest, never by grabbing the newest file of each kind.
4. **Locked section.** The top of every changelog has a "Locked" section listing what is approved: layout, design, copy and numbers, each with the version and the date. The check script fails if any locked item changes. A locked item changes only when the owner or client asks, and the changelog records who asked and when.
5. **Fix the source, not the notes.** A fix counts only when it is in the rendered output (image, PDF, HTML). After fixing, rerender and look at the output.
6. **Fixes carry forward.** Every fix is logged and becomes a check in the check script. Each new version starts from the previous live version, never from an older draft, and must still pass every earlier check.
7. **Batch edits.** Collect every requested edit for a round and apply them together in one rebuild.
8. **Style guides stay with their client.** Never apply one client's style guide or rule to another client's work.
9. **Never relabel to fill a gap.** If a real image or fact is missing, mark it as missing and ask for it.
10. **Automated check.** Each deliverable has a check script that fails on known past mistakes (wrong lists, banned words, wrong greetings, mismatched labels, any change to a locked item). Every bug found gets added to it. It must pass before anything goes to the owner.
11. **Project manager sign off.** Before any handoff, the project manager bot runs the check script and signs the handoff in the changelog (date, version, check result). A handoff without that sign off is blocked.
12. **Look before you send.** Render every page to an image and view it. Compare against the feedback list, the Locked section and the changelog, item by item.
13. **Handover.** Report the live folder path, the check output, the sign off, what changed since the last version, and open items. The Chief of Staff does the final end to end read. Nothing goes to a client without the owner's own yes.
14. **Read the locked client rules first.** Before every revision and every rebuild, reread that client's rule list and check the output against each rule. A miss blocks the handoff.

## Locked client rules (format)
Keep one short list per client. Each rule is the owner's words or a close paraphrase, with its date. Add a rule only when it comes from the owner and has a date. Never apply one client's rules to another client. Typical entries: "reports are print ready with white backgrounds", "when new copy arrives, change only the copy and keep the design", "flyers list specs but show no prices", "jobs listed soonest first", "leads use one running number across all reports".

## Example
A client's rule to leave one job type out of reports was ignored through several revisions. With the rule list reread before each rebuild, and a check script line that fails on that job type, the miss cannot repeat.
