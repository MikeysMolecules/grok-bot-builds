# Local Gemma lead scoring and inbox triage on an old Mac

This kit scores sales leads and sorts inbox snippets with a small language model that runs on your own machine through Ollama. Nothing leaves that machine, and nothing here sends, posts or spends. The scripts were written for a Late 2015 27 inch iMac with a 4 GHz Intel Core i7 and 32 GB of RAM, using the CPU only.

Read this first. Everything below is a dry run on invented example data until you set it up for your own files. Do not point any script at a real inbox or CRM until you have read the limits section and tried the dry runs. Every score and every triage label is a suggestion for a person to review.

## What is in the kit

| Path | What it is |
|---|---|
| `scripts/lead_score_gemma.py` | Combined scorer. Reads lead notes, asks the model, writes `hot`, `warm`, `cold` or `unscored` plus a short basis. |
| `scripts/lead_score_export.py` | Box side export and import. Writes only `row_id` and `note_text` out, and only the score and basis back. |
| `scripts/score_worker.py` | Worker for the inference machine. Reads a pending file, calls Ollama, writes a scores file. Never touches a CRM. |
| `scripts/gemma_triage.py` | Two lane shadow logger. Lane A labels inbox snippets. Lane B gates first draft replies. |
| `scripts/call_ollama.sh` | Thin curl helper that posts a request file to Ollama. |
| `launchd/com.example.localai.nightly.plist` | Sample nightly job for macOS. |
| `examples/` | Invented data and `env.example`. Every file is labeled example data. |
| `SETUP_NOTES.md` and `SCAN_LOG.md` | Plain facts behind this README, and the secret scan log. |

## What you need

- A Mac that will host the model. Python 3.10 or newer and `curl`. The scripts use only the Python standard library.
- Ollama installed on that machine. Get it from the Ollama website.
- Two model tags: `gemma4:26b` for lead scoring and `gemma4:e2b` for triage. Override either with `OLLAMA_MODEL` or `--model`.

## Setup

1. Install Ollama, then pull the two models. The first load of the larger model took about one minute on the iMac above.

```text
ollama pull gemma4:26b
ollama pull gemma4:e2b
```

2. Check that Ollama answers. The first command pings it and prints the model list. It exits with an error code if Ollama is not running, and that is the expected result on a machine without it.

```text
python3 scripts/lead_score_gemma.py --check-ollama
```

3. Copy `examples/env.example` somewhere of your own and fill it in. Replace every `<YOUR_HOME>` with your real home folder, and uncomment only what you need. The scripts read these as environment variables, so export them in your shell or in the job that runs them. The next block makes a filled in copy and loads it, so you can see the variables take effect.

```bash
sed "s#<YOUR_HOME>#$HOME#g" examples/env.example > /tmp/localai.env
(set -a; . /tmp/localai.env; set +a; echo "OLLAMA_HOST=$OLLAMA_HOST"; echo "LEAD_SCORE_STATE=$LEAD_SCORE_STATE")
```

4. Dry run every script on the examples. A dry run skips the model call and writes nothing real. It checks that the inputs parse and the paths work.

```bash
python3 scripts/lead_score_gemma.py --dry-run --input examples/leads_notes.json --state /tmp/lead_score_state.json --output /tmp/lead_scores.json
python3 scripts/lead_score_export.py --state /tmp/lead_score_state.json --dir /tmp export --input examples/leads_notes.json --out /tmp/pending.json --dry-run
env -u NOTION_TOKEN -u NOTION_API_KEY -u HUBSPOT_TOKEN -u HUBSPOT_API_KEY -u CRM_TOKEN -u CRM_API_KEY python3 scripts/score_worker.py --dry-run --in examples/leads_pending.json --out /tmp/scores.json
python3 scripts/gemma_triage.py --dry-run --samples --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
bash scripts/call_ollama.sh --help
```

The `env -u` part on the worker line is on purpose. `score_worker.py` refuses to run if any CRM or Notion token is set in your shell, and it prints `REFUSED`. The inference machine should never hold a token.

5. Try the triage scoring path without a model. A dry run writes the request files. The saved responses in `examples/` stand in for what Ollama would return, so you can see how results land in the CSV and how the agreement report reads.

```bash
RUN=$(ls -t /tmp/triage_work/*_manifest.json | head -1 | sed 's#.*/##; s#_manifest.json##')
python3 scripts/gemma_triage.py --apply-results "$RUN" A "/tmp/triage_work/${RUN}_laneA_items.json" examples/mock_ollama_laneA.json --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
python3 scripts/gemma_triage.py --apply-results "$RUN" B "/tmp/triage_work/${RUN}_laneB_items.json" examples/mock_ollama_laneB.json --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
python3 scripts/gemma_triage.py --report --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
```

6. Only when you are ready to use real files, point the same commands at your own JSON instead of `examples/`. Start with a handful of rows. Read every output before you act on it.

## Two ways to run lead scoring

Single machine: `lead_score_gemma.py` reads notes from a local JSON file, calls Ollama, and writes scores. Live CRM read and write is optional and needs `NOTION_TOKEN` and `NOTION_LEAD_INDEX_DB`. It never creates rows.

Split layout, so the model machine never sees a token. On the machine that holds your data, `lead_score_export.py export` writes a pending file with only `row_id` and `note_text`. Copy that file to the inference Mac. `score_worker.py` writes a scores file with `row_id`, `score` and `basis`. Copy it back, and `lead_score_export.py import` writes only the score and basis fields. No other property is touched.

Input rows look like this: `{ "rows": [ { "row_id": "...", "note_text": "..." } ] }`. A bare list of those objects also works. Scores look like `{ "rows": [ { "row_id": "...", "score": "hot|warm|cold|unscored", "basis": "..." } ] }`.

## Triage

`gemma_triage.py` reads local JSON exports and logs what the model says, so you can compare it with your own labels before trusting it.

- Lane A labels each inbox snippet `urgent`, `normal`, `low` or `noise`, adds a category, and flags `needs_human`.
- Lane B is a first pass gate for draft replies. It reports `pass_first_gate`, hard fails and style flags.
- Each lane goes to the model as one batch per window, never one call per item.
- Text is stripped of bearer tokens, `sk-` and `xoxb-` shapes, PIN lines, phone numbers, meeting links and common secret keys in query strings before a prompt is built.
- `--write-pending` writes the request file and does not call Ollama. Use it when the machine running the script cannot reach the machine running Ollama, then copy the request over and bring the response back with `--apply-results`.
- `--report` prints agreement against baseline labels when you have them. The stated target is recall of 90 percent or better on urgent or needs human, with zero missed urgent.
- If Ollama is unreachable, asleep or slow, the script logs `gemma_skipped` and exits 0. The scoring scripts exit 4 after saving whatever state they already have.

## Optional nightly job on macOS

`launchd/com.example.localai.nightly.plist` is a sample, not a recipe to run as is. Its label is `com.example.localai.nightly`. It runs `score_worker.py` at 02:30 local time on `$HOME/localai/pending.json` and writes `$HOME/localai/scores.json`. Logs go to `/tmp/com.example.localai.nightly.out` and `.err`. The file uses `$HOME` because a literal `<YOUR_HOME>` is not valid XML. Check that the plist parses, then copy it to your LaunchAgents folder, fix the paths, and load it.

```bash
python3 -c "import plistlib; d = plistlib.load(open('launchd/com.example.localai.nightly.plist','rb')); print(d['Label'], d['StartCalendarInterval'])"
```

```text
launchctl load ~/Library/LaunchAgents/com.example.localai.nightly.plist
```

A nightly export step on the data machine should stop when there is no work, so the model machine is not woken for an empty queue.

## Environment variables

All of these appear in `examples/env.example` or in a script's `--help`.

| Variable | Used by | Notes |
|---|---|---|
| `OLLAMA_HOST` | all scripts | Default `http://127.0.0.1:11434`. |
| `OLLAMA_MODEL` | scoring, triage | Defaults `gemma4:26b` for scoring and `gemma4:e2b` for triage. |
| `LEAD_SCORE_STATE`, `LEAD_SCORE_DIR` | scorer, export | State file and working folder. |
| `TRIAGE_WORK_DIR`, `TRIAGE_CSV`, `TRIAGE_SAMPLES` | triage | Request files, results CSV, sample file. |
| `TRIAGE_INBOX_DIR`, `TRIAGE_DRAFTS_DIR` | triage | Folders of dated JSON exports. |
| `INFERENCE_DIR` | triage | Placeholder drop folder on the model machine. |
| `TRIAGE_END` | triage | Optional stop time for a shadow window. There is no built in end date. |
| `SLOP_CHECK` | triage | Optional path to your own style check script. Not included here. |
| `ORG_ADDRESS_CORRECT`, `ORG_ADDRESS_WRONG_EXAMPLES` | triage Lane B | Optional plain text address tells. |
| `NOTION_TOKEN`, `NOTION_LEAD_INDEX_DB`, `NOTION_VERSION` | scorer, export | Only for live CRM reads and writes. Keep them off the model machine. |
| `NOTION_API_KEY`, `HUBSPOT_TOKEN`, `HUBSPOT_API_KEY`, `CRM_TOKEN`, `CRM_API_KEY` | worker, `call_ollama.sh` | Refused or unset on purpose. Never set these on the model machine. |

## Limits

- CPU only inference is slow. On the iMac above, `gemma4:26b` ran at about 6.7 tokens per second. Plan for a nightly batch, not a live answer.
- Ollama thinks by default. These jobs turn thinking off for classification and scoring, which keeps them fast.
- The scorer writes a basis that must trace back to the notes. It still can be wrong. A person reviews every score before it drives any action.
- Triage labels are for a shadow window. Compare them with your own labels using `--report` before you let them influence anything.
- Nothing in this kit sends email, posts, or spends money. The scorer never creates CRM rows, and import writes only the score and basis fields.
- Live inbox and draft collectors expect dated JSON exports already on disk. The kit has no mail or CRM exporter beyond `lead_score_export.py`.
- Files in `examples/` are invented. Placeholders such as `<YOUR_HOME>`, `<OLLAMA_HOST>`, `<YOUR_CORRECT_ADDRESS>`, `<WRONG_ADDRESS_A>` and `<WRONG_ADDRESS_B>` stay placeholders until you fill them in.
- Never copy a token or key into a request file, a plist, or this folder.
