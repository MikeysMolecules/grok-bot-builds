// node tests/core_unit_test.js : unit tests for checkup_core.js. Exit 1 on failure.
const assert = require("assert"), fs = require("fs"), path = require("path");
const C = require("../checkup_core.js");
const mock = JSON.parse(fs.readFileSync(path.join(__dirname, "mock_psi_response.json"), "utf8"));
const clean = JSON.parse(fs.readFileSync(path.join(__dirname, "mock_psi_clean.json"), "utf8"));
let n = 0; const t = (name, f) => { f(); n++; console.log("ok -", name); };

t("no API key is hardcoded in the shipped file", () => {
  const src = fs.readFileSync(path.join(__dirname, "..", "checkup_core.js"), "utf8");
  assert.ok(!/AIza[0-9A-Za-z_-]{35}/.test(src));
  assert.strictEqual(typeof C.PSI_API_KEY, "string");
});
t("key comes from the PSI_API_KEY environment variable when set", () => {
  const want = String(process.env.PSI_API_KEY || "").trim();
  assert.strictEqual(C.PSI_API_KEY, want);
  assert.strictEqual(C.hasApiKey(), want.length > 0);
});
t("normalizeUrl adds https and trims", () => assert.deepStrictEqual(C.normalizeUrl("  example.com "), { ok: true, url: "https://example.com/" }));
t("normalizeUrl keeps http and path", () => assert.strictEqual(C.normalizeUrl("http://example.com/a?b=1").url, "http://example.com/a?b=1"));
t("normalizeUrl rejects empty", () => assert.strictEqual(C.normalizeUrl("").ok, false));
t("normalizeUrl rejects localhost, IP, no dot", () => ["localhost", "http://127.0.0.1", "intranet", "http://10.0.0.1/x"].forEach(u => assert.strictEqual(C.normalizeUrl(u).ok, false, u)));
t("normalizeUrl rejects non-web schemes", () => ["ftp://example.com", "javascript:alert(1)", "file:///etc/passwd"].forEach(u => assert.strictEqual(C.normalizeUrl(u).ok, false, u)));
t("normalizeUrl rejects junk", () => assert.strictEqual(C.normalizeUrl("http://").ok, false));
t("buildInsightsUrl for example.com uses the normalized address", () => {
  const url = C.normalizeUrl("https://example.com").url;
  assert.strictEqual(url, "https://example.com/");
  assert.strictEqual(C.buildInsightsUrl(url), "https://pagespeed.web.dev/analysis?url=https%3A%2F%2Fexample.com%2F");
});
t("buildInsightsUrl encodes the exact input it is given", () => {
  assert.strictEqual(C.buildInsightsUrl("https://example.com"), "https://pagespeed.web.dev/analysis?url=https%3A%2F%2Fexample.com");
});
t("API URL is mobile, accessibility, and includes a key when the key is set", () => {
  const u = new URL(C.buildApiUrl("https://example.com/"));
  assert.strictEqual(u.origin + u.pathname, "https://www.googleapis.com/pagespeedonline/v5/runPagespeed");
  assert.strictEqual(u.searchParams.get("strategy"), "mobile");
  assert.strictEqual(u.searchParams.get("category"), "accessibility");
  assert.strictEqual(u.searchParams.get("url"), "https://example.com/");
  const want = String(process.env.PSI_API_KEY || "").trim();
  assert.strictEqual(u.searchParams.has("key"), want.length > 0);
});
t("localChecks reports https on an https address", () => {
  const r = C.localChecks("https://example.com/");
  assert.strictEqual(r.items.length, 2);
  assert.ok(r.items[0].ok && /public web address/.test(r.items[0].title));
  assert.ok(r.items[1].ok && /uses https/.test(r.items[1].title));
});
t("localChecks flags http, not https", () => {
  const r = C.localChecks("http://example.com/");
  assert.strictEqual(r.items[1].ok, false);
  assert.ok(/http, not https/.test(r.items[1].title));
});
t("pickIssues ranks by weight, caps at 5, one line per kind", () => {
  const r = C.pickIssues(mock, 5);
  assert.strictEqual(r.ok, true); assert.strictEqual(r.score, 71);
  assert.strictEqual(r.issues.length, 5);
  assert.deepStrictEqual(r.issues.map(i => i.id), ["image-alt", "aria-allowed-attr", "meta-viewport", "target-size", "color-contrast"]);
  assert.strictEqual(r.flaggedChecks, 9); assert.strictEqual(r.moreCount, 4);
  assert.ok(!r.issues.some(i => i.id === "not-in-accessibility-category" || i.id === "html-has-lang" || i.id === "button-name"));
});
t("pickIssues falls back for an unknown audit", () => {
  const r = C.pickIssues(mock, 20);
  const f = r.issues.find(i => i.id === "some-new-audit");
  assert.ok(f && /^The scan flagged: /.test(f.title) && f.why.length > 10);
});
t("pickIssues on a clean result", () => { const r = C.pickIssues(clean, 5); assert.strictEqual(r.ok, true); assert.strictEqual(r.issues.length, 0); assert.strictEqual(r.score, 100); });
t("pickIssues on garbage", () => { assert.strictEqual(C.pickIssues({}, 5).ok, false); assert.strictEqual(C.pickIssues(null, 5).ok, false); });
t("explainError 429 says it is Google's limit", () => assert.ok(/Google's free scan service has used up/.test(C.explainError(429, {}))));
t("explainError 400", () => assert.ok(/could not/.test(C.explainError(400, { error: { message: "FAILED_DOCUMENT_REQUEST" } }))));
t("no copy says the banned word", () => { const all = JSON.stringify(C.PLAIN) + fs.readFileSync(path.join(__dirname, "..", "checkup_core.js"), "utf8"); assert.ok(!/compl[i]ant/i.test(all)); });
console.log(n + " tests passed");
