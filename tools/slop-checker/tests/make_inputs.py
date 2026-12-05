#!/usr/bin/env python3
"""Writes samples/*.txt (curated) plus inputs.json (curated files + 600 seeded random texts)."""
import json
import random
from pathlib import Path

here = Path(__file__).resolve().parent
S = {}
S["01_clean_plain"] = "Hi Sam,\n\nI saw the dog treats on your menu. Tell me which one you would want as a soft chew and I will quote it.\n\nWe make them in small batches and keep the ingredient list short.\n\nWant that quote?\n"
S["02_repo_selftest_good"] = S["01_clean_plain"]
S["03_repo_selftest_bad"] = "Here's the thing. In today's fast-paced world, we leverage a seamless, robust, and transformative platform in order to unlock actionable insights.\n\nIt's not just a tool, it's a game-changer, highlighting our commitment to excellence.\n\nCertainly! I hope this helps. Experts say studies show the future looks bright.\n\nSimple. Fast. Done.\n\nThoughts?\n"
S["04_empty"] = ""
S["05_whitespace_only"] = "   \n\n\t \n"
S["06_unicode_mix"] = "Café owners in Zürich say the menu is robust\u00e9. 日本語のテキスト and русский текст here.\n\n\U0001F680 Launch day\n\u201cCurly\u201d quotes and it\u2019s fine. Naïve résumé façade.\n"
S["07_punctuation_heavy"] = "!!!??? ... ;;; ::: --- *** ### ((())) [[[]]] {{{}}} \"\"\" ''' ``` ~~~ ^^^ $$$ %%% &&& @@@ !!! \\ / | <> =+ \n#a #b #c #d\n"
S["08_long"] = ("We leverage a robust system to help you. It is simple, direct, and honest. " * 400) + "\n\n" + ("Plain sentence about dogs and chews. " * 600)
S["09_vocab_repeat"] = "leverage leverage leverage leverage leverage. Leverage again. robust robust robust.\n"
S["10_paragraph_cluster"] = "This is a robust, seamless and innovative offer.\n\nThis one is robust only.\n\nAnother paragraph with delve, tapestry, pivotal and a deep dive.\n"
S["11_two_triads"] = "We sell cats, dogs, and birds. You can buy red, green, and blue.\n"
S["12_hashtags_bangs"] = "Great day #one #two #three #four! Wow! Really! Yes!\n"
S["13_crlf"] = "Hi Pat,\r\n\r\nWe leverage a robust platform.\r\n\r\nIt is robust, seamless and pivotal.\r\nThoughts?\r\n"
S["14_word_boundary_unicode"] = "robusté résrobust leverage_x robust1 robust-ish ¡robust! \u00e9robust robust\u00e9 keen\u0301 whilst\u200bkeen\n"
S["15_case_folding"] = "KEEN \u212aeen \u017feamless SEAMLESS Delve DELVE tapestry\n"
S["16_bold_header_and_emoji"] = "- **Speed:** fast\n* **Cost:** low\n\U0001F680 We launched\n  \u2728 sparkle line\n"
S["17_signpost"] = "First, we plan. Then we build and test. Second, we ship. Finally, we measure.\nKey takeaway: ship it. TL;DR: ship it.\n"
S["18_happy_to_help_edges"] = "We'd be very happy to help. So happy to help. Happy to help.\nI'd be happy to explain. I\u2019d be happy to explain.\n"
S["19_url_stripping"] = "See https://example.com/robust-seamless-leverage for more. http://x.y/delve and HTTPS://UPPER.example/keen\n"
S["20_greeting_strip"] = "Hi robust,\nleverage this.\nHi   Sam,   \n\nHello Sam, delve in.\n"
S["21_non_bmp_emoji_line"] = "\U0001F600 smile\n\U0001F9E0 brain\n\u2705 check\n\U0001F300 swirl\n"
S["22_unicode_line_separators"] = "Line one\u2028Thoughts?\u2029Next robust\u0085line\x0b\x0cThoughts?\n\n\u2003\n\nAfter gap delve delve delve\n"
S["23_negative_parallelism"] = "It's not just a tool, it's a platform. This isn't about price but value. Not just fast but slow.\n"
S["24_ing_tail_astral"] = "We shipped it, highlighting \U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680\U0001F680 and more words that run well past forty characters in total.\nAlso, ensuring quality.\n"
S["25_turkish_dotted_I"] = "\u0130NNOVATIVE Innovative \u0131nnovative ROBUST\n"
S["26_openers_closers"] = "Picture this: you wake up. Ever wondered why? Imagine a world without email.\nSo, you want to grow?\nWhat do you think?\n"
S["27_sentence_adverbs"] = "It works. Furthermore, it is cheap! Moreover it lasts.\nIndeed. Truly great. Essentially done. Simply put, yes.\nnotably, importantly, ultimately\n"
S["28_filler_and_hedge"] = "In order to win, it is important to note that we could potentially help. When it comes to dogs, whether you're big or small, we've got you covered.\n"
S["29_promo_inflation"] = "This marks a turning point and plays a vital role. It stands as a beacon. Nestled in the heart of town, a must-see.\n"
S["30_plain_isu_copy"] = "Enter your web address and get the top accessibility issues in plain words. Fix the ones that cost you customers.\n"
for k, v in S.items():
    (here / "samples" / (k + ".txt")).write_bytes(v.encode("utf-8"))

rng = random.Random(20261204)
frags = [
    "robust", "leverage", "delve", "seamless", "keen", "Here's the thing.", "Thoughts?", "in order to",
    "It's not just fast, it's cheap", "cats, dogs, and birds", "red, green, and blue", "Simple. Fast. Done.",
    "Furthermore,", "Moreover", "#tag", "!", "Certainly!", "highlighting the point.", ", ensuring it works.",
    "First, a. Second, b. Finally,", "happy to help", "very happy to help", "stands as a", "serves as",
    "https://a.b/robust", "Hi Ann,", "- **Note:** x", "\U0001F680 go", "café", "naïve", "日本", "robusté",
    "\u201cquote\u201d", "it\u2019s", "deep dive", "a testament to", "whether you're big or small",
    "Key takeaway:", "TL;DR:", "Picture this", "the future looks bright", "stay tuned", "plain words",
    "dog", "chew", "2005 South Riverside Drive", "KEEN", "\u212aeen", "\u0130NNOVATIVE", "keen\u0301",
    "line\u2028break", "\u0085", "\t", "  ", "...", "?!", "(robust)", "_robust_", "robust_", "9robust",
]
seps = [" ", " ", " ", "\n", "\n\n", ". ", ", ", " \n \n ", "\n\n\n"]
fuzz = []
for i in range(600):
    n = rng.randint(1, 40)
    parts = []
    for _ in range(n):
        parts.append(rng.choice(frags))
        parts.append(rng.choice(seps))
    fuzz.append({"id": f"fuzz_{i:03d}", "text": "".join(parts)})
items = [{"id": k, "path": f"samples/{k}.txt"} for k in S] + fuzz
(here / "inputs.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
print(len(S), "curated", len(fuzz), "fuzz")
