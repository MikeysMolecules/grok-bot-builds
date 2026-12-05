#!/usr/bin/env python3
"""Local-model shadow logger for two triage lanes (Lane A inbox, Lane B drafts).

Behavior:
  - Reads local JSON exports (inbox snippets and drafts). It does not send,
    post, or spend, and it does not wake other tools.
  - Payloads are text only and are stripped of tokens, PINs, phones, and
    credential-like strings before any inference-machine contact.
  - Batches each lane into one Ollama call per window (never per-item pings).
  - If Ollama is unreachable, asleep, times out, or returns unusable JSON,
    logs gemma_skipped and exits 0 (clean fallback; no loop).

This script talks to Ollama only at <OLLAMA_HOST> (default
http://127.0.0.1:11434). Unattended box cron often cannot reach a
loopback-only Ollama on another machine; in that case use --write-pending
and copy the request JSON to the inference machine, or set OLLAMA_HOST
to a reachable URL.

  --write-pending   emit today's sanitized request JSON and do not call Ollama
  --dry-run         same skip of the HTTP call, using EXAMPLE DATA when
                    --samples is set
  --apply-results   score an /api/generate response into the CSV
  --report          print agreement stats against baseline labels

Agreement (computed by --report):
  Positive class = urgency == urgent OR needs_human == true (Lane A),
  compared to a baseline label when one exists. Target: recall >= 90%
  on that class, and 0 missed urgent (baseline urgent where the model
  was not urgent and not needs_human). Lane B compares pass_first_gate
  to an optional local style-check FAIL when a baseline is present.

Env:
  OLLAMA_HOST       default http://127.0.0.1:11434
  OLLAMA_MODEL      default gemma4:e2b
  TRIAGE_WORK_DIR   default ./work
  TRIAGE_CSV        default <work>/triage_shadow.csv
  TRIAGE_SAMPLES    default bundled examples/triage_samples.json
  TRIAGE_INBOX_DIR  directory of inbox_gmail_YYYY-MM-DD.json / pending_YYYY-MM-DD.json
  TRIAGE_DRAFTS_DIR directory of drafts_YYYY-MM-DD.json / pending_YYYY-MM-DD.json
  SLOP_CHECK        optional path to a local style-check .py
  INFERENCE_DIR     placeholder dest dir, default <YOUR_HOME>/localai/queue
  ORG_ADDRESS_CORRECT           optional; included in the Lane B prompt
  ORG_ADDRESS_WRONG_EXAMPLES    optional comma-separated wrong-address tells
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zoneinfo
from pathlib import Path

TZ = zoneinfo.ZoneInfo("America/New_York")
CONNECT_S = 15
ITEM_CAP_S = 30
BATCH_CAP_S = 900
BODY_CHARS = 600

URGENCY = {"urgent", "normal", "low", "noise"}
CATEGORY = {"client", "lead_reply", "billing", "newsletter", "notification", "other"}

CSV_FIELDS = [
    "ts_et", "run_id", "lane", "item_id", "model", "status",
    "urgency", "category", "needs_human", "reason",
    "pass_first_gate", "hard_fails", "style_flags", "summary",
    "baseline_urgency", "baseline_needs_human", "baseline_pass_first_gate",
    "baseline_source", "agree_urgent_or_needs_human", "missed_urgent",
    "wall_s", "eval_count", "eval_duration_ns", "total_duration_ns", "tok_s",
    "skip_reason", "source_file",
]

SECRET_TEXT = re.compile(
    r"(?i)(NOTION_TOKEN\s*=|NOTION_API_KEY\s*=|HUBSPOT_TOKEN\s*=|CRM_TOKEN\s*="
    r"|bearer\s+[A-Za-z0-9._\-]{16,}|sk-[A-Za-z0-9]{16,}|xoxb-[A-Za-z0-9-]{16,})"
)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?1[\s.\-]?)?(?:\(?\d{3}\)?[\s.\-]?)\d{3}[\s.\-]?\d{4}(?!\d)")
PIN_RE = re.compile(r"(?i)\bPIN[:\s]+\d+")
QUERY_SECRET_RE = re.compile(r"(?i)([?&](tok|token|eid|pin|code|key|password|auth|hs)=)[^&\s]+")
MEET_RE = re.compile(r"https://(?:meet\.google\.com|tel\.meet)/[^\s]+")


def kit_root() -> Path:
    return Path(__file__).resolve().parent.parent


def default_samples() -> Path:
    env = os.environ.get("TRIAGE_SAMPLES")
    if env:
        return Path(env)
    return kit_root() / "examples" / "triage_samples.json"


def lane_a_prompt() -> str:
    return """You classify inbound email for a small business assistant.
Return ONLY one JSON object of the form {"items":[...]} with one element per email, in the same order, including every id given.
Each element must be:
{"id":"<id>","urgency":"urgent|normal|low|noise","category":"client|lead_reply|billing|newsletter|notification|other","needs_human":true|false,"reason":"<max 12 words>"}
Rules:
- urgent: a real person needs a same-day reply, a booked call changed, a payment/legal problem, or a hot lead asking to talk or buy.
- needs_human is true for urgent items and for any real person reply that is not pure noise.
- noise: marketing blasts, no-reply notifications with no action, automated receipts unless they show a problem.
- Do not invent facts. Use only the headers and snippet given.
- No markdown and no text outside the JSON object. Do not stop after the first item.

Emails:
"""


def lane_b_prompt() -> str:
    correct = os.environ.get("ORG_ADDRESS_CORRECT", "<YOUR_CORRECT_ADDRESS>")
    wrong = os.environ.get("ORG_ADDRESS_WRONG_EXAMPLES", "<WRONG_ADDRESS_A>, <WRONG_ADDRESS_B>")
    return (
        "You are a first-pass mechanical gate for email and outreach drafts.\n"
        "A deterministic slop check already ran; its FAIL/FLAG notes are included when present.\n"
        "Return ONLY one JSON object of the form {\"items\":[...]} with one element per draft, "
        "in the same order, including every id given.\n"
        "Each element must be:\n"
        '{"id":"<id>","pass_first_gate":true|false,"hard_fails":["..."],'
        '"style_flags":["..."],"summary":"<max 15 words>"}\n'
        "Hard fails: banned AI-slop tells (delve, tapestry, leverage, seamless, utilize, whilst, "
        "groundbreaking, innovative, cutting-edge, synergy, holistic, paradigm, unlock, unleash, "
        "streamline, bespoke, curated, game-changer); wrong org address ("
        f"{wrong}; correct is {correct}); missing CTA or link when the draft asks the reader "
        "to reply or click; empty or clearly broken draft.\n"
        "Style flags (do not fail the gate alone): em-dash or tone drift, filler phrasing, "
        "length odd for the type.\n"
        "pass_first_gate is false if any hard fail is present.\n"
        "No markdown and no text outside the JSON object. Do not stop after the first item.\n"
        "\n"
        "Drafts:\n"
    )


def now() -> datetime.datetime:
    return datetime.datetime.now(TZ)


def today_s(t: datetime.datetime | None = None) -> str:
    return (t or now()).strftime("%Y-%m-%d")


def ts_s(t: datetime.datetime | None = None) -> str:
    return (t or now()).strftime("%Y-%m-%d %I:%M:%S %p ET")


def strip_secrets(text: str) -> str:
    if not text:
        return ""
    s = SECRET_TEXT.sub("[redacted]", text)
    s = QUERY_SECRET_RE.sub(r"\1[redacted]", s)
    s = MEET_RE.sub("[meet-link]", s)
    s = PIN_RE.sub("PIN: [redacted]", s)
    s = PHONE_RE.sub("[phone]", s)
    if SECRET_TEXT.search(s):
        s = SECRET_TEXT.sub("[redacted]", s)
    return s


def first_600(text: str) -> str:
    s = re.sub(r"\s+", " ", strip_secrets(text or "")).strip()
    return s[:BODY_CHARS]


def load_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default


def parse_json_payload(text: str):
    if text is None:
        return None, "empty"
    s = text.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        return json.loads(s), "ok"
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", s, re.S)
        if not m:
            return None, "json_error"
        try:
            return json.loads(m.group(0)), "ok"
        except json.JSONDecodeError:
            return None, "json_error"


class Paths:
    def __init__(self, args):
        self.work = Path(args.work_dir)
        self.csv = Path(args.csv) if args.csv else self.work / "triage_shadow.csv"
        self.samples = Path(args.samples_file) if args.samples_file else default_samples()
        self.inbox = Path(args.inbox_dir) if args.inbox_dir else Path(os.environ.get("TRIAGE_INBOX_DIR", "inbox"))
        self.drafts = Path(args.drafts_dir) if args.drafts_dir else Path(os.environ.get("TRIAGE_DRAFTS_DIR", "drafts"))
        self.slop = Path(args.slop_check) if args.slop_check else Path(os.environ.get("SLOP_CHECK", ""))
        self.inference_dir = args.inference_dir or os.environ.get("INFERENCE_DIR", "<YOUR_HOME>/localai/queue")
        self.ollama = (args.ollama_host or os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")).rstrip("/")
        self.model = args.model


PATHS: Paths | None = None


def ensure_csv():
    PATHS.csv.parent.mkdir(parents=True, exist_ok=True)
    if not PATHS.csv.exists():
        with PATHS.csv.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=CSV_FIELDS).writeheader()


def append_rows(rows: list[dict]):
    ensure_csv()
    with PATHS.csv.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        for r in rows:
            w.writerow({k: r.get(k, "") for k in CSV_FIELDS})


def blank_row(**kw) -> dict:
    r = {k: "" for k in CSV_FIELDS}
    r.update(kw)
    return r


def collect_lane_a(date_s: str | None = None) -> list[dict]:
    items = []
    seen = set()

    def add(item):
        iid = str(item.get("id") or "").strip()
        if not iid or iid in seen:
            return
        seen.add(iid)
        items.append(item)

    dates = []
    t0 = now()
    if date_s:
        dates.append(date_s)
    for i in range(0, 8):
        dates.append((t0 - datetime.timedelta(days=i)).strftime("%Y-%m-%d"))
    inbox = PATHS.inbox
    for ds in dates:
        for name in (f"inbox_gmail_{ds}.json", f"pending_{ds}.json"):
            p = inbox / name
            data = load_json(p, [])
            if isinstance(data, dict):
                data = data.get("rows") or data.get("items") or data.get("messages") or []
            for x in data or []:
                if not isinstance(x, dict):
                    continue
                text = x.get("body_text") or x.get("reply_text") or x.get("body") or ""
                subj = x.get("subject") or ""
                if not subj and str(text).lower().startswith("subject:"):
                    line, _, rest = text.partition("\n")
                    subj = line.split(":", 1)[-1].strip()
                    text = rest
                add({
                    "id": x.get("id") or x.get("row_id") or "",
                    "from": x.get("from_address") or x.get("from") or x.get("sender") or "",
                    "subject": subj,
                    "body": first_600(text),
                    "source_file": str(p),
                    "baseline_urgency": x.get("baseline_urgency") or "",
                    "baseline_needs_human": x.get("baseline_needs_human") or "",
                    "baseline_source": x.get("baseline_source") or "",
                })
    return items


def _slop_baseline(text: str) -> tuple[str, str]:
    if not text.strip() or not PATHS.slop or not PATHS.slop.exists():
        return "", ""
    try:
        import importlib.util
        import tempfile

        spec = importlib.util.spec_from_file_location("slop_check_local", PATHS.slop)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fd, path = tempfile.mkstemp(prefix="shadow_slop_", suffix=".txt")
        try:
            os.write(fd, text.encode("utf-8", errors="replace"))
            os.close(fd)
            if hasattr(mod, "results"):
                mod.results.clear()
            if hasattr(mod, "check_file"):
                mod.check_file(Path(path))
                fails = [r for r in getattr(mod, "results", []) if r and r[0] == "FAIL"]
                return ("false" if fails else "true"), "slop_check.py"
            return "", ""
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass
    except Exception:
        return "", ""


def collect_lane_b(date_s: str | None = None) -> list[dict]:
    items = []
    seen = set()
    t0 = now()
    dates = []
    if date_s:
        dates.append(date_s)
    for i in range(0, 8):
        dates.append((t0 - datetime.timedelta(days=i)).strftime("%Y-%m-%d"))
    for ds in dates:
        for name in (f"drafts_{ds}.json", f"pending_{ds}.json"):
            p = PATHS.drafts / name
            data = load_json(p, {})
            rows = data.get("rows") if isinstance(data, dict) else data
            if not isinstance(rows, list):
                continue
            for x in rows:
                if not isinstance(x, dict):
                    continue
                iid = str(x.get("row_id") or x.get("id") or "").strip()
                if not iid or iid in seen:
                    continue
                seen.add(iid)
                body = (x.get("body") or x.get("text") or x.get("draft") or "").strip()
                subj = (x.get("subject") or "").strip()
                draft = strip_secrets((subj + "\n\n" + body).strip())
                gate, src = _slop_baseline(draft)
                items.append({
                    "id": iid,
                    "draft": draft[:4000],
                    "source_file": str(p),
                    "baseline_pass_first_gate": x.get("baseline_pass_first_gate") or gate,
                    "baseline_source": x.get("baseline_source") or src,
                })
    return items


def format_lane_a_block(items: list[dict]) -> str:
    parts = []
    for it in items:
        parts.append(
            f"id={it['id']}\nFrom: {strip_secrets(it.get('from') or '')}\n"
            f"Subject: {strip_secrets(it.get('subject') or '')}\n"
            f"Snippet: {first_600(it.get('body') or '')}\n"
        )
    return lane_a_prompt() + "\n".join(parts)


def format_lane_b_block(items: list[dict]) -> str:
    parts = []
    for it in items:
        note = ""
        if it.get("baseline_pass_first_gate") in (False, "false"):
            note = "\nDeterministic slop_check: FAIL"
        elif it.get("baseline_pass_first_gate") in (True, "true"):
            note = "\nDeterministic slop_check: PASS"
        parts.append(f"id={it['id']}{note}\nDraft:\n{it.get('draft') or ''}\n")
    return lane_b_prompt() + "\n".join(parts)


def ollama_request_body(model: str, prompt: str) -> dict:
    return {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "format": "json",
        "options": {"temperature": 0, "num_predict": 2048},
    }


def ping_ollama(timeout: int = CONNECT_S) -> tuple[bool, str, list]:
    try:
        with urllib.request.urlopen(PATHS.ollama + "/api/tags", timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
        names = [m.get("name") or m.get("model") for m in data.get("models") or []]
        return True, "ok", names
    except Exception as e:
        return False, f"{type(e).__name__}: {e}", []


def call_ollama(model: str, prompt: str, n_items: int) -> dict:
    timeout = min(BATCH_CAP_S, CONNECT_S + ITEM_CAP_S * max(n_items, 1))
    body = json.dumps(ollama_request_body(model, prompt)).encode()
    req = urllib.request.Request(
        PATHS.ollama + "/api/generate",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = json.loads(resp.read().decode())
        wall = time.time() - t0
    except Exception as e:
        return {
            "ok": False,
            "skip_reason": f"{type(e).__name__}: {e}",
            "wall_s": f"{time.time() - t0:.3f}",
            "raw": None,
        }
    text = raw.get("response") or ""
    parsed, why = parse_json_payload(text)
    eval_count = raw.get("eval_count") or 0
    eval_ns = raw.get("eval_duration") or 0
    total_ns = raw.get("total_duration") or 0
    tok_s = ""
    if eval_count and eval_ns:
        tok_s = f"{eval_count / (eval_ns / 1e9):.2f}"
    if parsed is None:
        return {
            "ok": False,
            "skip_reason": why,
            "wall_s": f"{wall:.3f}",
            "eval_count": eval_count,
            "eval_duration_ns": eval_ns,
            "total_duration_ns": total_ns,
            "tok_s": tok_s,
            "raw": raw,
            "response": text,
        }
    if isinstance(parsed, dict) and "id" in parsed:
        parsed = [parsed]
    if not isinstance(parsed, list):
        for k in ("results", "emails", "drafts", "items"):
            if isinstance(parsed, dict) and isinstance(parsed.get(k), list):
                parsed = parsed[k]
                break
        else:
            return {
                "ok": False,
                "skip_reason": "json_error:not_array",
                "wall_s": f"{wall:.3f}",
                "eval_count": eval_count,
                "eval_duration_ns": eval_ns,
                "total_duration_ns": total_ns,
                "tok_s": tok_s,
                "raw": raw,
                "response": text,
            }
    return {
        "ok": True,
        "items": parsed,
        "wall_s": f"{wall:.3f}",
        "eval_count": eval_count,
        "eval_duration_ns": eval_ns,
        "total_duration_ns": total_ns,
        "tok_s": tok_s,
        "raw": raw,
        "response": text,
    }


def verdict_map(parsed_items: list) -> dict:
    out = {}
    for it in parsed_items or []:
        if isinstance(it, dict) and it.get("id") is not None:
            out[str(it["id"])] = it
    return out


def lane_a_rows(run_id, model, src_items, result) -> list[dict]:
    rows = []
    parsed = result.get("items") if result.get("ok") else []
    vmap = verdict_map(parsed)
    status = "ok" if result.get("ok") else "gemma_skipped"
    if result.get("ok") is False and result.get("skip_reason", "").startswith("json_error"):
        status = "invalid_json"
    for it in src_items:
        verd = vmap.get(str(it["id"]), {})
        urgency = (verd.get("urgency") or "").strip().lower()
        needs = verd.get("needs_human")
        needs_s = "" if needs is None else str(bool(needs)).lower()
        base_u = (it.get("baseline_urgency") or "").strip().lower()
        base_n = str(it.get("baseline_needs_human") or "").strip().lower()
        base_pos = base_u == "urgent" or base_n in ("true", "1", "yes")
        model_pos = urgency == "urgent" or needs_s == "true"
        agree = ""
        missed = ""
        if it.get("baseline_urgency") or it.get("baseline_needs_human"):
            agree = "true" if (base_pos == model_pos) or (base_pos and model_pos) else "false"
            if base_pos and model_pos:
                agree = "true"
            elif base_pos and not model_pos:
                agree = "false"
            else:
                agree = "true" if not base_pos else "false"
            missed = "true" if (base_u == "urgent" and urgency != "urgent" and needs_s != "true") else "false"
        rows.append(blank_row(
            ts_et=ts_s(),
            run_id=run_id,
            lane="A",
            item_id=it["id"],
            model=model,
            status=status if result.get("ok") or status != "ok" else status,
            urgency=urgency,
            category=(verd.get("category") or ""),
            needs_human=needs_s,
            reason=(verd.get("reason") or ""),
            baseline_urgency=it.get("baseline_urgency") or "",
            baseline_needs_human=it.get("baseline_needs_human") or "",
            baseline_source=it.get("baseline_source") or "",
            agree_urgent_or_needs_human=agree,
            missed_urgent=missed,
            wall_s=result.get("wall_s") or "",
            eval_count=result.get("eval_count") or "",
            eval_duration_ns=result.get("eval_duration_ns") or "",
            total_duration_ns=result.get("total_duration_ns") or "",
            tok_s=result.get("tok_s") or "",
            skip_reason="" if result.get("ok") else (result.get("skip_reason") or ""),
            source_file=it.get("source_file") or "",
        ))
    if not src_items:
        rows.append(blank_row(
            ts_et=ts_s(), run_id=run_id, lane="A", model=model,
            status=status, skip_reason=result.get("skip_reason") or "",
        ))
    return rows


def lane_b_rows(run_id, model, src_items, result) -> list[dict]:
    rows = []
    parsed = result.get("items") if result.get("ok") else []
    vmap = verdict_map(parsed)
    status = "ok" if result.get("ok") else "gemma_skipped"
    if result.get("ok") is False and str(result.get("skip_reason") or "").startswith("json_error"):
        status = "invalid_json"
    for it in src_items:
        verd = vmap.get(str(it["id"]), {})
        gate = verd.get("pass_first_gate")
        gate_s = "" if gate is None else str(bool(gate)).lower()
        base = str(it.get("baseline_pass_first_gate") or "").strip().lower()
        agree = ""
        if base in ("true", "false"):
            agree = "true" if base == gate_s else "false"
        hard = verd.get("hard_fails") or []
        style = verd.get("style_flags") or []
        if not isinstance(hard, list):
            hard = [hard]
        if not isinstance(style, list):
            style = [style]
        rows.append(blank_row(
            ts_et=ts_s(),
            run_id=run_id,
            lane="B",
            item_id=it["id"],
            model=model,
            status=status,
            pass_first_gate=gate_s,
            hard_fails=";".join(str(x) for x in hard),
            style_flags=";".join(str(x) for x in style),
            summary=(verd.get("summary") or ""),
            baseline_pass_first_gate=it.get("baseline_pass_first_gate") or "",
            baseline_source=it.get("baseline_source") or "",
            agree_urgent_or_needs_human=agree,
            wall_s=result.get("wall_s") or "",
            eval_count=result.get("eval_count") or "",
            eval_duration_ns=result.get("eval_duration_ns") or "",
            total_duration_ns=result.get("total_duration_ns") or "",
            tok_s=result.get("tok_s") or "",
            skip_reason="" if result.get("ok") else (result.get("skip_reason") or ""),
            source_file=it.get("source_file") or "",
        ))
    return rows


def write_pending(lane_a, lane_b, model: str, run_id: str) -> dict:
    PATHS.work.mkdir(parents=True, exist_ok=True)
    out = {"run_id": run_id, "model": model, "ts_et": ts_s(), "lanes": {}}
    if lane_a:
        prompt = format_lane_a_block(lane_a)
        req_body = ollama_request_body(model, prompt)
        p = PATHS.work / f"{run_id}_laneA_req.json"
        p.write_text(json.dumps(req_body, ensure_ascii=False, indent=2), encoding="utf-8")
        meta = PATHS.work / f"{run_id}_laneA_items.json"
        meta.write_text(json.dumps(lane_a, ensure_ascii=False, indent=2), encoding="utf-8")
        out["lanes"]["A"] = {"req": str(p), "n": len(lane_a)}
    if lane_b:
        prompt = format_lane_b_block(lane_b)
        req_body = ollama_request_body(model, prompt)
        p = PATHS.work / f"{run_id}_laneB_req.json"
        p.write_text(json.dumps(req_body, ensure_ascii=False, indent=2), encoding="utf-8")
        meta = PATHS.work / f"{run_id}_laneB_items.json"
        meta.write_text(json.dumps(lane_b, ensure_ascii=False, indent=2), encoding="utf-8")
        out["lanes"]["B"] = {"req": str(p), "n": len(lane_b)}
    manifest = PATHS.work / f"{run_id}_manifest.json"
    out["inference_dir"] = PATHS.inference_dir
    out["note"] = (
        "Copy the *_req.json files to "
        f"{PATHS.inference_dir}/, then: "
        "env -u NOTION_TOKEN -u NOTION_API_KEY -u HUBSPOT_TOKEN -u CRM_TOKEN "
        "curl -sS -m 900 "
        "${OLLAMA_HOST:-http://127.0.0.1:11434}/api/generate -H 'Content-Type: application/json' "
        "-d @REQ -o OUT.json ; copy the OUT files back."
    )
    manifest.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def apply_results(run_id: str, lane: str, model: str, items_path: Path, result_path: Path) -> int:
    src = load_json(items_path, [])
    if not isinstance(src, list):
        print(f"bad items file: {items_path}", file=sys.stderr)
        return 2
    raw = load_json(result_path, {})
    text = raw.get("response") if isinstance(raw, dict) else None
    if text is None and isinstance(raw, (list, dict)):
        parsed, why = raw if isinstance(raw, list) else (raw, "ok")
        if isinstance(raw, dict) and "response" not in raw and "id" in raw:
            parsed, why = raw, "ok"
        elif isinstance(raw, dict) and "response" not in raw:
            parsed, why = parse_json_payload(json.dumps(raw))
        result = {
            "ok": True,
            "items": parsed if isinstance(parsed, list) else ([parsed] if isinstance(parsed, dict) else []),
            "wall_s": "",
            "eval_count": raw.get("eval_count") if isinstance(raw, dict) else "",
            "eval_duration_ns": raw.get("eval_duration") if isinstance(raw, dict) else "",
            "total_duration_ns": raw.get("total_duration") if isinstance(raw, dict) else "",
            "tok_s": "",
        }
        if result["eval_count"] and result["eval_duration_ns"]:
            result["tok_s"] = f"{result['eval_count'] / (result['eval_duration_ns'] / 1e9):.2f}"
        if not result["items"]:
            result = {"ok": False, "skip_reason": why if isinstance(why, str) else "json_error"}
    else:
        parsed, why = parse_json_payload(text or "")
        eval_count = raw.get("eval_count") or 0 if isinstance(raw, dict) else 0
        eval_ns = raw.get("eval_duration") or 0 if isinstance(raw, dict) else 0
        tok_s = f"{eval_count / (eval_ns / 1e9):.2f}" if eval_count and eval_ns else ""
        if parsed is None:
            result = {
                "ok": False,
                "skip_reason": why,
                "eval_count": eval_count,
                "eval_duration_ns": eval_ns,
                "total_duration_ns": raw.get("total_duration") if isinstance(raw, dict) else "",
                "tok_s": tok_s,
            }
        else:
            if isinstance(parsed, dict) and "id" in parsed:
                parsed = [parsed]
            if isinstance(parsed, dict):
                for k in ("results", "emails", "drafts", "items"):
                    if isinstance(parsed.get(k), list):
                        parsed = parsed[k]
                        break
            result = {
                "ok": isinstance(parsed, list),
                "items": parsed if isinstance(parsed, list) else [],
                "skip_reason": "" if isinstance(parsed, list) else "json_error:not_array",
                "eval_count": eval_count,
                "eval_duration_ns": eval_ns,
                "total_duration_ns": raw.get("total_duration") if isinstance(raw, dict) else "",
                "tok_s": tok_s,
                "wall_s": "",
            }
    rows = (lane_a_rows if lane.upper() == "A" else lane_b_rows)(run_id, model, src, result)
    append_rows(rows)
    print(f"wrote {len(rows)} {lane} rows for {run_id}")
    return 0


def report() -> int:
    if not PATHS.csv.exists():
        print("no shadow CSV yet:", PATHS.csv)
        return 0
    with PATHS.csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    a = [r for r in rows if r.get("lane") == "A" and r.get("status") == "ok"]
    skipped = [r for r in rows if r.get("status") == "gemma_skipped"]
    invalid = [r for r in rows if r.get("status") == "invalid_json"]
    base_pos = [
        r for r in a
        if (r.get("baseline_urgency") or "").lower() == "urgent"
        or (r.get("baseline_needs_human") or "").lower() in ("true", "1", "yes")
    ]
    caught = [r for r in base_pos if (r.get("agree_urgent_or_needs_human") or "").lower() == "true"]
    missed = [r for r in a if (r.get("missed_urgent") or "").lower() == "true"]
    recall = (len(caught) / len(base_pos)) if base_pos else None
    print(f"rows={len(rows)} laneA_ok={len(a)} skipped={len(skipped)} invalid_json={len(invalid)}")
    print(
        f"laneA baseline_positives={len(base_pos)} caught={len(caught)} "
        f"recall={('n/a' if recall is None else f'{recall:.1%}')} missed_urgent={len(missed)}"
    )
    print("target: recall >= 90% on urgent/needs_human, 0 missed urgent")
    if recall is not None:
        print("PASS" if recall >= 0.9 and len(missed) == 0 else "NOT YET")
    b = [r for r in rows if r.get("lane") == "B" and r.get("status") == "ok" and r.get("baseline_pass_first_gate")]
    if b:
        agree = [r for r in b if (r.get("agree_urgent_or_needs_human") or "").lower() == "true"]
        print(f"laneB baseline_compared={len(b)} agree={len(agree)} rate={len(agree)/len(b):.1%}")
    return 0


def load_frozen_samples() -> tuple[list[dict], list[dict]]:
    data = load_json(PATHS.samples, {})
    emails, drafts = data.get("emails") or [], data.get("drafts") or []
    if not emails and not drafts:
        sys.exit(f"ERROR: no EXAMPLE DATA in {PATHS.samples}")
    return emails, drafts


def parse_end(s: str | None):
    if not s:
        return None
    # YYYY-MM-DD or YYYY-MM-DD HH:MM:SS
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.datetime.strptime(s, fmt)
            if fmt == "%Y-%m-%d":
                dt = dt.replace(hour=23, minute=59, second=59)
            return dt.replace(tzinfo=TZ)
        except ValueError:
            continue
    sys.exit("ERROR: --end must be YYYY-MM-DD or YYYY-MM-DD HH:MM:SS")


def main() -> int:
    global PATHS
    default_model = os.environ.get("OLLAMA_MODEL", "gemma4:e2b")
    default_work = os.environ.get("TRIAGE_WORK_DIR", "work")
    default_csv = os.environ.get("TRIAGE_CSV", "")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=default_model)
    ap.add_argument("--ollama-host", default=None, help="Override <OLLAMA_HOST>")
    ap.add_argument("--work-dir", default=default_work, help="Directory for request JSON and manifests")
    ap.add_argument("--csv", default=default_csv, help="Shadow CSV path")
    ap.add_argument("--samples-file", default=None, help="EXAMPLE DATA JSON for --samples")
    ap.add_argument("--inbox-dir", default=None, help="Directory of inbox JSON exports")
    ap.add_argument("--drafts-dir", default=None, help="Directory of draft JSON exports")
    ap.add_argument("--slop-check", default=None, help="Optional local style-check script")
    ap.add_argument("--inference-dir", default=None, help="Placeholder dest dir on the inference machine")
    ap.add_argument("--write-pending", action="store_true", help="Write request JSON; do not call Ollama")
    ap.add_argument("--dry-run", action="store_true", help="Skip the Ollama HTTP call (implies --write-pending)")
    ap.add_argument("--apply-results", nargs=4, metavar=("RUN_ID", "LANE", "ITEMS_JSON", "RESULT_JSON"))
    ap.add_argument("--apply-model", default=None, help="model name for --apply-results")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--samples", action="store_true", help="use bundled EXAMPLE DATA instead of today's exports")
    ap.add_argument("--end", default=os.environ.get("TRIAGE_END", ""), help="Optional auto-stop time ET")
    ap.add_argument("--force-after-end", action="store_true", help="ignore --end (manual only)")
    args = ap.parse_args()
    PATHS = Paths(args)

    if args.report:
        return report()

    t = now()
    end = parse_end(args.end or None)
    if end and t > end and not args.force_after_end:
        ensure_csv()
        append_rows([blank_row(
            ts_et=ts_s(t), run_id="auto_stop", lane="", item_id="", model="",
            status="auto_stopped", skip_reason=f"end date {args.end} passed",
        )])
        print(f"auto-stopped after {args.end}")
        return 0

    if args.apply_results:
        run_id, lane, items_p, result_p = args.apply_results
        model = args.apply_model or args.model
        return apply_results(run_id, lane, model, Path(items_p), Path(result_p))

    run_id = "shadow_" + t.strftime("%Y-%m-%d_%H%M")
    if args.samples or args.dry_run:
        if args.samples or args.dry_run and not (PATHS.inbox.exists() or PATHS.drafts.exists()):
            # dry-run with no export dirs uses EXAMPLE DATA
            if args.samples or not (collect_lane_a() or collect_lane_b()):
                lane_a, lane_b = load_frozen_samples()
                run_id = "samples_" + t.strftime("%Y-%m-%d_%H%M")
            else:
                lane_a, lane_b = collect_lane_a(), collect_lane_b()
        else:
            lane_a, lane_b = load_frozen_samples()
            run_id = "samples_" + t.strftime("%Y-%m-%d_%H%M")
    else:
        lane_a, lane_b = collect_lane_a(), collect_lane_b()

    if not lane_a and not lane_b:
        append_rows([blank_row(
            ts_et=ts_s(t), run_id=run_id, lane="", item_id="", model=args.model,
            status="no_items", skip_reason="no inbox or draft exports found for the lookback window",
        )])
        print("no items; logged no_items")
        return 0

    manifest = write_pending(lane_a, lane_b, args.model, run_id)
    print(json.dumps(manifest, indent=2))

    if args.write_pending or args.dry_run:
        print("pending written; not calling Ollama")
        return 0

    ok, reason, names = ping_ollama()
    if not ok:
        result = {"ok": False, "skip_reason": f"gemma_skipped ping failed: {reason}"}
        rows = []
        if lane_a:
            rows += lane_a_rows(run_id, args.model, lane_a, result)
        if lane_b:
            rows += lane_b_rows(run_id, args.model, lane_b, result)
        append_rows(rows)
        print(f"gemma_skipped: {reason}; logged {len(rows)} rows")
        return 0

    rows = []
    if lane_a:
        res = call_ollama(args.model, format_lane_a_block(lane_a), len(lane_a))
        rows += lane_a_rows(run_id, args.model, lane_a, res)
        (PATHS.work / f"{run_id}_laneA_raw.json").write_text(
            json.dumps(res.get("raw") or {"skip_reason": res.get("skip_reason")}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if lane_b:
        res = call_ollama(args.model, format_lane_b_block(lane_b), len(lane_b))
        rows += lane_b_rows(run_id, args.model, lane_b, res)
        (PATHS.work / f"{run_id}_laneB_raw.json").write_text(
            json.dumps(res.get("raw") or {"skip_reason": res.get("skip_reason")}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    append_rows(rows)
    print(f"logged {len(rows)} rows to {PATHS.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
