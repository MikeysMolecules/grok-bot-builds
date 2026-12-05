#!/usr/bin/env python3
"""site_render_gate.py: local, $0 render gate for a page COPY.

Loads a local page copy in the headless Chrome at 1440, 1024, 768 and 390
wide, moves a real pointer to scripted positions, screenshots each, and fails on
the known past mistakes. LOCAL ONLY: accepts a file path or a localhost URL, and
aborts every other network request, so it can never touch the live site.

Usage:
  python3 site_render_gate.py --page PATH_OR_LOCALHOST_URL --out DIR \
      [--requirements FILE] [--answers FILE] [--banned-text FILE] [--expected-text FILE] \
      [--glow-selector CSS] [--hero-selector CSS] [--footer-selector CSS] \
      [--lag-ms 250] [--lag-tol-px 60] [--max-glow-px N] \
      [--address "100 Example Street, Town, ST 00000"] [--wrong-address-regex REGEX]

Exit 0 only if no FAIL and every requirement line has "yes" in --answers.
WARN items need a human look. Thresholds marked PROVISIONAL are starting
values, not owner numbers: pass --max-glow-px and --lag-ms once the owner sets
them.
"""
import argparse, io, json, math, re, sys, time
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

CHROME = "/usr/bin/google-chrome"  # change if Chrome lives elsewhere
WIDTHS = [(1440, 900), (1024, 768), (768, 1024), (390, 844)]
results = []  # (status, check, detail)


def rec(status, check, detail=""):
    results.append((status, check, detail))
    print(f"[{status}] {check} {detail}")


def lum(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


JS_CONTRAST = r"""
() => {
  const out = [];
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p = m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set(); let n;
  while ((n = walker.nextNode())) {
    if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
    const cs = getComputedStyle(el);
    if (cs.visibility==='hidden'||cs.display==='none'||parseFloat(cs.opacity)===0) continue;
    const r = el.getBoundingClientRect(); if (r.width<2||r.height<2) continue;
    let bg=null, unknown=false, node=el;
    while (node) { const c = getComputedStyle(node);
      if (c.backgroundImage && c.backgroundImage!=='none') { unknown=true; break; }
      const p = parse(c.backgroundColor); if (p && p.a>=0.99) { bg=p; break; }
      node = node.parentElement; }
    const fg = parse(cs.color);
    out.push({tag:el.tagName, text:n.textContent.trim().slice(0,40), fg, bg, unknown,
      size:parseFloat(cs.fontSize), weight:parseInt(cs.fontWeight)||400});
  }
  return out;
}
"""

JS_GLOW = r"""
(sel) => {
  const el = document.querySelector(sel); if (!el) return null;
  const r = el.getBoundingClientRect();
  let vis = {l:-1e9,t:-1e9,r:1e9,b:1e9}; let clipper=null;  // viewport edge is not a clip: only overflow ancestors count
  for (let p = el.parentElement; p; p = p.parentElement) {
    const cs = getComputedStyle(p);
    if (['hidden','clip','auto','scroll'].includes(cs.overflowX) || ['hidden','clip','auto','scroll'].includes(cs.overflowY)) {
      if (p === document.documentElement || p === document.body) continue;
      const pr = p.getBoundingClientRect();
      vis = {l:Math.max(vis.l,pr.left),t:Math.max(vis.t,pr.top),r:Math.min(vis.r,pr.right),b:Math.min(vis.b,pr.bottom)};
      if (!clipper) clipper = p.tagName.toLowerCase()+(p.className?'.'+String(p.className).split(' ')[0]:'');
    }
  }
  const area = Math.max(1, r.width*r.height);
  const iw = Math.max(0, Math.min(r.right,vis.r)-Math.max(r.left,vis.l));
  const ih = Math.max(0, Math.min(r.bottom,vis.b)-Math.max(r.top,vis.t));
  return {cx:r.left+r.width/2, cy:r.top+r.height/2, w:r.width, h:r.height, left:r.left, top:r.top,
          visibleFrac:(iw*ih)/area, clipper, position:getComputedStyle(el).position};
}
"""


def png_img(page, **kw):
    return Image.open(io.BytesIO(page.screenshot(**kw))).convert("RGB")


def run(args):
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    u = urlparse(args.page)
    if u.scheme in ("http", "https"):
        if u.hostname not in ("localhost", "127.0.0.1"):
            sys.exit("REFUSED: only local files or localhost URLs. This gate never touches the live site.")
        url = args.page
    else:
        p = Path(args.page).resolve()
        if not p.exists():
            sys.exit(f"missing page copy: {p}")
        url = p.as_uri()

    def local_only(route):
        h = urlparse(route.request.url)
        if h.scheme in ("file", "data", "blob", "about") or h.hostname in ("localhost", "127.0.0.1"):
            return route.continue_()
        route.abort()

    banned = [l.strip() for l in Path(args.banned_text).read_text().splitlines() if l.strip()] if args.banned_text else []
    expected = [l.strip() for l in Path(args.expected_text).read_text().splitlines() if l.strip()] if args.expected_text else []

    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        for (w, h) in WIDTHS:
            tag = f"{w}"
            ctx = br.new_context(viewport={"width": w, "height": h})
            ctx.route("**/*", local_only)
            page = ctx.new_page()
            page.goto(url, wait_until="load")
            page.wait_for_timeout(300)

            # horizontal overflow
            ov = page.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
            rec("FAIL" if ov["sw"] > ov["cw"] + 1 else "PASS", f"overflow@{tag}", f"scrollWidth {ov['sw']} vs {ov['cw']}")

            page.screenshot(path=str(out / f"full_{tag}.png"), full_page=True)

            if w == 1440:
                text = page.evaluate("() => document.body.innerText")
                html = page.content()
                # address (optional): exact string must appear, known wrong forms must not
                if args.wrong_address_regex:
                    bad_addr = re.search(args.wrong_address_regex, text, re.I)
                    rec("FAIL" if bad_addr else "PASS", "address-known-wrong-form", repr(bad_addr.group(0)) if bad_addr else "")
                if args.address:
                    rec("PASS" if args.address in text else "FAIL", "address-exact", args.address)
                for b in banned:
                    rec("FAIL" if b.lower() in text.lower() else "PASS", "banned-text", b)
                for e in expected:
                    rec("PASS" if e.lower() in text.lower() else "FAIL", "expected-text", e)
                # fake-thanks form
                forms = page.evaluate("() => [...document.forms].map(f => ({action: f.getAttribute('action')||'', method: f.method}))")
                scripts = " ".join(page.evaluate("() => [...document.scripts].map(s => s.textContent)"))
                sends = re.search(r"fetch\(|XMLHttpRequest|sendBeacon|\.submit\(\)", scripts)
                says_thanks = re.search(r"thank|thanks|sent|received", scripts, re.I)
                for i, f in enumerate(forms):
                    real = bool(f["action"]) or bool(sends)
                    if not real and (says_thanks or not scripts.strip()):
                        rec("FAIL", f"form{i}-sends-nothing", "no action and no fetch/XHR/beacon in page scripts (says thanks or does nothing)")
                    else:
                        rec("PASS", f"form{i}-has-real-send", f"action={f['action']!r} script-send={bool(sends)}")
                # contrast
                items = page.evaluate(JS_CONTRAST)
                bad, unk = [], 0
                for it in items:
                    if not it["fg"] or it["unknown"] or not it["bg"]:
                        unk += 1; continue
                    r_ = ratio((it["fg"]["r"], it["fg"]["g"], it["fg"]["b"]), (it["bg"]["r"], it["bg"]["g"], it["bg"]["b"]))
                    large = it["size"] >= 24 or (it["size"] >= 18.66 and it["weight"] >= 700)
                    need = 3.0 if large else 4.5
                    if r_ < need:
                        bad.append(f"{it['tag']} '{it['text']}' {r_:.2f}<{need}")
                rec("FAIL" if bad else "PASS", "contrast", "; ".join(bad[:6]))
                if unk:
                    rec("WARN", "contrast-unmeasured", f"{unk} text nodes sit on gradients/images or transparent stacks; check by eye in screenshots")
                # focus ring
                n_f = page.evaluate("() => document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]:not([tabindex=\"-1\"])').length")
                missing = []
                for i in range(min(n_f, 12)):
                    page.keyboard.press("Tab")
                    info = page.evaluate("""() => { const e=document.activeElement; if(!e||e===document.body) return null;
                        const c=getComputedStyle(e); return {t:e.tagName+(e.id?'#'+e.id:''), os:c.outlineStyle, ow:parseFloat(c.outlineWidth), bs:c.boxShadow}; }""")
                    if info and not ((info["os"] not in ("none", "hidden") and info["ow"] > 0) or (info["bs"] and info["bs"] != "none")):
                        missing.append(info["t"])
                rec("FAIL" if missing else "PASS", "focus-ring", f"no visible focus style on: {', '.join(missing[:6])}" if missing else f"{min(n_f,12)} focusables checked")
                # reduced motion rule present
                has_rule = page.evaluate("""() => { let f=false; for (const ss of document.styleSheets) { try { for (const r of ss.cssRules) { if (r.media && /prefers-reduced-motion/.test(r.conditionText||r.media.mediaText)) f=true; } } catch(e){} } return f; }""")
                rec("PASS" if has_rule else "FAIL", "reduced-motion-rule", "@media (prefers-reduced-motion) found" if has_rule else "no prefers-reduced-motion rule in readable stylesheets")

            # glow checks
            g0 = page.evaluate(JS_GLOW, args.glow_selector)
            if g0 is None:
                if w == 1440:
                    rec("WARN", "glow-not-found", f"selector {args.glow_selector!r} matched nothing; glow checks skipped")
                ctx.close(); continue
            if w == 1440 and args.max_glow_px:
                d = max(g0["w"], g0["h"])
                rec("FAIL" if d > args.max_glow_px else "PASS", "glow-size", f"{d:.0f}px vs max {args.max_glow_px}")
            elif w == 1440:
                rec("INFO", "glow-size", f"{max(g0['w'], g0['h']):.0f}px (no max set; 'too big' has no number yet)")

            hero = page.evaluate("(s)=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {top:r.top+scrollY,bottom:r.bottom+scrollY,h:r.height}}", args.hero_selector)
            foot = page.evaluate("(s)=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {top:r.top+scrollY,bottom:r.bottom+scrollY}}", args.footer_selector)
            positions = [("center", None, 0.5)]
            if hero:
                positions.append(("hero-bottom-edge", hero["bottom"] - 6, None))
                positions.append(("just-below-hero", hero["bottom"] + 40, None))
            if foot:
                positions.append(("footer", (foot["top"] + foot["bottom"]) / 2, None))
            else:
                positions.append(("page-bottom", None, 0.97))
            for name, doc_y, frac in positions:
                page.evaluate("window.scrollTo(0,0)")
                if doc_y is not None:
                    sy = max(0, doc_y - h * 0.6)
                    page.evaluate("(y)=>window.scrollTo(0,y)", sy)
                    page.wait_for_timeout(80)
                    py = doc_y - page.evaluate("scrollY")
                    py = min(max(py, 5), h - 5)
                else:
                    py = h * frac
                px = w * 0.6
                page.mouse.move(w * 0.1, h * 0.1)
                page.wait_for_timeout(args.lag_ms * 3)
                t0 = time.time()
                page.mouse.move(px, py, steps=6)
                page.wait_for_timeout(args.lag_ms)
                g = page.evaluate(JS_GLOW, args.glow_selector)
                dist = math.hypot(g["cx"] - px, g["cy"] - py)
                rec("FAIL" if dist > args.lag_tol_px else "PASS", f"glow-tracks[{name}]@{tag}",
                    f"{dist:.0f}px from pointer {args.lag_ms}ms after move (tol {args.lag_tol_px}px, PROVISIONAL)")
                page.wait_for_timeout(args.lag_ms * 4)
                g = page.evaluate(JS_GLOW, args.glow_selector)
                if g["visibleFrac"] < 0.97:
                    rec("FAIL", f"glow-clipped-dom[{name}]@{tag}", f"{(1-g['visibleFrac'])*100:.0f}% of glow box hidden by overflow of <{g['clipper']}>")
                else:
                    rec("PASS", f"glow-clipped-dom[{name}]@{tag}", "")
                # pixel check: glow-only diff, look for a hard horizontal edge in its row profile
                if w == 1440 or name == "hero-bottom-edge":
                    with_g = png_img(page)
                    page.evaluate("(s)=>{const e=document.querySelector(s); e.dataset._d=e.style.display; e.style.display='none'}", args.glow_selector)
                    page.wait_for_timeout(60)
                    without = png_img(page)
                    page.evaluate("(s)=>{const e=document.querySelector(s); e.style.display=e.dataset._d||''}", args.glow_selector)
                    if name == "hero-bottom-edge":
                        with_g.save(out / f"glow_{name}_{tag}.png")
                    diff = ImageChops.difference(with_g, without).convert("L")
                    x0, x1 = int(max(0, g["left"])), int(min(w, g["left"] + g["w"]))
                    y0, y1 = int(max(0, g["top"])), int(min(h, g["top"] + g["h"]))
                    if x1 - x0 > 20 and y1 - y0 > 20:
                        crop = diff.crop((x0, y0, x1, y1)); cw_, ch_ = crop.size
                        px_ = crop.load()
                        rows = [sum(px_[x, y] for x in range(cw_)) / cw_ for y in range(ch_)]
                        peak = max(rows) or 1
                        jump = max(abs(rows[i + 1] - rows[i]) for i in range(len(rows) - 1))
                        sharp = jump / peak > 0.30 and peak > 2
                        rec("FAIL" if sharp else "PASS", f"glow-hard-edge-pixels[{name}]@{tag}",
                            f"max row-to-row step {jump/peak*100:.0f}% of peak (hard edge if >30%)")
                page.screenshot(path=str(out / f"glow_{name}_{tag}.png"))

            # reduced-motion emulation: glow must not chase the pointer
            if w == 1440:
                ctx2 = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
                ctx2.route("**/*", local_only)
                p2 = ctx2.new_page(); p2.goto(url, wait_until="load"); p2.wait_for_timeout(300)
                a = p2.evaluate(JS_GLOW, args.glow_selector)
                p2.mouse.move(w * 0.2, h * 0.2, steps=4); p2.wait_for_timeout(args.lag_ms * 3)
                p2.mouse.move(w * 0.8, h * 0.7, steps=4); p2.wait_for_timeout(args.lag_ms * 3)
                b = p2.evaluate(JS_GLOW, args.glow_selector)
                moved = math.hypot(a["cx"] - b["cx"], a["cy"] - b["cy"]) if a and b else 0
                rec("FAIL" if moved > 8 else "PASS", "glow-reduced-motion-static", f"glow moved {moved:.0f}px under reduced motion")
                p2.screenshot(path=str(out / "reduced_motion_1440.png"))
                ctx2.close()
            ctx.close()
        br.close()

    # requirements (the owner's literal words, one per line), same rule as qa_gate.py
    reqs = [l.strip() for l in Path(args.requirements).read_text().splitlines() if l.strip()] if args.requirements else []
    answers = {}
    if args.answers and Path(args.answers).exists():
        for l in Path(args.answers).read_text().splitlines():
            if "|" in l:
                k, v = l.split("|", 1); answers[k.strip()] = v.strip().lower()
    unanswered = [r for r in reqs if not answers.get(r, "").startswith("yes")]
    for r in unanswered:
        rec("FAIL", "requirement-unanswered", r)

    n_fail = sum(1 for s, *_ in results if s == "FAIL")
    lines = ["# site render gate report", f"page copy: {url}", f"fails: {n_fail}", ""]
    lines += [f"- {s} {c} {d}" for s, c, d in results]
    lines += ["", "## fresh-context reviewer packet",
              "Give a fresh reviewer ONLY the screenshots in this folder plus these literal words. Ask yes/no with evidence per line, then write them to --answers as `requirement | yes: why`.",
              ""] + [f"- {r}" for r in reqs]
    (out / "report.md").write_text("\n".join(lines))
    (out / "results.json").write_text(json.dumps(results, indent=1))
    print(f"\nreport: {out/'report.md'}  FAILS={n_fail}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--requirements"); ap.add_argument("--answers")
    ap.add_argument("--banned-text"); ap.add_argument("--expected-text")
    ap.add_argument("--glow-selector", default="#glow")
    ap.add_argument("--hero-selector", default="header.hero, .hero, #hero")
    ap.add_argument("--footer-selector", default="footer")
    ap.add_argument("--lag-ms", type=int, default=250)
    ap.add_argument("--lag-tol-px", type=float, default=60)
    ap.add_argument("--max-glow-px", type=float)
    ap.add_argument("--address", help="exact address string that must appear in the page text")
    ap.add_argument("--wrong-address-regex", help="regex for known wrong address forms that must not appear")
    sys.exit(run(ap.parse_args()))
