#!/usr/bin/env python3
"""Compares py_out.json (Python) with js_out.json (node) and, if present, chrome_out.json (headless Chrome).
Compares the overall PASS/FAIL, the RESULT line, fail/flag counts, and every row (level, rule id, message) in order.
Writes SCORE_COMPARISON.md and parity_comparison.csv. Exit 1 on any mismatch."""
import csv, json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
py = json.loads((here / "py_out.json").read_text())
js = json.loads((here / "js_out.json").read_text())
ch_path = here / "chrome_out.json"
ch = json.loads(ch_path.read_text()) if ch_path.exists() else None
inputs = json.loads((here / "inputs.json").read_text())
curated = [i["id"] for i in inputs if "path" in i]
fuzz = [i["id"] for i in inputs if "text" in i]
def chars(i):
    it = next(x for x in inputs if x["id"] == i)
    t = (here / it["path"]).read_bytes().decode("utf-8") if "path" in it else it["text"]
    return len(t)
mism = [k for k in py if py[k] != js[k] or (ch is not None and py[k] != ch[k])]
ch_col = "JS (Chrome) | " if ch else ""
ch_sep = "---|" if ch else ""
lines = ["# Python vs JS comparison", "",
         "Python = tests/run_py.py (unmodified slop_check.py scan + the same RESULT line as main()/flush()). JS = ../slop_check.js run in node" +
         (" and in headless Google Chrome." if ch else "."),
         "Compared: overall PASS or FAIL, the exact RESULT line, fail/flag counts, every row (level, rule id, message) in order, and the formatted FAIL/FLAG lines.", "",
         f"Inputs: {len(py)} ({len(curated)} curated files + {len(fuzz)} seeded random texts).",
         f"Rows compared exactly: {sum(len(v['rows']) for v in py.values())}.",
         f"Mismatches: **{len(mism)}**" + (f" ({', '.join(mism[:10])})" if mism else ""), "",
         "## Curated inputs", "",
         "| input | chars | Python | JS (node) | " + ch_col + "fail rows | flag rows | identical |",
         "|---|---:|:---:|:---:|" + ch_sep + "---:|---:|:---:|"]
rows = []
for k in curated:
    same = py[k] == js[k] and (ch is None or py[k] == ch[k])
    extra = f"{ch[k]['result']} | " if ch else ""
    lines.append(f"| {k} | {chars(k)} | {py[k]['result']} | {js[k]['result']} | " + extra +
                 f"{py[k]['fails']} | {py[k]['flags']} | {'yes' if same else 'NO'} |")
for k in py:
    rows.append([k, chars(k), py[k]["result"], js[k]["result"], ch[k]["result"] if ch else "",
                 py[k]["fails"], py[k]["flags"], py[k]["resultLine"], "yes" if py[k] == js[k] else "NO"])
lines += ["", "## Random texts", "",
          f"{len(fuzz)} seeded texts (seed 20261204, see make_inputs.py): "
          f"{sum(1 for k in fuzz if py[k] == js[k])} of {len(fuzz)} with identical verdict, RESULT line, counts, and rows.", ""]
(here / "SCORE_COMPARISON.md").write_text("\n".join(lines) + "\n")
with open(here / "parity_comparison.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["input", "chars", "python", "js_node", "js_chrome", "fail_rows", "flag_rows", "result_line", "identical"]); w.writerows(rows)
print("\n".join(lines[:9]))

five = ["01_clean_plain", "03_repo_selftest_bad", "06_unicode_mix", "10_paragraph_cluster", "13_crlf"]
out = ["# 5-sample test file: Python and JS side by side", "",
       "Acceptance check: Python is `tests/run_py.py` (runs the unmodified `slop_check.py`). JS is `slop_check.js`.",
       "Full table with 30 curated and 600 random inputs: [SCORE_COMPARISON.md](SCORE_COMPARISON.md).", "",
       "| sample | Python | JS (node) | " + ("JS (Chrome) | " if ch else "") + "same? |",
       "|---|:---:|:---:|" + (":---:|" if ch else "") + ":---:|"]
for k in five:
    same = py[k] == js[k] and (ch is None or py[k] == ch[k])
    out.append(f"| {k} | {py[k]['result']} | {js[k]['result']} | " + (f"{ch[k]['result']} | " if ch else "") + f"{'yes' if same else 'NO'} |")
out.append("")
for k in five:
    it = next(x for x in inputs if x["id"] == k)
    txt = (here / it["path"]).read_bytes().decode("utf-8")
    out += [f"## {k}", "", "Input (shown with escapes so line endings and symbols are visible):", "", "```",
            txt.encode("unicode_escape").decode("ascii") if k == "13_crlf" else txt.rstrip("\n"), "```", "",
            py[k]["resultLine"], "",
            f"Flagged rows (Python = JS): {len(py[k]['rows'])}", ""]
    for line in py[k]["lines"]:
        out.append(f"- `{line}`")
    if not py[k]["lines"]:
        out.append("- (none)")
    out.append("")
(here / "TEST_FILE_5_samples.md").write_text("\n".join(out))

sys.exit(1 if mism else 0)
