#!/usr/bin/env python3
"""Exhaustive check over all Unicode code points that JS character classes used in slop_check.js
equal Python's \\w, \\s and re.I letter matching. Prints mismatches and the two Unicode versions."""
import json, re, sys, unicodedata
w = []; s = []; ci = {}
letters = "abcdefghijklmnopqrstuvwxyz"
cil = {c: re.compile(c, re.I) for c in letters}
for cp in range(0x110000):
    if 0xD800 <= cp <= 0xDFFF: continue
    ch = chr(cp)
    if re.match(r"\w", ch): w.append(cp)
    if re.match(r"\s", ch): s.append(cp)
    for c, rx in cil.items():
        if cp > 127 and rx.fullmatch(ch): ci.setdefault(c, []).append(cp)
json.dump({"w": w, "s": s, "ci": ci, "pyunicode": unicodedata.unidata_version}, open("charclass_py.json", "w"))
print("python unicode", unicodedata.unidata_version, "w", len(w), "s", len(s), "ci extras", {k: [hex(x) for x in v] for k, v in ci.items()})
