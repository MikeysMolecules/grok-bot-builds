# Setup notes (facts for a later README)

Stage 1 kit only. This file is a fact sheet, not a README.

## Hardware the scripts were written against

- Late 2015 27-inch iMac, 4 GHz Intel Core i7, 32 GB RAM.
- CPU-only inference. No GPU is assumed.
- Measured throughput on `gemma4:26b` was about 6.7 tokens/s. First model load was about one minute.
- Thinking is on by default in Ollama; these jobs set `"think": false` (or `--think=false`) for classification and scoring.

## Ollama

- Listens on the inference machine only, at `<OLLAMA_HOST>` (default `http://127.0.0.1:11434`).
- Models used:
  - `gemma4:26b` — default for lead scoring (longer notes, slightly more nuance).
  - `gemma4:e2b` — default for triage (faster binary / few-class labels).
- Override either tag with `OLLAMA_MODEL` or `--model`.
- If the host is unreachable, asleep, or times out, triage logs `gemma_skipped` and exits 0. Scoring scripts exit 4 after writing whatever state they already have.

## What each script does

All scripts live in `scripts/`. They take paths from flags or environment variables. Nothing in this kit bakes in a home directory, hostname, machine id, email, or CRM database id.

- `lead_score_gemma.py` — Combined scorer. Reads notes, calls Ollama, writes `hot|warm|cold|unscored` plus a short basis that must trace back to those notes. Prefer `--input` / `--output` for local JSON. Live CRM read/write is optional and requires `NOTION_TOKEN` and `NOTION_LEAD_INDEX_DB` (no default id). `--dry-run` skips the HTTP call and skips writes. `--check-ollama` pings `/api/tags`.
- `lead_score_export.py` — Box-side export/import. `export` writes only `{row_id, note_text}`. `import` writes only the score and basis fields. This script never talks to Ollama. `--input` runs export against local JSON so a CRM token is not required. `--dry-run` / `--local-only` skip live CRM writes.
- `score_worker.py` — Inference-machine worker. Reads a pending JSON, calls Ollama, writes a scores JSON. Refuses to run if `NOTION_TOKEN`, `NOTION_API_KEY`, `HUBSPOT_TOKEN`, `HUBSPOT_API_KEY`, `CRM_TOKEN`, or `CRM_API_KEY` is set. `--dry-run` skips the HTTP call.
- `gemma_triage.py` — Two-lane shadow logger. Lane A classifies inbound snippets (`urgent|normal|low|noise`, category, `needs_human`). Lane B is a first-pass draft gate (`pass_first_gate`, hard fails, style flags). `--samples` / `--dry-run` use `examples/triage_samples.json`. `--write-pending` writes one request JSON per lane and does not call Ollama. `--apply-results` scores a saved `/api/generate` response into the CSV. `--report` prints agreement against baseline labels when those exist. Optional `--end` auto-stops a shadow window; there is no baked-in end date.
- `call_ollama.sh` — Thin curl helper. Posts a request JSON to `<OLLAMA_HOST>/api/generate` and unsets common CRM token names in that process. `--help` prints usage.

## Local JSON shapes

- Pending / input rows: `{ "rows": [ { "row_id": "...", "note_text": "..." } ] }` (a bare list is also accepted).
- Scores: `{ "rows": [ { "row_id": "...", "score": "hot|warm|cold|unscored", "basis": "..." } ] }`.
- Triage samples: `{ "emails": [...], "drafts": [...] }` as in `examples/triage_samples.json`.
- Inbox exports (optional, for a live collect): `inbox_gmail_YYYY-MM-DD.json` or `pending_YYYY-MM-DD.json` under `TRIAGE_INBOX_DIR`.
- Draft exports (optional): `drafts_YYYY-MM-DD.json` or `pending_YYYY-MM-DD.json` under `TRIAGE_DRAFTS_DIR`.
- Files in `examples/` are invented and labeled EXAMPLE DATA. They are not real leads, mail, or invoices.

## How it is scheduled (launchd)

- Sample unit: `launchd/com.example.localai.nightly.plist`.
- Label: `com.example.localai.nightly`.
- Time: 02:30 local time (the source lead-score batch ran about 2:30 AM ET).
- Command: `score_worker.py --in "$HOME/localai/pending.json" --out "$HOME/localai/scores.json"`.
- Logs: `/tmp/com.example.localai.nightly.out` and `.err`.
- Install pattern (on the inference Mac, after you copy the files and adjust paths): `launchctl load ~/Library/LaunchAgents/com.example.localai.nightly.plist`.
- The plist uses `$HOME` rather than `<YOUR_HOME>` because a literal `<...>` token is not valid XML. `$HOME` is the stand-in for `<YOUR_HOME>`.
- A different existing LaunchAgent on the source machine ran at 3:30 AM ET. Only that plist's shape was reused. Its real label, script, and paths are not in this kit.
- The original scoring and triage jobs were also runnable as a scheduled routine around 2:30 AM ET, with a second pass later in the same night for follow-up drafts. Phase 1 of that batch was a box-side export that stopped if there was no work, so the inference machine was not woken for an empty queue. This kit keeps the export/worker split so you can do the same.

## Security facts the scripts already encode

- Secrets stay off the inference machine. `score_worker.py` exits if a CRM token is present in the environment.
- `call_ollama.sh` unsets those names for the curl process.
- Triage strips bearer tokens, `sk-` / `xoxb-` shapes, PIN lines, phone numbers, meet links, and common query-string secret keys before a prompt is built.
- Combined scorer and import refuse to patch any CRM field other than the score and basis fields.
- Do not copy `NOTION_TOKEN`, `<HUBSPOT_TOKEN>`, `<CRM_TOKEN>`, or any other secret into request JSON, launchd plists, or this folder.

## Optional pieces not shipped

- A deterministic style-check script can be pointed at with `SLOP_CHECK` / `--slop-check` to fill Lane B baselines. It is not included here.
- Live inbox/draft collectors expect dated JSON exports already on disk. This kit does not include a mail or CRM exporter beyond `lead_score_export.py`.
- Python 3.10+ and the standard library are enough. `call_ollama.sh` needs `curl`. Ollama must already be installed on the inference machine.

## Quick checks (no Ollama required)

```
python3 scripts/lead_score_gemma.py --help
python3 scripts/lead_score_gemma.py --dry-run --input examples/leads_notes.json --state /tmp/lead_score_state.json --output /tmp/lead_scores.json
python3 scripts/lead_score_export.py --help
python3 scripts/lead_score_export.py --state /tmp/lead_score_state.json --dir /tmp export --input examples/leads_notes.json --out /tmp/pending.json --dry-run
python3 scripts/score_worker.py --help
python3 scripts/score_worker.py --dry-run --in examples/leads_pending.json --out /tmp/scores.json
python3 scripts/gemma_triage.py --help
python3 scripts/gemma_triage.py --dry-run --samples --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
bash scripts/call_ollama.sh --help
```
