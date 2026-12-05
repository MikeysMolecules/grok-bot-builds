# 5-sample test file: Python and JS side by side

Acceptance check: Python is `tests/run_py.py` (runs the unmodified `slop_check.py`). JS is `slop_check.js`.
Full table with 30 curated and 600 random inputs: [SCORE_COMPARISON.md](SCORE_COMPARISON.md).

| sample | Python | JS (node) | JS (Chrome) | same? |
|---|:---:|:---:|:---:|:---:|
| 01_clean_plain | PASS | PASS | PASS | yes |
| 03_repo_selftest_bad | FAIL | FAIL | FAIL | yes |
| 06_unicode_mix | FAIL | FAIL | FAIL | yes |
| 10_paragraph_cluster | FAIL | FAIL | FAIL | yes |
| 13_crlf | FAIL | FAIL | FAIL | yes |

## 01_clean_plain

Input (shown with escapes so line endings and symbols are visible):

```
Hi Sam,

I saw the dog treats on your menu. Tell me which one you would want as a soft chew and I will quote it.

We make them in small batches and keep the ingredient list short.

Want that quote?
```

RESULT: PASS (0 fail, 0 flag)

Flagged rows (Python = JS): 0

- (none)

## 03_repo_selftest_bad

Input (shown with escapes so line endings and symbols are visible):

```
Here's the thing. In today's fast-paced world, we leverage a seamless, robust, and transformative platform in order to unlock actionable insights.

It's not just a tool, it's a game-changer, highlighting our commitment to excellence.

Certainly! I hope this helps. Experts say studies show the future looks bright.

Simple. Fast. Done.

Thoughts?
```

RESULT: FAIL (0 clean rows, 20 fail, 1 flag)

Flagged rows (Python = JS): 21

- `FAIL V1  text: banned word 'fast-paced'`
- `FAIL V1  text: banned word 'leverage'`
- `FAIL V1  text: banned word 'seamless'`
- `FAIL V1  text: banned word 'robust'`
- `FAIL V1  text: banned word 'transformative'`
- `FAIL V1  text: banned word 'unlock'`
- `FAIL V1  text: banned word 'game-changer'`
- `FAIL V2  text: banned compound 'actionable insights'`
- `FAIL P1  text: chatbot: 'I hope this helps'`
- `FAIL P1  text: chatbot: 'Certainly!'`
- `FAIL P3  text: filler: 'in order to'`
- `FAIL P3  text: filler: 'in today's world'`
- `FAIL P6  text: vague: 'experts say'`
- `FAIL P6  text: vague: 'studies show'`
- `FAIL P7  text: upbeat: 'the future looks bright'`
- `FAIL O1  text: stock opener 'Here's the thing'`
- `FAIL C1  text: stock closer 'Thoughts?'`
- `FAIL S1  text: negative parallelism (not X, it's Y)`
- `FAIL S2  text: -ing tail ', highlighting our commitment to excelle'`
- `FAIL S3  text: staccato triad fragments (X. Y. Z.)`
- `FLAG S4  text: possible forced triad 'seamless, robust, and transformative'`

## 06_unicode_mix

Input (shown with escapes so line endings and symbols are visible):

```
Café owners in Zürich say the menu is robusté. 日本語のテキスト and русский текст here.

🚀 Launch day
“Curly” quotes and it’s fine. Naïve résumé façade.
```

RESULT: FAIL (0 clean rows, 2 fail, 0 flag)

Flagged rows (Python = JS): 2

- `FAIL T1  text: curly quotes`
- `FAIL T3  text: decorative emoji at a line start`

## 10_paragraph_cluster

Input (shown with escapes so line endings and symbols are visible):

```
This is a robust, seamless and innovative offer.

This one is robust only.

Another paragraph with delve, tapestry, pivotal and a deep dive.
```

RESULT: FAIL (0 clean rows, 8 fail, 0 flag)

Flagged rows (Python = JS): 8

- `FAIL V1  text: banned word 'robust'`
- `FAIL V1  text: banned word 'seamless'`
- `FAIL V1  text: banned word 'innovative'`
- `FAIL V1  text: banned word 'robust'`
- `FAIL V1  text: banned word 'delve'`
- `FAIL V1  text: banned word 'tapestry'`
- `FAIL V1  text: banned word 'pivotal'`
- `FAIL V2  text: banned compound 'deep dive'`

## 13_crlf

Input (shown with escapes so line endings and symbols are visible):

```
Hi Pat,\r\n\r\nWe leverage a robust platform.\r\n\r\nIt is robust, seamless and pivotal.\r\nThoughts?\r\n
```

RESULT: FAIL (0 clean rows, 6 fail, 0 flag)

Flagged rows (Python = JS): 6

- `FAIL V1  text: banned word 'leverage'`
- `FAIL V1  text: banned word 'robust'`
- `FAIL V1  text: banned word 'robust'`
- `FAIL V1  text: banned word 'seamless'`
- `FAIL V1  text: banned word 'pivotal'`
- `FAIL C1  text: stock closer 'Thoughts?'`
