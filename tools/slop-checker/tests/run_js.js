// Usage: node run_js.js INPUT_LIST.json OUTPUT.json
const fs = require("fs"), path = require("path");
const S = require("../slop_check.js");
const items = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const base = path.dirname(path.resolve(process.argv[2]));
const out = {};
for (const it of items) {
  const text = it.path ? fs.readFileSync(path.join(base, it.path), "utf8") : it.text;
  out[it.id] = S.check(text); // check() normalizes CR/CRLF to LF, as Python text mode and a browser textarea do
}
fs.writeFileSync(process.argv[3], JSON.stringify(out, null, 1), "utf8");
