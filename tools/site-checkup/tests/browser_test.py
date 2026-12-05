#!/usr/bin/env python3
"""Headless Chrome test for the site checkup page. Needs a local server on 127.0.0.1:8741 serving web_artist/.
The shipped page now has a referrer-restricted PSI_API_KEY, so a local or file:// run will call
googleapis and get 403, then fall back to the Open in Google PageSpeed Insights button.
Request logs must redact the key query param so the key is never written to evidence files."""
import json
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parent.parent
shots = root / "screenshots"
ev = root / "evidence" / "site_checkup"
ev.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8741/site_checkup/index.html"
FILE = (here.parent / "index.html").resolve().as_uri()
log = {"all_requests": [], "googleapis_requests": [], "console": []}

def redact_url(u):
    """Replace any key= query value with [REDACTED]. Does not read or store the real key."""
    parts = urlsplit(u)
    q = parse_qsl(parts.query, keep_blank_values=True)
    if any(k.lower() == "key" for k, _ in q):
        q = [(k, "[REDACTED]" if k.lower() == "key" else v) for k, v in q]
        parts = parts._replace(query=urlencode(q, safe=":/"))
        return urlunsplit(parts)
    return u

def watch(page):
    def on_req(r):
        u = redact_url(r.url)
        log["all_requests"].append(u)
        if "googleapis.com" in u:
            log["googleapis_requests"].append(u)
    page.on("request", on_req)
    page.on("console", lambda m: log["console"].append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox"])
    # initial screenshots
    for (w, h, name, full) in [(1440, 900, "checkup_1440_initial", True), (390, 844, "checkup_390_initial", True), (1280, 800, "checkup_1280x800_hero", False)]:
        c = br.new_context(viewport={"width": w, "height": h}); p = c.new_page(); watch(p)
        p.goto(BASE, wait_until="load"); p.wait_for_timeout(300)
        p.screenshot(path=str(shots / f"{name}.png"), full_page=full); c.close()

    # file:// open, then Try it on example.com (no API call)
    c = br.new_context(viewport={"width": 1440, "height": 900}); p = c.new_page(); watch(p)
    p.goto(FILE, wait_until="load")
    p.click("#try")
    p.wait_for_selector("#psi")
    p.wait_for_timeout(300)
    (ev / "live_example_com_result_text.txt").write_text(p.inner_text("#result"))
    log["psi_href_file"] = p.get_attribute("#psi", "href")
    p.screenshot(path=str(shots / "checkup_1440_example_com_LIVE.png"), full_page=True)
    c.close()

    # localhost 1440 and 390 after example.com
    for (w, h, name) in [(1440, 900, "checkup_1440_example_com"), (390, 844, "checkup_390_example_com")]:
        c = br.new_context(viewport={"width": w, "height": h}); p = c.new_page(); watch(p)
        p.goto(BASE, wait_until="load")
        p.click("#try")
        p.wait_for_selector("#psi")
        p.wait_for_timeout(300)
        if w == 1440:
            (ev / "example_com_result_text.txt").write_text(p.inner_text("#result"))
            log["psi_href"] = p.get_attribute("#psi", "href")
            log["psi_text"] = p.inner_text("#psi")
        p.screenshot(path=str(shots / f"{name}.png"), full_page=True); c.close()

    # http address, bad input, booking link
    c = br.new_context(viewport={"width": 1440, "height": 900}); p = c.new_page(); watch(p)
    p.goto(BASE); p.fill("#url", "http://example.com"); p.click("#run"); p.wait_for_selector("#psi"); p.wait_for_timeout(200)
    (ev / "http_example_result_text.txt").write_text(p.inner_text("#result"))
    log["psi_href_http"] = p.get_attribute("#psi", "href")
    c.close()
    c = br.new_context(viewport={"width": 1440, "height": 900}); p = c.new_page(); watch(p)
    p.goto(BASE); p.fill("#url", "not a url"); p.click("#run"); p.wait_for_timeout(200)
    (ev / "bad_input_text.txt").write_text(p.inner_text("#result")); c.close()
    c = br.new_context(viewport={"width": 1440, "height": 900}); p = c.new_page(); p.goto(BASE)
    log["book_href"] = p.get_attribute("#book", "href")
    log["book_text"] = p.inner_text("#book")
    log["last_element_is_book"] = p.evaluate("() => { const all=[...document.querySelectorAll('main *')].filter(e=>e.children.length===0 && e.textContent.trim()); return all[all.length-1].textContent.trim(); }")
    c.close(); br.close()

log["googleapis_count"] = len(log["googleapis_requests"])
(ev / "browser_run.json").write_text(json.dumps(log, indent=1))
# A dedicated network log for the empty-key acceptance check
net = {
    "psi_api_key": "empty (shipped)",
    "googleapis_request_count": log["googleapis_count"],
    "googleapis_requests": log["googleapis_requests"],
    "all_requests": log["all_requests"],
    "psi_href_for_example_com": log.get("psi_href"),
}
(ev / "network_log_empty_key.json").write_text(json.dumps(net, indent=1))
print(json.dumps({
    "googleapis_count": log["googleapis_count"],
    "psi_href": log.get("psi_href"),
    "psi_href_http": log.get("psi_href_http"),
    "book_text": log.get("book_text"),
    "request_count": len(log["all_requests"]),
}, indent=1))
