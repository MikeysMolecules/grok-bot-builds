# Python vs JS comparison

Python = tests/run_py.py (unmodified slop_check.py scan + the same RESULT line as main()/flush()). JS = ../slop_check.js run in node and in headless Google Chrome.
Compared: overall PASS or FAIL, the exact RESULT line, fail/flag counts, every row (level, rule id, message) in order, and the formatted FAIL/FLAG lines.

Inputs: 630 (30 curated files + 600 seeded random texts).
Rows compared exactly: 7769.
Mismatches: **0**

## Curated inputs

| input | chars | Python | JS (node) | JS (Chrome) | fail rows | flag rows | identical |
|---|---:|:---:|:---:|---|---:|---:|:---:|
| 01_clean_plain | 198 | PASS | PASS | PASS | 0 | 0 | yes |
| 02_repo_selftest_good | 198 | PASS | PASS | PASS | 0 | 0 | yes |
| 03_repo_selftest_bad | 347 | FAIL | FAIL | FAIL | 20 | 1 | yes |
| 04_empty | 0 | PASS | PASS | PASS | 0 | 0 | yes |
| 05_whitespace_only | 8 | PASS | PASS | PASS | 0 | 0 | yes |
| 06_unicode_mix | 145 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 07_punctuation_heavy | 117 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 08_long | 52202 | FAIL | FAIL | FAIL | 801 | 0 | yes |
| 09_vocab_repeat | 84 | FAIL | FAIL | FAIL | 9 | 0 | yes |
| 10_paragraph_cluster | 141 | FAIL | FAIL | FAIL | 8 | 0 | yes |
| 11_two_triads | 65 | FAIL | FAIL | FAIL | 1 | 0 | yes |
| 12_hashtags_bangs | 52 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 13_crlf | 93 | FAIL | FAIL | FAIL | 6 | 0 | yes |
| 14_word_boundary_unicode | 91 | FAIL | FAIL | FAIL | 5 | 0 | yes |
| 15_case_folding | 49 | FAIL | FAIL | FAIL | 7 | 0 | yes |
| 16_bold_header_and_emoji | 65 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 17_signpost | 117 | FAIL | FAIL | FAIL | 3 | 0 | yes |
| 18_happy_to_help_edges | 111 | FAIL | FAIL | FAIL | 3 | 0 | yes |
| 19_url_stripping | 107 | FAIL | FAIL | FAIL | 1 | 0 | yes |
| 20_greeting_strip | 61 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 21_non_bmp_emoji_line | 32 | FAIL | FAIL | FAIL | 1 | 0 | yes |
| 22_unicode_line_separators | 79 | FAIL | FAIL | FAIL | 5 | 0 | yes |
| 23_negative_parallelism | 97 | FAIL | FAIL | FAIL | 1 | 0 | yes |
| 24_ing_tail_astral | 126 | FAIL | FAIL | FAIL | 2 | 0 | yes |
| 25_turkish_dotted_I | 40 | FAIL | FAIL | FAIL | 4 | 0 | yes |
| 26_openers_closers | 118 | FAIL | FAIL | FAIL | 5 | 0 | yes |
| 27_sentence_adverbs | 144 | FAIL | FAIL | FAIL | 7 | 0 | yes |
| 28_filler_and_hedge | 148 | FAIL | FAIL | FAIL | 6 | 0 | yes |
| 29_promo_inflation | 116 | FAIL | FAIL | FAIL | 9 | 0 | yes |
| 30_plain_isu_copy | 114 | PASS | PASS | PASS | 0 | 0 | yes |

## Random texts

600 seeded texts (seed 20261204, see make_inputs.py): 600 of 600 with identical verdict, RESULT line, counts, and rows.

