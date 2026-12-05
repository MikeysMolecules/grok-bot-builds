# Slop checker (static page)

Paste text and see the same output as `slop_check.py`: the overall PASS or FAIL, the counts, and every FAIL and FLAG line. Runs in the browser. No server, no network calls, nothing stored, no third-party scripts.

- Open `index.html` in a browser, or serve this folder (`python3 -m http.server`).
- `slop_check.js` is the port of `tools/slop_check/slop_check.py`. Empty input, or input with no hits, prints `RESULT: PASS (0 fail, 0 flag)`. Any other result prints each line, then `RESULT: PASS` or `RESULT: FAIL` with the clean / fail / flag counts. FLAG lines do not fail the run.
- `tests/`: Python reference runner, node runner, comparison table (`SCORE_COMPARISON.md`), the 5-sample file (`TEST_FILE_5_samples.md`), and the browser test.
- Fonts: Barlow and Barlow Condensed (SIL Open Font License, `fonts/OFL.txt`), served from this folder. Logo: the real ISU lockup for light backgrounds, not redrawn.

Re-run the proof from this folder: `python3 tests/make_inputs.py && python3 tests/run_py.py tests/inputs.json tests/py_out.json && node tests/run_js.js tests/inputs.json tests/js_out.json && python3 tests/compare.py`
