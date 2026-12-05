const fs = require("fs");
const py = JSON.parse(fs.readFileSync("charclass_py.json", "utf8"));
const W = new RegExp("^[\\p{L}\\p{N}_]$", "u");
const SP = new RegExp("^[\\t\\n\\v\\f\\r\\x1c-\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000]$", "u");
const jw = [], js = [], jci = {};
for (let cp = 0; cp < 0x110000; cp++) {
  if (cp >= 0xD800 && cp <= 0xDFFF) continue;
  const ch = String.fromCodePoint(cp);
  if (W.test(ch)) jw.push(cp);
  if (SP.test(ch)) js.push(cp);
  if (cp > 127) for (const c of "abcdefghijklmnopqrstuvwxyz") {
    const src = c === "i" ? "[iI\u0131\u0130]" : c;
    if (new RegExp("^" + src + "$", "iu").test(ch)) (jci[c] = jci[c] || []).push(cp);
  }
}
function diff(a, b) { const A = new Set(a), B = new Set(b); return { pyOnly: a.filter(x => !B.has(x)), jsOnly: b.filter(x => !A.has(x)) }; }
const dw = diff(py.w, jw), ds = diff(py.s, js);
console.log("node unicode", process.versions.unicode, "python unicode", py.pyunicode);
console.log("\\w mismatches: pyOnly", dw.pyOnly.length, "jsOnly", dw.jsOnly.length, dw.pyOnly.slice(0, 5).map(x => x.toString(16)), dw.jsOnly.slice(0, 5).map(x => x.toString(16)));
console.log("\\s mismatches: pyOnly", ds.pyOnly.length, "jsOnly", ds.jsOnly.length, ds.pyOnly.map(x => x.toString(16)), ds.jsOnly.map(x => x.toString(16)));
let bad = 0;
for (const c of "abcdefghijklmnopqrstuvwxyz") {
  const d = diff(py.ci[c] || [], jci[c] || []);
  if (d.pyOnly.length || d.jsOnly.length) { bad++; console.log("re.I letter", c, "pyOnly", d.pyOnly.map(x => x.toString(16)), "jsOnly", d.jsOnly.map(x => x.toString(16))); }
}
console.log("re.I letters with mismatches:", bad);
