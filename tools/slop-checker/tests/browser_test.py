#!/usr/bin/env python3
"""Headless Chrome test for the slop checker. Needs a local server on 127.0.0.1:8741 serving web_artist/.
1) Runs every input in inputs.json through the page's own SlopCheck in Chrome -> chrome_out.json.
2) Types the sample into the real UI, clicks Check text, saves the visible result text and screenshots."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parent.parent  # web_artist
BASE = "http://127.0.0.1:8741/slop_checker/index.html"
inputs = json.loads((here / "inputs.json").read_text())
payload = []
for it in inputs:
    text = (here / it["path"]).read_bytes().decode("utf-8") if "path" in it else it["text"]
    payload.append({"id": it["id"], "text": text})
shots = root / "screenshots"; ev = root / "evidence" / "slop_checker"
external = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith("http://127.0.0.1:8741/") else None)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(BASE, wait_until="load")
    res = page.evaluate("""(items) => { const o = {}; for (const it of items) o[it.id] = window.SlopCheck.check(it.text); return o; }""", payload)
    (here / "chrome_out.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    ua = page.evaluate("navigator.userAgent")

    # UI run with the repo's selftest "bad" sample
    page.click("#sample")
    page.wait_for_timeout(900)
    result_text = page.inner_text("#result")
    (ev / "ui_result_sample_text.txt").write_text(result_text)
    page.screenshot(path=str(shots / "slop_1440_after_check.png"), full_page=True)
    # clean text run
    page.fill("#text", "Hi Sam,\n\nI saw the dog treats on your menu. Tell me which one you would want as a soft chew and I will quote it.")
    page.click("#check"); page.wait_for_timeout(900)
    (ev / "ui_result_clean_text.txt").write_text(page.inner_text("#result"))
    # empty
    page.fill("#text", ""); page.click("#check"); page.wait_for_timeout(200)
    (ev / "ui_result_empty_text.txt").write_text(page.inner_text("#result"))
    # initial state screenshots
    for (w, h, name, full) in [(1440, 900, "slop_1440_initial", True), (390, 844, "slop_390_initial", True), (1280, 800, "slop_1280x800_hero", False)]:
        c2 = br.new_context(viewport={"width": w, "height": h}); p2 = c2.new_page(); p2.goto(BASE, wait_until="load"); p2.wait_for_timeout(300)
        p2.screenshot(path=str(shots / f"{name}.png"), full_page=full)
        if w == 390:
            p2.click("#sample"); p2.wait_for_timeout(900)
            p2.screenshot(path=str(shots / "slop_390_after_check.png"), full_page=True)
        c2.close()
    (ev / "browser_run.json").write_text(json.dumps({"chrome": ua, "console_errors": errors, "non_local_requests": external}, indent=1))
    br.close()
print("ua", ua); print("errors", errors); print("non-local requests", external)
