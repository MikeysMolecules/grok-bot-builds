# Tools

Small $0 scripts the bots in this repo actually run. Each one is a gate or a placement tool, not a product demo.

| Tool | What it does |
|---|---|
| [slop_check](slop_check/slop_check.py) | Mechanical writing check used by the humanizer-check skill. Flags AI slop vocabulary and sentence patterns. Optional `--approved-lines FILE` strips required footer or signature lines before scanning. Run `python3 slop_check.py selftest` to confirm the fixtures. |
| [qa_gate](qa_gate/qa_gate.py) | Local QA gate an art bot must pass before saying done. Checks assets against a requirements file, expected and banned text, and a motion floor. Needs Tesseract for OCR. |
| [site_render_gate](site_render_gate/site_render_gate.py) | Local render gate for a page *copy*. Loads the copy in headless Chrome at four widths, moves a real pointer, and fails on overflow, missing focus rings, forms that say thanks without sending, and a glow that does not track the pointer. Accepts only a file path or a localhost URL. Pass `--address` and `--wrong-address-regex` for a site's real address checks. Fixtures use a fake address. |
| [logo_on_product](logo_on_product/logo_on_product.py) | Places a real logo master onto a product photo so it looks printed, using measured geometry and a print model, never an AI redraw. See [HOWTO.md](logo_on_product/HOWTO.md). |
| [slop-checker](slop-checker/index.html) | Static page that runs the same writing check as slop_check.py in the browser. No server, no network calls, nothing stored. |
| [imac-local-ai-kit](imac-local-ai-kit/README.md) | Scores leads and sorts inbox snippets with a local model on a Late 2015 iMac, through Ollama. Nothing leaves that machine, and nothing sends, posts or spends. |
| [site-checkup](site-checkup/) | Free page that checks a web address and runs Google's PageSpeed Insights accessibility scan in the browser, with a link out to PageSpeed if the scan cannot run. |

None of these scripts send, post or spend. They exit non-zero on FAIL.
