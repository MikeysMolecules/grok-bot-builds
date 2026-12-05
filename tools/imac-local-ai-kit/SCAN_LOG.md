# Scan log (stage 1)

All commands were run from this kit folder. Free tools only. $0.

## Secret scanner: gitleaks

- Tool: gitleaks
- Version: 8.16.0-1+b12 (Debian package; `gitleaks version` prints "version is set by build process")
- Binary mtime: 2025-06-22 13:35:13 ET
- Command:

```
gitleaks detect --no-git --no-banner -s . -f json --exit-code 0
```

- Finding count: 0
- Raw report JSON:

```
[]
```

- Stderr/log: `scan completed in 26.5ms` / `no leaks found`

A second secret scanner (the other common free option named in the brief) was not already installed. gitleaks plus the rg pass below met the check, so no second scanner was added.

## rg pass

Command pattern, run once per needle from the brief:

```
rg -n -i -- '<needle>' .
```

The brief's needles include the source username, a macOS home-path prefix, a box root-path prefix, `@`, a well-known CRM vendor name, a source client short name, a source org short name, a source company-group name, and the source machine-id string.

### Needles with no hits

- source username
- macOS home-path prefix
- box root-path prefix
- source client short name
- source org short name
- source company-group name
- source machine-id string

Those strings were also kept out of this log so the pass stays clean.

### `@` hits (all intended)

Invented EXAMPLE DATA addresses (not real people or inboxes):

- `jordan@example.com` — `examples/leads_notes.json`, `examples/leads_pending.json`, `examples/triage_samples.json`
- `alex@example.org` — same three files (notes, pending, samples)
- `sam@example.net` — same three files
- `riley@example.com` — same three files
- `noreply@example.com` — `examples/triage_samples.json`
- `casey@example.com` — `examples/triage_samples.json`

curl `@file` syntax (not an email):

- `scripts/call_ollama.sh`: `-d @"$REQ"`
- `scripts/gemma_triage.py`: `-d @REQ -o OUT.json` in the pending-manifest note

Repeats of those same example addresses and of the curl `@file` form also appear in this scan log.

### CRM-vendor-name hits (all intended placeholders)

These are token *names* to refuse or unset, not a CRM connection and not a key value:

- `HUBSPOT_TOKEN` and `HUBSPOT_API_KEY` in `scripts/score_worker.py` (refuse list)
- `HUBSPOT_TOKEN` and `HUBSPOT_API_KEY` in `scripts/call_ollama.sh` (help text and `env -u`)
- `HUBSPOT_TOKEN` in `scripts/gemma_triage.py` (secret-strip regex and pending-manifest unset list)
- `HUBSPOT_TOKEN` and `<HUBSPOT_TOKEN>` in `SETUP_NOTES.md`, `CHANGELOG.md`, and `examples/env.example`
- The same placeholder names are listed again in this scan log and in the placeholder list below

## Placeholder list

Used in the kit so a later README can say what to replace:

| Placeholder | Meaning |
| --- | --- |
| `<YOUR_HOME>` | Home directory on the inference machine (or wherever you install the kit) |
| `$HOME` | Same as `<YOUR_HOME>`, used in the sample plist because a literal `<YOUR_HOME>` is not valid XML |
| `<OLLAMA_HOST>` | Ollama base URL; default `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | Model tag; defaults `gemma4:26b` (scoring) and `gemma4:e2b` (triage) |
| `<YOUR_CORRECT_ADDRESS>` | Your real public address, for the Lane B typo check |
| `<WRONG_ADDRESS_A>`, `<WRONG_ADDRESS_B>` | Example wrong-address tells for that check |
| `<HUBSPOT_TOKEN>`, `<CRM_TOKEN>` | Names of CRM secrets that must stay off the inference machine (also `HUBSPOT_API_KEY`, `CRM_API_KEY`, `NOTION_TOKEN`, `NOTION_API_KEY`) |
| `NOTION_LEAD_INDEX_DB` | Optional CRM database id; no default is baked in |
| `LEAD_SCORE_STATE`, `LEAD_SCORE_DIR` | Local state file and directory (default `state/`) |
| `TRIAGE_WORK_DIR`, `TRIAGE_CSV`, `TRIAGE_SAMPLES`, `TRIAGE_INBOX_DIR`, `TRIAGE_DRAFTS_DIR`, `TRIAGE_END` | Triage paths and optional shadow end time |
| `INFERENCE_DIR` | Dest dir on the inference machine; default `<YOUR_HOME>/localai/queue` |
| `SLOP_CHECK` | Optional path to a local style-check script (not shipped) |
| `com.example.localai.nightly` | Sample LaunchAgent label |
| `you@example.com` (and the invented `jordan@example.com`, `alex@example.org`, `sam@example.net`, `riley@example.com`, `casey@example.com`, `noreply@example.com`) | EXAMPLE DATA only |

Invented EXAMPLE DATA names (not placeholders you must replace, just fictional): Maple Street Soap Co., Northriver Bakery, Cedar and Pine Outfitters, Harbor Light Dental, Jordan Lee, Alex Rivera, Sam Patel, Riley Chen, Casey Ng.

## Script dry-run check

Each script's `--help` exited 0. Dry runs against EXAMPLE DATA (Ollama not called) also exited 0:

```
python3 scripts/lead_score_gemma.py --help
python3 scripts/lead_score_gemma.py --dry-run --input examples/leads_notes.json --state /tmp/lead_score_state.json --output /tmp/lead_scores.json
python3 scripts/lead_score_export.py --help
python3 scripts/lead_score_export.py --state /tmp/lead_score_state.json --dir /tmp export --input examples/leads_notes.json --out /tmp/pending.json --dry-run
python3 scripts/score_worker.py --help
python3 scripts/score_worker.py --dry-run --in examples/leads_pending.json --out /tmp/scores.json
python3 scripts/gemma_triage.py --help
python3 scripts/gemma_triage.py --dry-run --samples --work-dir /tmp/triage_work --csv /tmp/triage_shadow.csv
python3 scripts/call_ollama.sh --help
```

`--apply-results` against `examples/mock_ollama_laneA.json` and `examples/mock_ollama_laneB.json` also exited 0.
