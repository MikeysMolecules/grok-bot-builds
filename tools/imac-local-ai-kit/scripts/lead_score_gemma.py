#!/usr/bin/env python3
"""Score lead rows hot/warm/cold/unscored from existing notes only,
using a local Ollama model (default gemma4:26b).

This is the combined worker: it can read notes from a local JSON file,
or (optionally) from a Notion database. The model should run on the
same machine as Ollama, typically at <OLLAMA_HOST> (default
http://127.0.0.1:11434).

If you want a split layout where the inference machine never sees a
CRM token, use lead_score_export.py on the box and score_worker.py on
the inference machine instead of this script.

Nightly example (inference machine):

  python3 <YOUR_HOME>/localai/scripts/lead_score_gemma.py --once \\
    --input <YOUR_HOME>/localai/pending.json --dry-run

  python3 <YOUR_HOME>/localai/scripts/lead_score_gemma.py --once \\
    --input <YOUR_HOME>/localai/pending.json --state <YOUR_HOME>/localai/state/lead_score_state.json

Env:
  OLLAMA_HOST             default http://127.0.0.1:11434
  OLLAMA_MODEL            default gemma4:26b
  LEAD_SCORE_STATE        default state/lead_score_state.json
  NOTION_TOKEN            required only for live Notion read/write
  NOTION_LEAD_INDEX_DB    required only for live Notion read/write (no default)
  NOTION_VERSION          default 2022-06-28

$0 local inference. No paid calls. Never creates CRM rows.
Does not invent facts in the score basis.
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
from datetime import datetime, timezone

API = "https://api.notion.com/v1"
VER = os.environ.get("NOTION_VERSION", "2022-06-28")
OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.environ.get("OLLAMA_MODEL", "gemma4:26b")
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


def notion_db():
    db = (os.environ.get("NOTION_LEAD_INDEX_DB") or "").strip()
    return db.replace("https://www.notion.so/", "").replace("https://notion.so/", "").split("?")[0]


def token():
    t = os.environ.get("NOTION_TOKEN") or os.environ.get("NOTION_API_KEY")
    if not t:
        sys.exit("ERROR: NOTION_TOKEN is not set (needed only for live CRM I/O)")
    return t


def hyphen(pid):
    p = re.sub(r"[^0-9a-fA-F]", "", pid or "")
    if len(p) == 32:
        return f"{p[0:8]}-{p[8:12]}-{p[12:16]}-{p[16:20]}-{p[20:32]}"
    return pid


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
        if not isinstance(it, dict):
            sys.exit("ERROR: each input row must be an object")
        rid = it.get("row_id") or it.get("id") or ""
        notes = it.get("note_text") or it.get("notes") or ""
        if not rid:
            sys.exit("ERROR: a row is missing row_id")
        out.append({"id": hyphen(rid) if re.sub(r"[^0-9a-fA-F]", "", rid) else rid, "notes": notes})
    return out


def ollama_score(items):
    out = []
    for it in items:
        prompt = (
            "You score one outreach lead as hot, warm, cold, or unscored.\n"
            "Use ONLY the notes below. Do not invent facts.\n"
            "Rules: hot = a positive human reply or clear buying interest already written in the notes; "
            "warm = a reply or engaged auto-reply or other documented interest that is not a decline; "
            "cold = a documented decline, bounce, wrong contact, or reject; "
            "unscored = the notes do not support a score.\n"
            "Return a single JSON object: "
            '{"score":"hot|warm|cold|unscored","basis":"which note fields and short quote"}.\n'
            "Notes:\n" + it["notes"][:4000]
        )
        body = {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "think": False,
            "options": {"temperature": 0},
        }
        r = urllib.request.Request(
            OLLAMA + "/api/generate",
            data=json.dumps(body).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(r, timeout=180) as resp:
                raw = json.loads(resp.read().decode())
        except Exception as e:
            raise RuntimeError(f"Ollama error on {OLLAMA}: {e}") from None
        text = (raw.get("response") or "").strip()
        m = re.search(r"\{.*\}", text, re.S)
        score, basis = "unscored", "model returned no parseable JSON; left unscored"
        if m:
            try:
                obj = json.loads(m.group(0))
                s = (obj.get("score") or "").strip().lower()
                if s in ("hot", "warm", "cold", "unscored"):
                    score = s
                basis = (obj.get("basis") or "").strip() or f"score from existing notes: {it['notes'][:180]}"
            except json.JSONDecodeError:
                pass
        if not any(
            k.lower() in basis.lower()
            for k in NOTE_FIELDS + STAMP_FIELDS + ["notes", "History", "Status", "reply", "dead", "decline"]
        ):
            basis = "Existing notes: " + basis
        out.append({"id": it["id"], "score": score, "basis": basis[:1900]})
    return out


def write_score(page_id, score, basis):
    props = {
        "Lead score": {"select": {"name": score}},
        "Score basis": {"rich_text": [{"text": {"content": basis[:1900]}}]},
    }
    if set(props) - NEW_ONLY:
        raise SystemExit("REFUSED non-score fields")
    return req("PATCH", f"/pages/{hyphen(page_id)}", {"properties": props})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true", help="Run one pass and exit (for a nightly job)")
    ap.add_argument("--state", default=DEFAULT_STATE, help="State JSON path (env LEAD_SCORE_STATE)")
    ap.add_argument("--input", help="Local JSON of rows (EXAMPLE DATA or an export). Skips CRM read.")
    ap.add_argument("--output", help="Optional local scores JSON to write (skips CRM write when set with --input)")
    ap.add_argument("--limit", type=int, default=0, help="Max rows to score this run (0 = no cap)")
    ap.add_argument("--all-with-notes", action="store_true", help="On a first run, score every row that has notes")
    ap.add_argument("--dry-run", action="store_true", help="Do not call Ollama and do not write scores")
    ap.add_argument("--check-ollama", action="store_true", help="Only ping Ollama and print the model list")
    args = ap.parse_args()

    if args.check_ollama:
        try:
            with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=10) as resp:
                tags = json.loads(resp.read().decode())
            names = [m.get("name") for m in tags.get("models") or []]
            print(json.dumps({"ok": True, "host": OLLAMA, "models": names}, indent=2))
        except Exception as e:
            print(json.dumps({"ok": False, "host": OLLAMA, "error": str(e)}))
            sys.exit(4)
        return

    os.makedirs(os.path.dirname(args.state) or ".", exist_ok=True)
    state = {"rows": {}, "last_run": None}
    if os.path.exists(args.state):
        with open(args.state, encoding="utf-8") as f:
            state = json.load(f)

    todo = []
    unscored_empty = 0
    skipped = 0
    use_notion = not args.input

    if args.input:
        rows = load_input_rows(args.input)
        for it in rows:
            blob = it["notes"] or ""
            h = notes_hash(blob)
            prev = (state.get("rows") or {}).get(it["id"]) or {}
            if prev.get("notes_hash") == h and prev.get("score"):
                skipped += 1
                continue
            if not blob.strip():
                unscored_empty += 1
                state.setdefault("rows", {})[it["id"]] = {
                    "notes_hash": h,
                    "score": "unscored",
                    "at": datetime.now(timezone.utc).isoformat(),
                }
                if args.limit and (len(todo) + unscored_empty) >= args.limit:
                    break
                continue
            todo.append({"id": it["id"], "notes": blob, "hash": h})
            if args.limit and (len(todo) + unscored_empty) >= args.limit:
                break
    else:
        db = notion_db()
        if not db:
            sys.exit(
                "ERROR: provide --input <file> (local JSON) or set NOTION_LEAD_INDEX_DB "
                "for a live CRM read. There is no baked-in database id."
            )
        if args.dry_run and not (os.environ.get("NOTION_TOKEN") or os.environ.get("NOTION_API_KEY")):
            sys.exit("ERROR: dry-run against a CRM still needs NOTION_TOKEN, or pass --input instead")
        for page in iter_pages(db):
            pid = page["id"]
            props = page.get("properties") or {}
            blob = notes_blob(props)
            h = notes_hash(blob)
            prev = (state.get("rows") or {}).get(pid) or {}
            if prev.get("notes_hash") == h and prev.get("score"):
                skipped += 1
                continue
            if not blob.strip():
                if prev.get("score") == "unscored" and prev.get("notes_hash") == h:
                    skipped += 1
                    continue
                if not args.dry_run:
                    write_score(
                        pid,
                        "unscored",
                        "No existing notes (History, Status raw, Title, Lead for, Status, or reply/dead stamps) to score from.",
                    )
                unscored_empty += 1
                state.setdefault("rows", {})[pid] = {
                    "notes_hash": h,
                    "score": "unscored",
                    "at": datetime.now(timezone.utc).isoformat(),
                }
                if args.limit and (len(todo) + unscored_empty) >= args.limit:
                    break
                continue
            todo.append({"id": pid, "notes": blob, "hash": h})
            if args.limit and (len(todo) + unscored_empty) >= args.limit:
                break

    print(f"to_score={len(todo)} empty_unscored={unscored_empty} skipped_unchanged={skipped} model={MODEL} host={OLLAMA}")
    if args.dry_run:
        print("dry-run: not calling the model, not writing scores")
        if args.output:
            payload = {
                "ok": True,
                "dry_run": True,
                "model": MODEL,
                "n": len(todo),
                "rows": [{"row_id": it["id"], "score": None, "basis": "dry-run; not scored"} for it in todo],
            }
            parent = os.path.dirname(args.output)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
                f.write("\n")
            print(f"wrote dry-run outline to {args.output}")
        return

    scored_rows = []
    scored = 0
    for i, it in enumerate(todo, 1):
        try:
            res = ollama_score([it])[0]
        except RuntimeError as e:
            print("STOP", e, file=sys.stderr)
            with open(args.state, "w", encoding="utf-8") as f:
                json.dump(state, f, indent=2)
            sys.exit(4)
        basis = res["basis"] + f" | tag_source=existing notes via {MODEL}"
        if use_notion and not args.output:
            write_score(it["id"], res["score"], basis)
        scored_rows.append({"row_id": it["id"], "score": res["score"], "basis": basis})
        state.setdefault("rows", {})[it["id"]] = {
            "notes_hash": it["hash"],
            "score": res["score"],
            "at": datetime.now(timezone.utc).isoformat(),
        }
        scored += 1
        if i % 5 == 0 or i == len(todo):
            print(f"  scored {i}/{len(todo)} last={res['score']}")
            with open(args.state, "w", encoding="utf-8") as f:
                json.dump(state, f, indent=2)

    if args.output:
        parent = os.path.dirname(args.output)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump({"ok": True, "model": MODEL, "n": scored, "rows": scored_rows}, f, indent=2, ensure_ascii=False)
            f.write("\n")

    state["last_run"] = datetime.now(timezone.utc).isoformat()
    with open(args.state, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    print(json.dumps({
        "ok": True,
        "scored": scored,
        "empty_unscored": unscored_empty,
        "skipped": skipped,
        "state": args.state,
        "output": args.output,
    }))


if __name__ == "__main__":
    main()
