#!/usr/bin/env python3
"""Inference-machine worker for lead scores. No CRM access. No token.

Reads a pending JSON produced by lead_score_export.py
({rows: [{row_id, note_text}, ...]} or a bare list of those objects)
and writes a scores JSON ({rows: [{row_id, score, basis}, ...]}).

Calls Ollama at <OLLAMA_HOST> (default http://127.0.0.1:11434) with
model gemma4:26b and think: false. Run this ON the machine that hosts
Ollama.

This script must never import, call, or read a Notion or CRM API, and
it must never read NOTION_TOKEN, NOTION_API_KEY, or <CRM_TOKEN>.
If any of those are set in the environment, it exits before doing work.

Usage:
  python3 <YOUR_HOME>/localai/scripts/score_worker.py \\
    --in  <YOUR_HOME>/localai/pending.json \\
    --out <YOUR_HOME>/localai/scores.json

  python3 score_worker.py --dry-run --in examples/leads_pending.json --out /tmp/scores.json

Env:
  OLLAMA_HOST   default http://127.0.0.1:11434
  OLLAMA_MODEL  default gemma4:26b

$0 local inference. No paid calls. No sends.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request

OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.environ.get("OLLAMA_MODEL", "gemma4:26b")
ALLOWED = {"hot", "warm", "cold", "unscored"}
FORBIDDEN_ENV = (
    "NOTION_TOKEN",
    "NOTION_API_KEY",
    "HUBSPOT_TOKEN",
    "HUBSPOT_API_KEY",
    "CRM_TOKEN",
    "CRM_API_KEY",
)


def refuse_token():
    present = [name for name in FORBIDDEN_ENV if os.environ.get(name)]
    if present:
        sys.exit(
            "REFUSED: a CRM token is set (" + ", ".join(present) + "). "
            "This worker must never have CRM access. Unset it and rerun."
        )


def load_pending(path):
    raw = json.loads(open(path, encoding="utf-8").read())
    if isinstance(raw, dict) and "rows" in raw:
        items = raw["rows"]
    elif isinstance(raw, list):
        items = raw
    else:
        sys.exit("ERROR: pending JSON must be a list or {rows: [...]}")
    out = []
    for it in items:
        rid = it.get("row_id") or it.get("id")
        notes = it.get("note_text") or it.get("notes") or ""
        if not rid:
            sys.exit("ERROR: a pending row is missing row_id")
        out.append({"row_id": rid, "note_text": notes})
    return out


def score_one(note_text):
    prompt = (
        "You score one outreach lead as hot, warm, cold, or unscored.\n"
        "Use ONLY the notes below. Do not invent facts.\n"
        "Rules: hot = a positive human reply or clear buying interest already written in the notes; "
        "warm = a reply or engaged auto-reply or other documented interest that is not a decline; "
        "cold = a documented decline, bounce, wrong contact, or reject; "
        "unscored = the notes do not support a score.\n"
        "Return a single JSON object: "
        '{"score":"hot|warm|cold|unscored","basis":"which note fields and short quote"}.\n'
        "Notes:\n" + (note_text or "")[:4000]
    )
    body = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    }
    req = urllib.request.Request(
        OLLAMA + "/api/generate",
        data=json.dumps(body).encode(),
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        raw = json.loads(resp.read().decode())
    text = (raw.get("response") or "").strip()
    m = re.search(r"\{.*\}", text, re.S)
    score, basis = "unscored", "model returned no parseable JSON; left unscored"
    if m:
        try:
            obj = json.loads(m.group(0))
            s = (obj.get("score") or "").strip().lower()
            if s in ALLOWED:
                score = s
            basis = (obj.get("basis") or "").strip() or (
                "score from existing notes: " + (note_text or "")[:180]
            )
        except json.JSONDecodeError:
            pass
    if not any(
        k.lower() in basis.lower()
        for k in (
            "history",
            "status",
            "title",
            "lead for",
            "contact",
            "project",
            "notes",
            "reply",
            "dead",
            "decline",
            "contacted",
            "deal",
        )
    ):
        basis = "Existing notes: " + basis
    return {
        "score": score,
        "basis": basis[:1900],
        "eval_count": raw.get("eval_count"),
        "eval_duration": raw.get("eval_duration"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="inp", required=False, help="Pending JSON from a box-side export")
    ap.add_argument("--out", required=False, help="Scores JSON to write")
    ap.add_argument("--check-ollama", action="store_true", help="Ping Ollama and exit")
    ap.add_argument("--dry-run", action="store_true", help="Load input and write a dry-run outline; skip Ollama")
    args = ap.parse_args()

    if not args.check_ollama:
        refuse_token()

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

    if not args.inp or not args.out:
        sys.exit("ERROR: --in and --out are required unless you pass --check-ollama or --help")

    items = load_pending(args.inp)
    if args.dry_run:
        rows = [
            {"row_id": it["row_id"], "score": None, "basis": "dry-run; not scored"}
            for it in items
        ]
        payload = {"ok": True, "dry_run": True, "model": MODEL, "n": len(rows), "rows": rows}
        parent = os.path.dirname(args.out)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(json.dumps({"ok": True, "dry_run": True, "out": args.out, "n": len(rows)}, indent=2))
        return

    rows = []
    for i, it in enumerate(items, 1):
        res = score_one(it["note_text"])
        rows.append({"row_id": it["row_id"], "score": res["score"], "basis": res["basis"]})
        print(f"{i}/{len(items)} {it['row_id']} score={res['score']}", flush=True)

    payload = {"model": MODEL, "n": len(rows), "rows": rows}
    parent = os.path.dirname(args.out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps({"ok": True, "out": args.out, "n": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
