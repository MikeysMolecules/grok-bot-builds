#!/usr/bin/env python3
"""Mechanical slop check for human-facing drafts.

Built Nov 2026 from a set of mechanical writing rules plus the word and phrase
lists in the humanizer-check skill. Read only. Never sends, edits, locks or
posts.

Dashes as punctuation are intentionally omitted: a separate reply check
enforces that rule. This script does not apply a different dash test.

Required, approved lines (footer, opt-out line, signature and similar) can be
listed in REQUIRED_LINES, or in a text file passed with --approved-lines FILE
(one line per entry). They are stripped before scanning so they cannot produce
a hit.

Usage:
  python3 slop_check.py FILE [FILE...]
  python3 slop_check.py selftest

Exit 1 if any FAIL (certain mechanical hits). FLAG is reported and does not
change the exit code. Exit 0 on PASS with no FAIL.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Required / approved lines: removed before any rule runs.
# ---------------------------------------------------------------------------
REQUIRED_LINES: list[str] = []

# ---------------------------------------------------------------------------
# Vocabulary [M]. Abstract-sense words (landscape, navigate, journey, realm)
# are [M→J] and are omitted here to keep false positives low.
# "proactive" and "meaningful" as filler are also omitted (judgment).
# ---------------------------------------------------------------------------
VOCAB_PATTERNS = [
    # Core list from humanizer-check (landscape/realm skipped; highlight verb
    # without -ing, which is covered by the -ing-tail rule).
    r"delve", r"tapestry", r"leverag(?:e|es|ed|ing)", r"multifaceted",
    r"nuanced", r"pivotal", r"robust", r"seamless(?:ly)?", r"testament",
    r"transformative", r"underscore(?:s|d)?", r"utilize(?:s|d|ing)?",
    r"whilst", r"keen", r"embark(?:s|ed|ing)?", r"comprehensive",
    r"intricate", r"commendable", r"meticulous", r"paramount",
    r"groundbreaking", r"innovative", r"cutting-edge", r"synergy",
    r"holistic", r"paradigm", r"ecosystem", r"additionally",
    r"crucial", r"enduring", r"enhance(?:s|d|ing)?", r"fostering",
    r"garner(?:s|ed|ing)?", r"highlight(?:s|ed)?", r"interplay",
    r"intricacies", r"showcase(?:s|d)?", r"vibrant", r"valuable",
    r"profound", r"renowned", r"breathtaking", r"nestled", r"stunning",
    # Additional mechanical patterns.
    r"elevate(?:s|d|ing)?", r"empower(?:s|ed|ing)?", r"unlock(?:s|ed|ing)?",
    r"unleash(?:es|ed|ing)?", r"harness(?:es|ed|ing)?", r"streamline(?:s|d|ing)?",
    r"supercharge(?:s|d|ing)?", r"game-chang(?:er|ing)", r"next-level",
    r"revolutionize(?:s|d|ing)?", r"reimagine(?:s|d|ing)?", r"bespoke",
    r"curated", r"effortless(?:ly)?", r"best-in-class", r"world-class",
    r"state-of-the-art", r"mission-critical", r"ever-evolving",
    r"ever-changing", r"fast-paced", r"myriad", r"plethora", r"beacon",
    r"cornerstone", r"bustling", r"captivating", r"resonate(?:s|d|ing)?",
    r"foster(?:s|ed)?", r"spearhead(?:s|ed|ing)?", r"facilitat(?:e|es|ed|ing)",
    r"impactful",
]
VOCAB_RE = re.compile(r"\b(?:" + "|".join(VOCAB_PATTERNS) + r")\b", re.I)

# Multi-word vocab / promo compounds (not safe as single tokens).
COMPOUND_PHRASES = [
    r"align with", r"actionable insights", r"deep dive", r"double down",
    r"move the needle", r"circle back", r"low-hanging fruit", r"value-add",
    r"thought leader", r"a testament to",
]
COMPOUND_RE = re.compile(r"\b(?:" + "|".join(COMPOUND_PHRASES) + r")\b", re.I)

# Sentence-initial adverb tells (mid-sentence "indeed"/"truly" is often fair).
SENTENCE_ADVERB_RE = re.compile(
    r"(?:^|[.!?]\s+)(?:Furthermore|Moreover|Notably|Importantly|Ultimately|Essentially|Indeed|Truly)\b",
    re.I | re.M,
)
SIMPLY_PUT_RE = re.compile(r"\bsimply put\b", re.I)

# ---------------------------------------------------------------------------
# Banned phrases [M]
# ---------------------------------------------------------------------------
# "happy to help" is only a hit as a standalone chatbot closer, not inside
# "we'd be very happy to help".
PHRASES = {
    "chatbot": [
        (r"\bI hope this helps\b", "I hope this helps"),
        (r"\bCertainly!", "Certainly!"),
        (r"\bAbsolutely!", "Absolutely!"),
        (r"\bOf course!", "Of course!"),
        (r"\bGreat question\b", "Great question"),
        (r"\bI['’]d be happy to\b", "I'd be happy to"),
        (r"\bLet me know if you have any questions\b", "Let me know if you have any questions"),
        (r"\bFeel free to reach out\b", "Feel free to reach out"),
        (r"\bDon['’]t hesitate to\b", "Don't hesitate to"),
        (r"\bAs an AI\b", "As an AI"),
        (r"\bI hope this email finds you well\b", "I hope this email finds you well"),
        (r"\bI wanted to reach out\b", "I wanted to reach out"),
        (r"\bJust following up\b", "Just following up"),
        (r"(?i)(?<!very )(?<!so )\bHappy to help\b", "Happy to help"),
    ],
    "cutoff": [
        (r"\bas of my last update\b", "as of my last update"),
        (r"\bas of my knowledge cutoff\b", "as of my knowledge cutoff"),
        (r"\bI don['’]t have real-time\b", "I don't have real-time"),
    ],
    "filler": [
        (r"\bin order to\b", "in order to"),
        (r"\bdue to the fact that\b", "due to the fact that"),
        (r"\bat this point in time\b", "at this point in time"),
        (r"\bit is important to note that\b", "it is important to note that"),
        (r"\bit['’]s worth noting that\b", "it's worth noting that"),
        (r"\bit goes without saying\b", "it goes without saying"),
        (r"\bneedless to say\b", "needless to say"),
        (r"\bin today['’]s(?: fast-paced)? world\b", "in today's world"),
        (r"\bin the digital age\b", "in the digital age"),
        (r"\bwhen it comes to\b", "when it comes to"),
        (r"\bat the end of the day\b", "at the end of the day"),
        (r"\bthe fact of the matter is\b", "the fact of the matter is"),
        (r"\bfirst and foremost\b", "first and foremost"),
        (r"\blast but not least\b", "last but not least"),
        (r"\bin conclusion\b", "in conclusion"),
        (r"\bto sum up\b", "to sum up"),
        (r"\ball in all\b", "all in all"),
    ],
    "promo": [
        (r"\bboasts\b", "boasts"),
        (r"\bin the heart of\b", "in the heart of"),
        (r"\bnestled in\b", "nestled in"),
        (r"\ba must-see\b", "a must-see"),
        (r"\blook no further\b", "look no further"),
        (r"\btake it to the next level\b", "take it to the next level"),
        (r"\bwhether you['’]re \w+ or \w+\b", "whether you're X or Y"),
        (r"\bwe['’]ve got you covered\b", "we've got you covered"),
        (r"\bthe perfect solution\b", "the perfect solution"),
    ],
    "inflation": [
        (r"\bpivotal moment\b", "pivotal moment"),
        (r"\bis a testament to\b", "is a testament to"),
        (r"\bmarks a turning point\b", "marks a turning point"),
        (r"\bplays a (?:vital|crucial) role\b", "plays a vital/crucial role"),
        (r"\bstands as a\b", "stands as a"),
        (r"\bserves as a reminder\b", "serves as a reminder"),
    ],
    "vague": [
        (r"\bexperts say\b", "experts say"),
        (r"\bstudies show\b", "studies show"),
        (r"\bresearch suggests\b", "research suggests"),
        (r"\bmany believe\b", "many believe"),
        (r"\bit is widely known\b", "it is widely known"),
    ],
    "upbeat": [
        (r"\bthe future looks bright\b", "the future looks bright"),
        (r"\bthe possibilities are endless\b", "the possibilities are endless"),
        (r"\bexciting times ahead\b", "exciting times ahead"),
        (r"\bhere['’]s to\b", "here's to"),
        (r"\bonward and upward\b", "onward and upward"),
        (r"\bstay tuned\b", "stay tuned"),
    ],
    "hedge": [
        (r"\bcould potentially\b", "could potentially"),
        (r"\bmay possibly\b", "may possibly"),
        (r"\bmight be able to\b", "might be able to"),
        (r"\bit seems that\b", "it seems that"),
        (r"\bgenerally speaking\b", "generally speaking"),
        (r"\bto some extent\b", "to some extent"),
        (r"\bin some ways\b", "in some ways"),
    ],
    "copula": [
        (r"\bserves as\b", "serves as"),
        (r"\bstands as\b", "stands as"),
        (r"\bacts as\b", "acts as"),
        (r"\bfunctions as\b", "functions as"),
    ],
    "false_range": [
        (r"\bfrom startups to enterprises\b", "from startups to enterprises"),
        (r"\bfrom beginners to (?:pros|experts|professionals)\b", "from beginners to pros"),
    ],
    "signpost": [
        (r"\bKey takeaway:", "Key takeaway:"),
        (r"\bTL;DR:", "TL;DR:"),
        (r"\bFirst,\s+.+\bSecond,\s+.+\bFinally,", "First... Second... Finally..."),
    ],
}

OPENERS = [
    (r"\bHere['’]s the thing\b", "Here's the thing"),
    (r"\bLet['’]s dive in\b", "Let's dive in"),
    (r"\bLet['’]s break it down\b", "Let's break it down"),
    (r"\bIn this post, we['’]ll\b", "In this post, we'll"),
    (r"\bEver wondered\b", "Ever wondered"),
    (r"\bPicture this\b", "Picture this"),
    (r"\bImagine a world\b", "Imagine a world"),
    (r"\bSo, you want to\b", "So, you want to"),
]

CLOSERS = [
    (r"\bThoughts\?\s*$", "Thoughts?"),
    (r"\bWhat do you think\?\s*$", "What do you think?"),
]

# Negative parallelism [M]
NEG_PAR_RE = re.compile(
    r"\b(?:it['’]s not just|this isn['’]t(?: just| about)?|isn['’]t (?:just|about)|not just)\b[^.!?]{0,80}\b(?:it['’]s|it is|but)\b",
    re.I,
)

# Fake-depth tails: only the listed verbs, to avoid "including" / "using".
ING_TAIL_RE = re.compile(
    r",\s+(?:highlighting|ensuring|showcasing|underscoring|making it)\b[^.]*\.",
    re.I,
)

# Staccato three-beat fragment: "Simple. Fast. Done."
STACCATO_RE = re.compile(
    r"\b[A-Z][A-Za-z]{1,12}\.\s+[A-Z][A-Za-z]{1,12}\.\s+[A-Z][A-Za-z]{1,12}\."
)

# Exactly three items, not a mid-list slice of a longer list (lookbehind).
# FLAG once; FAIL if it happens more than once in a piece.
TRIAD_RE = re.compile(
    r"(?<!, )(?<!,)\b[A-Za-z][A-Za-z'-]*, [A-Za-z][A-Za-z'-]*, and [A-Za-z][A-Za-z'-]*\b"
)

CURLY_RE = re.compile(r"[“”‘’]")
BOLD_HEADER_RE = re.compile(r"^\s*[-*]\s+\*\*[^*]+:\*\*", re.M)
EMOJI_LINE_RE = re.compile(
    r"^[\s]*[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U0001F600-\U0001F64F]",
    re.M,
)
HASHTAG_RE = re.compile(r"(?<!\w)#\w+")

results: list[tuple[str, str, str, str]] = []


def rec(level: str, rid: str, scope: str, msg: str) -> None:
    results.append((level, rid, scope, msg))


def strip_required(text: str) -> str:
    out = text
    for line in REQUIRED_LINES:
        out = out.replace(line, " ")
    out = re.sub(r"https?://\S+", "URL", out)
    # Greetings are not openers under these rules.
    out = re.sub(r"^Hi\s+\w+,\s*", "", out, flags=re.M)
    return out


def scan(text: str, scope: str) -> None:
    body = strip_required(text)

    for m in VOCAB_RE.finditer(body):
        rec("FAIL", "V1", scope, f"banned word '{m.group(0)}'")
    for m in COMPOUND_RE.finditer(body):
        rec("FAIL", "V2", scope, f"banned compound '{m.group(0)}'")
    for m in SENTENCE_ADVERB_RE.finditer(body):
        rec("FAIL", "V3", scope, f"sentence-initial adverb '{m.group(0).strip()}'")
    for m in SIMPLY_PUT_RE.finditer(body):
        rec("FAIL", "V3", scope, "banned phrase 'simply put'")

    for group, pairs in PHRASES.items():
        rid = {
            "chatbot": "P1", "cutoff": "P2", "filler": "P3", "promo": "P4",
            "inflation": "P5", "vague": "P6", "upbeat": "P7", "hedge": "P8",
            "copula": "P9", "false_range": "P10", "signpost": "P11",
        }[group]
        for pat, label in pairs:
            if re.search(pat, body, re.I):
                rec("FAIL", rid, scope, f"{group}: '{label}'")

    for pat, label in OPENERS:
        if re.search(pat, body, re.I):
            rec("FAIL", "O1", scope, f"stock opener '{label}'")
    for pat, label in CLOSERS:
        if re.search(pat, body, re.I | re.M):
            rec("FAIL", "C1", scope, f"stock closer '{label}'")

    if NEG_PAR_RE.search(body):
        rec("FAIL", "S1", scope, "negative parallelism (not X, it's Y)")
    for m in ING_TAIL_RE.finditer(body):
        rec("FAIL", "S2", scope, f"-ing tail '{m.group(0)[:40]}'")
    if STACCATO_RE.search(body):
        rec("FAIL", "S3", scope, "staccato triad fragments (X. Y. Z.)")

    triads = list(TRIAD_RE.finditer(body))
    if len(triads) == 1:
        rec("FLAG", "S4", scope, f"possible forced triad '{triads[0].group(0)}'")
    elif len(triads) > 1:
        rec("FAIL", "S4", scope, f"{len(triads)} forced triads, e.g. '{triads[0].group(0)}'")

    if CURLY_RE.search(body):
        rec("FAIL", "T1", scope, "curly quotes")
    if BOLD_HEADER_RE.search(body):
        rec("FAIL", "T2", scope, "bold-header bullet list")
    if EMOJI_LINE_RE.search(body):
        rec("FAIL", "T3", scope, "decorative emoji at a line start")
    tags = HASHTAG_RE.findall(body)
    if len(tags) > 2:
        rec("FAIL", "T4", scope, f"{len(tags)} hashtags (limit 2)")
    bangs = len(re.findall(r"!", body))
    if bangs > 1:
        rec("FAIL", "T5", scope, f"{bangs} exclamation marks (limit 1)")


def flush() -> int:
    fails = flags = 0
    for level, rid, scope, msg in results:
        print(f"{level:4} {rid:3} {scope}: {msg}")
        if level == "FAIL":
            fails += 1
        elif level == "FLAG":
            flags += 1
    n = len(results)
    print(f"RESULT: {'PASS' if not fails else 'FAIL'} ({n - fails - flags} clean rows, {fails} fail, {flags} flag)")
    return 1 if fails else 0


def selftest() -> int:
    good = """Hi Sam,

I saw the dog treats on your menu. Tell me which one you would want as a soft chew and I will quote it.

We make them in small batches and keep the ingredient list short.

Want that quote?
"""
    bad = """Here's the thing. In today's fast-paced world, we leverage a seamless, robust, and transformative platform in order to unlock actionable insights.

It's not just a tool, it's a game-changer, highlighting our commitment to excellence.

Certainly! I hope this helps. Experts say studies show the future looks bright.

Simple. Fast. Done.

Thoughts?
"""
    before = len(results)
    scan(good, "selftest/good")
    scan(bad, "selftest/bad")
    good_hits = [r for r in results[before:] if r[2].startswith("selftest/good") and r[0] == "FAIL"]
    bad_hits = [r for r in results[before:] if r[2] == "selftest/bad" and r[0] == "FAIL"]
    if good_hits:
        print("SELFTEST ISSUE: clean copy produced FAIL:", good_hits)
    elif len(bad_hits) < 5:
        print("SELFTEST ISSUE: seeded bad copy produced too few FAILs:", bad_hits)
    else:
        print("SELFTEST FIXTURES: clean sample had no FAIL; seeded bad copy failed as expected.")
    return flush()


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print(__doc__)
        return 0
    if sys.argv[1] == "selftest":
        return selftest()
    args = sys.argv[1:]
    if "--approved-lines" in args:
        i = args.index("--approved-lines")
        REQUIRED_LINES.extend(
            ln.strip() for ln in Path(args[i + 1]).read_text().splitlines() if ln.strip()
        )
        del args[i:i + 2]
    for a in args:
        p = Path(a)
        if not p.is_file():
            rec("FAIL", "X0", a, "file not found")
            continue
        scan(p.read_text(errors="replace"), str(p))
    if not results:
        print("RESULT: PASS (0 fail, 0 flag)")
        return 0
    return flush()


if __name__ == "__main__":
    sys.exit(main())
