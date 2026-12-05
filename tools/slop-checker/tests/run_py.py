#!/usr/bin/env python3
"""Reference runner: uses the unmodified slop_check.py scan() and formats the result
the same way main()/flush() do. Used to prove ../slop_check.js matches.

Usage: python3 run_py.py INPUT_LIST.json OUTPUT.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slop_check as sc  # noqa: E402  (the unmodified repo copy)


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def report(text: str) -> dict:
    sc.results.clear()
    sc.scan(text, "text")
    rows = [[lvl, rid, msg] for (lvl, rid, _scope, msg) in sc.results]
    fails = sum(1 for r in rows if r[0] == "FAIL")
    flags = sum(1 for r in rows if r[0] == "FLAG")
    n = len(rows)
    result = "FAIL" if fails else "PASS"
    if n == 0:
        result_line = "RESULT: PASS (0 fail, 0 flag)"
    else:
        result_line = f"RESULT: {result} ({n - fails - flags} clean rows, {fails} fail, {flags} flag)"
    lines = [f"{lvl:4} {rid:3} text: {msg}" for (lvl, rid, msg) in rows]
    return {"result": result, "resultLine": result_line, "fails": fails, "flags": flags, "rows": rows, "lines": lines}


def main() -> int:
    items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    base = Path(sys.argv[1]).resolve().parent
    out = {}
    for it in items:
        if "path" in it:
            text = (base / it["path"]).read_text(errors="replace")
        else:
            text = normalize_newlines(it["text"])
        out[it["id"]] = report(text)
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
