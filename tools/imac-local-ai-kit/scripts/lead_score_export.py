#!/usr/bin/env python3
"""Box-side lead score export/import.

CRM access stays on the box (or whatever machine holds the token).
This script never talks to Ollama. The inference worker (score_worker.py)
never talks to the CRM and must never have a token.

  export  Read new or changed rows and write ONLY {row_id, note_text}.
  import  Read a scores JSON of {row_id, score, basis} and write only
          Lead score and Score basis. Other properties are never touched.

You can also run export against a local JSON file (--input) so the
script works without a CRM token. That path is how the bundled EXAMPLE
DATA is tested.

Env:
  NOTION_TOKEN          required for live CRM I/O only
  NOTION_LEAD_INDEX_DB  required for live CRM I/O only (no default)
  NOTION_VERSION        default 2022-06-28
  LEAD_SCORE_STATE      default state/lead_score_state.json
  LEAD_SCORE_DIR        default state

$0. No paid calls. No sends. Never creates rows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://api.notion.com/v1"
VER = os.environ.get("NOTION_VERSION", "2022-06-28")
ET = ZoneInfo("America/New_York")
NOTE_FIELDS = [
    "History",
    "Status raw",
    "Title",
    "Lead for",
    "Status",
    "Contact",
    "Project/Company",
]
STAMP_FIELDS = ["Contacted date", "Replied", "Dead lead", "Deal status", "Reply copy"]
NEW_ONLY = {"Lead score", "Score basis"}
DEFAULT_STATE = os.environ.get("LEAD_SCORE_STATE", "state/lead_score_state.json")
DEFAULT_DIR = os.environ.get("LEAD_SCORE_DIR", "state")
ALLOWED_SCORES = {"hot", "warm", "cold", "unscored"}


def notion_db():
    db = (os.environ.get("NOTION_LEAD_INDEX_DB") or "").strip()
    return db.replace("https://www.notion.so/", "").replace("https://notion.so/", "").split("?")[0]


def token():
    t = os.environ.get("NOTION_TOKEN") or os.environ.get("NOTION_API_KEY")
    if not t:
        sys.exit("ERROR: NOTION_TOKEN is not set (box only; never copy this to the inference machine)")
    return t


def hyphen(pid):
    p = re.sub(r"[^0-9a-fA-F]", "", pid or "")
    if len(p) == 32:
        return f"{p[0:8]}-{p[8:12]}-{p[12:16]}-{p[16:20]}-{p[20:32]}"
    return pid


def compact(pid):
    return re.sub(r"[^0-9a-fA-F]", "", pid or "").lower()


def today_et():
    return datetime.now(ET).strftime("%Y-%m-%d")


def now_et():
    return datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S %Z")


def req(method, path, body=None, retries=5):
    data = None if body is None else json.dumps(body).encode()
    last = None
    for i in range(retries):
        r = urllib.request.Request(
            API + path,
            data=data,
            method=method,
            headers={
                "Authorization": "Bearer " + token(),
                "Notion-Version": VER,
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            err = e.read().decode(errors="replace")
            last = f"HTTP {e.code} {err[:400]}"
            if e.code in (429, 502, 503, 504):
                time.sleep(min(2**i, 30))
                continue
            raise RuntimeError(last) from None
        except Exception as e:
            last = str(e)
            time.sleep(min(2**i, 15))
    raise RuntimeError(last)


def plain(prop):
    if not prop or not isinstance(prop, dict):
        return ""
    t = prop.get("type")
    if t in ("rich_text", "text"):
        return "".join(x.get("plain_text", "") for x in (prop.get("rich_text") or [])).strip()
    if t == "title":
        return "".join(x.get("plain_text", "") for x in (prop.get("title") or [])).strip()
    if t == "select":
        sel = prop.get("select") or {}
        return (sel.get("name") or "").strip()
    if t == "checkbox":
        return "yes" if prop.get("checkbox") else ""
    if t == "date":
        d = prop.get("date") or {}
        return (d.get("start") or "").strip()
    if t == "email":
        return (prop.get("email") or "").strip()
    return ""


def notes_blob(props):
    parts = []
    for name in NOTE_FIELDS + STAMP_FIELDS:
        val = plain(props.get(name) or {})
        if val:
            parts.append(f"{name}: {val}")
    return "\n".join(parts)


def notes_hash(blob):
    return hashlib.sha256(blob.encode()).hexdigest()


def load_state(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"rows": {}}


def save_state(path, state):
    parent = os.path.dirname(path) or "."
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")


def load_input_rows(path):
    raw = json.loads(open(path, encoding="utf-8").read())
    if isinstance(raw, dict) and "rows" in raw:
        items = raw["rows"]
    elif isinstance(raw, list):
        items = raw
    else:
        sys.exit("ERROR: input JSON must be a list or {rows: [...]}")
    out = []
    for it in items:
        rid = it.get("row_id") or it.get("id") or ""
        notes = it.get("note_text") or it.get("notes") or ""
        props = it.get("properties")
        if not notes and isinstance(props, dict):
            notes = notes_blob(props)
        if not rid:
            sys.exit("ERROR: a row is missing row_id")
        out.append({"id": hyphen(rid) if compact(rid) else rid, "notes": notes})
    return out


def iter_pages(db):
    cursor = None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        out = req("POST", f"/databases/{hyphen(db)}/query", body)
        for page in out.get("results") or []:
            yield page
        if not out.get("has_more"):
            break
        cursor = out.get("next_cursor")


def cmd_export(args):
    state = load_state(args.state)
    pending = []
    skipped_empty = 0
    skipped_unchanged = 0
    scanned = 0

    if args.input:
        source_rows = load_input_rows(args.input)
        records = [{"id": r["id"], "blob": r["notes"]} for r in source_rows]
    else:
        db = notion_db()
        if not db:
            sys.exit(
                "ERROR: provide --input <file> or set NOTION_LEAD_INDEX_DB. "
                "There is no baked-in database id."
            )
        records = []
        for page in iter_pages(db):
            pid = page["id"]
            if args.page_id and compact(pid) not in {compact(x) for x in args.page_id}:
                continue
            records.append({"id": hyphen(pid), "blob": notes_blob(page.get("properties") or {})})

    for rec in records:
        scanned += 1
        pid = rec["id"]
        blob = rec["blob"]
        h = notes_hash(blob)
        prev = (state.get("rows") or {}).get(pid) or {}
        if not blob.strip():
            skipped_empty += 1
            state.setdefault("rows", {})[pid] = {"notes_hash": h, "empty": True, "at": now_et()}
            continue
        if prev.get("notes_hash") == h and not args.force:
            skipped_unchanged += 1
            continue
        pending.append({"row_id": pid, "note_text": blob[:4000]})
        state.setdefault("rows", {})[pid] = {
            **{k: v for k, v in prev.items() if k != "empty"},
            "notes_hash": h,
            "pending": True,
            "exported_at": now_et(),
        }
        if args.limit and len(pending) >= args.limit:
            break

    out_path = args.out or os.path.join(args.dir, f"pending_{today_et()}.json")
    parent = os.path.dirname(out_path) or args.dir
    os.makedirs(parent, exist_ok=True)
    payload = {"exported_at_et": now_et(), "n": len(pending), "rows": pending}
    if args.dry_run:
        payload["dry_run"] = True
        payload["note"] = "dry-run; would write this pending file and update state"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if not args.dry_run:
        state["last_export"] = {
            "at": now_et(),
            "out": out_path,
            "n": len(pending),
            "skipped_unchanged": skipped_unchanged,
            "skipped_empty": skipped_empty,
            "scanned": scanned,
        }
        save_state(args.state, state)
    print(json.dumps({
        "ok": True,
        "mode": "export",
        "dry_run": bool(args.dry_run),
        "out": out_path,
        "n": len(pending),
        "skipped_unchanged": skipped_unchanged,
        "skipped_empty": skipped_empty,
        "scanned": scanned,
        "state": args.state,
    }, indent=2))


def cmd_import(args):
    raw = json.load(open(args.scores, encoding="utf-8"))
    if isinstance(raw, dict) and "rows" in raw:
        items = raw["rows"]
    elif isinstance(raw, list):
        items = raw
    else:
        sys.exit("ERROR: scores JSON must be a list or {rows: [...]}")

    state = load_state(args.state)
    written = 0
    skipped_same = 0
    failed = 0
    log = []
    use_crm = not args.dry_run and not args.local_only

    if use_crm and not notion_db():
        sys.exit(
            "ERROR: set NOTION_LEAD_INDEX_DB for a live import, or pass --dry-run / --local-only "
            "to update local state only."
        )

    for it in items:
        pid = hyphen(it.get("row_id") or it.get("id") or "")
        score = (it.get("score") or "").strip().lower() if it.get("score") else ""
        if not pid or (compact(pid) and len(compact(pid)) != 32 and use_crm):
            failed += 1
            log.append({"ok": False, "row_id": pid, "error": "bad row_id"})
            continue
        if it.get("score") is None and args.dry_run:
            skipped_same += 1
            log.append({"ok": True, "row_id": pid, "skipped": "dry-run unscored"})
            continue
        if score not in ALLOWED_SCORES:
            failed += 1
            log.append({"ok": False, "row_id": pid, "error": f"bad score {score!r}"})
            continue
        if score == "unscored" and not args.allow_unscored:
            skipped_same += 1
            log.append({"ok": True, "row_id": pid, "skipped": "unscored"})
            continue
        basis = (it.get("basis") or "").strip() or "score from existing notes"
        if "tag_source" not in basis:
            basis = basis + " | tag_source=existing notes via gemma4:26b"
        basis = basis[:1900]

        if args.dry_run or args.local_only:
            written += 1
            prev = (state.get("rows") or {}).get(pid) or {}
            state.setdefault("rows", {})[pid] = {
                **prev,
                "score": score or None,
                "pending": False,
                "imported_at": now_et(),
                "dry_run": bool(args.dry_run),
            }
            log.append({"ok": True, "row_id": pid, "written": not args.dry_run, "dry_run": bool(args.dry_run), "score": score})
            continue

        page = req("GET", f"/pages/{pid}")
        props = page.get("properties") or {}
        current = plain(props.get("Lead score") or {})
        if current == score and not args.overwrite_same:
            skipped_same += 1
            prev = (state.get("rows") or {}).get(pid) or {}
            state.setdefault("rows", {})[pid] = {
                **prev,
                "score": score,
                "pending": False,
                "imported_at": now_et(),
                "skipped_same_score": True,
            }
            log.append({"ok": True, "row_id": pid, "skipped": "same score", "score": score})
            continue

        patch = {
            "Lead score": {"select": {"name": score}},
            "Score basis": {"rich_text": [{"text": {"content": basis}}]},
        }
        if set(patch) - NEW_ONLY:
            sys.exit("REFUSED non-score fields")
        try:
            req("PATCH", f"/pages/{pid}", {"properties": patch})
        except Exception as e:
            failed += 1
            log.append({"ok": False, "row_id": pid, "error": str(e)[:300]})
            continue
        written += 1
        prev = (state.get("rows") or {}).get(pid) or {}
        state.setdefault("rows", {})[pid] = {
            **prev,
            "score": score,
            "pending": False,
            "imported_at": now_et(),
            "skipped_same_score": False,
        }
        log.append({"ok": True, "row_id": pid, "written": True, "score": score, "previous": current or None})

    if not args.dry_run:
        state["last_import"] = {
            "at": now_et(),
            "scores": args.scores,
            "written": written,
            "skipped_same": skipped_same,
            "failed": failed,
        }
        save_state(args.state, state)

    log_path = os.path.join(args.dir, f"import_log_{today_et()}.jsonl")
    os.makedirs(args.dir, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as f:
        for row in log:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({
        "ok": failed == 0,
        "mode": "import",
        "dry_run": bool(args.dry_run),
        "written": written,
        "skipped_same": skipped_same,
        "failed": failed,
        "log": log_path,
        "state": args.state,
    }, indent=2))
    if failed:
        sys.exit(4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--state", default=DEFAULT_STATE, help="State JSON path (env LEAD_SCORE_STATE)")
    ap.add_argument("--dir", default=DEFAULT_DIR, help="Directory for pending files and import logs (env LEAD_SCORE_DIR)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ex = sub.add_parser("export", help="Write pending {row_id, note_text} JSON")
    ex.add_argument("--input", help="Local JSON of rows (skips CRM read)")
    ex.add_argument("--out", default="", help="Default: <LEAD_SCORE_DIR>/pending_YYYY-MM-DD.json")
    ex.add_argument("--limit", type=int, default=0, help="Max rows to export (0 = no cap)")
    ex.add_argument("--page-id", action="append", default=[], help="Only these page ids (repeatable)")
    ex.add_argument("--force", action="store_true", help="Export even if the notes hash is unchanged")
    ex.add_argument("--dry-run", action="store_true", help="Write the pending file; do not update state")

    im = sub.add_parser("import", help="Read scores JSON and write Lead score / Score basis")
    im.add_argument("--scores", required=True, help="Path to scores JSON")
    im.add_argument("--overwrite-same", action="store_true", help="Rewrite basis even if the score is unchanged")
    im.add_argument("--allow-unscored", action="store_true", help="Write 'unscored' instead of skipping it")
    im.add_argument("--dry-run", action="store_true", help="Do not call the CRM")
    im.add_argument("--local-only", action="store_true", help="Update local state only, no CRM writes")

    args = ap.parse_args()
    if args.cmd == "export":
        cmd_export(args)
    else:
        cmd_import(args)


if __name__ == "__main__":
    main()
