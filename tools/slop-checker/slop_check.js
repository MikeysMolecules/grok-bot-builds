/* Slop checker core. Port of tools/slop_check/slop_check.py (grok-bot-builds).
 * Reports the same PASS or FAIL, counts, and FAIL/FLAG lines as the Python script.
 * Runs in the browser and in Node. No network, no storage.
 *
 * Every pattern below is the Python pattern source copied as written. py2js() rewrites the
 * few places where Python and JavaScript regexes differ (\b, \w, \s, ., ^, $, \U escapes)
 * so that matching is the same on any text, including Unicode.
 */
(function (root) {
  "use strict";

  var W = "\\p{L}\\p{N}_";
  // Python str \s: ASCII whitespace plus the Unicode whitespace str.isspace() accepts.
  var SP = "\\t\\n\\v\\f\\r\\x1c-\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
  var BOUNDARY = "(?:(?<=[" + W + "])(?![" + W + "])|(?<![" + W + "])(?=[" + W + "]))";

  function py2js(src, multiline, ci) {
    var out = "", inClass = false, i = 0, c, n;
    if (src.indexOf("(?i)") === 0) src = src.slice(4); // all patterns run with re.I, so the inline flag is redundant
    while (i < src.length) {
      c = src[i];
      if (c === "\\") {
        n = src[i + 1];
        if (n === "b" && !inClass) { out += BOUNDARY; i += 2; continue; }
        if (n === "w") { out += inClass ? W : "[" + W + "]"; i += 2; continue; }
        if (n === "W" && !inClass) { out += "[^" + W + "]"; i += 2; continue; }
        if (n === "s") { out += inClass ? SP : "[" + SP + "]"; i += 2; continue; }
        if (n === "S" && !inClass) { out += "[^" + SP + "]"; i += 2; continue; }
        if (n === "U") {
          out += "\\u{" + src.slice(i + 2, i + 10).replace(/^0+/, "") + "}"; i += 10; continue;
        }
        out += c + n; i += 2; continue;
      }
      if (inClass) {
        if (c === "]") inClass = false;
        out += c; i++; continue;
      }
      if (c === "[") {
        inClass = true; out += c; i++;
        if (src[i] === "^") { out += "^"; i++; }
        continue;
      }
      if (ci && (c === "i" || c === "I")) { out += "[iI\u0131\u0130]"; i++; continue; } // Python re.I also matches dotless/dotted i
      if (c === ".") { out += "[^\\n]"; i++; continue; }
      if (c === "^") { out += multiline ? "(?<![^\\n])" : "^"; i++; continue; }
      if (c === "$") {
        if (!multiline) throw new Error("unsupported: $ without multiline");
        out += "(?![^\\n])"; i++; continue;
      }
      out += c; i++;
    }
    return out;
  }

  function re(src, flags) {
    var f = flags || "";
    var multi = f.indexOf("m") >= 0;
    // JS "m" is not used: ^ and $ are rewritten to Python semantics (only \n ends a line).
    return new RegExp(py2js(src, multi, f.indexOf("i") >= 0), f.replace("m", "") + "u");
  }

  var VOCAB_PATTERNS = [
    String.raw`delve`, String.raw`tapestry`, String.raw`leverag(?:e|es|ed|ing)`, String.raw`multifaceted`,
    String.raw`nuanced`, String.raw`pivotal`, String.raw`robust`, String.raw`seamless(?:ly)?`, String.raw`testament`,
    String.raw`transformative`, String.raw`underscore(?:s|d)?`, String.raw`utilize(?:s|d|ing)?`,
    String.raw`whilst`, String.raw`keen`, String.raw`embark(?:s|ed|ing)?`, String.raw`comprehensive`,
    String.raw`intricate`, String.raw`commendable`, String.raw`meticulous`, String.raw`paramount`,
    String.raw`groundbreaking`, String.raw`innovative`, String.raw`cutting-edge`, String.raw`synergy`,
    String.raw`holistic`, String.raw`paradigm`, String.raw`ecosystem`, String.raw`additionally`,
    String.raw`crucial`, String.raw`enduring`, String.raw`enhance(?:s|d|ing)?`, String.raw`fostering`,
    String.raw`garner(?:s|ed|ing)?`, String.raw`highlight(?:s|ed)?`, String.raw`interplay`,
    String.raw`intricacies`, String.raw`showcase(?:s|d)?`, String.raw`vibrant`, String.raw`valuable`,
    String.raw`profound`, String.raw`renowned`, String.raw`breathtaking`, String.raw`nestled`, String.raw`stunning`,
    String.raw`elevate(?:s|d|ing)?`, String.raw`empower(?:s|ed|ing)?`, String.raw`unlock(?:s|ed|ing)?`,
    String.raw`unleash(?:es|ed|ing)?`, String.raw`harness(?:es|ed|ing)?`, String.raw`streamline(?:s|d|ing)?`,
    String.raw`supercharge(?:s|d|ing)?`, String.raw`game-chang(?:er|ing)`, String.raw`next-level`,
    String.raw`revolutionize(?:s|d|ing)?`, String.raw`reimagine(?:s|d|ing)?`, String.raw`bespoke`,
    String.raw`curated`, String.raw`effortless(?:ly)?`, String.raw`best-in-class`, String.raw`world-class`,
    String.raw`state-of-the-art`, String.raw`mission-critical`, String.raw`ever-evolving`,
    String.raw`ever-changing`, String.raw`fast-paced`, String.raw`myriad`, String.raw`plethora`, String.raw`beacon`,
    String.raw`cornerstone`, String.raw`bustling`, String.raw`captivating`, String.raw`resonate(?:s|d|ing)?`,
    String.raw`foster(?:s|ed)?`, String.raw`spearhead(?:s|ed|ing)?`, String.raw`facilitat(?:e|es|ed|ing)`,
    String.raw`impactful`
  ];
  var VOCAB_RE = re(String.raw`\b(?:` + VOCAB_PATTERNS.join("|") + String.raw`)\b`, "i");

  var COMPOUND_PHRASES = [
    String.raw`align with`, String.raw`actionable insights`, String.raw`deep dive`, String.raw`double down`,
    String.raw`move the needle`, String.raw`circle back`, String.raw`low-hanging fruit`, String.raw`value-add`,
    String.raw`thought leader`, String.raw`a testament to`
  ];
  var COMPOUND_RE = re(String.raw`\b(?:` + COMPOUND_PHRASES.join("|") + String.raw`)\b`, "i");

  var SENTENCE_ADVERB_RE = re(
    String.raw`(?:^|[.!?]\s+)(?:Furthermore|Moreover|Notably|Importantly|Ultimately|Essentially|Indeed|Truly)\b`, "im");
  var SIMPLY_PUT_RE = re(String.raw`\bsimply put\b`, "i");

  var PHRASES = [
    ["chatbot", "P1", [
      [String.raw`\bI hope this helps\b`, "I hope this helps"],
      [String.raw`\bCertainly!`, "Certainly!"],
      [String.raw`\bAbsolutely!`, "Absolutely!"],
      [String.raw`\bOf course!`, "Of course!"],
      [String.raw`\bGreat question\b`, "Great question"],
      [String.raw`\bI['’]d be happy to\b`, "I'd be happy to"],
      [String.raw`\bLet me know if you have any questions\b`, "Let me know if you have any questions"],
      [String.raw`\bFeel free to reach out\b`, "Feel free to reach out"],
      [String.raw`\bDon['’]t hesitate to\b`, "Don't hesitate to"],
      [String.raw`\bAs an AI\b`, "As an AI"],
      [String.raw`\bI hope this email finds you well\b`, "I hope this email finds you well"],
      [String.raw`\bI wanted to reach out\b`, "I wanted to reach out"],
      [String.raw`\bJust following up\b`, "Just following up"],
      [String.raw`(?i)(?<!very )(?<!so )\bHappy to help\b`, "Happy to help"]
    ]],
    ["cutoff", "P2", [
      [String.raw`\bas of my last update\b`, "as of my last update"],
      [String.raw`\bas of my knowledge cutoff\b`, "as of my knowledge cutoff"],
      [String.raw`\bI don['’]t have real-time\b`, "I don't have real-time"]
    ]],
    ["filler", "P3", [
      [String.raw`\bin order to\b`, "in order to"],
      [String.raw`\bdue to the fact that\b`, "due to the fact that"],
      [String.raw`\bat this point in time\b`, "at this point in time"],
      [String.raw`\bit is important to note that\b`, "it is important to note that"],
      [String.raw`\bit['’]s worth noting that\b`, "it's worth noting that"],
      [String.raw`\bit goes without saying\b`, "it goes without saying"],
      [String.raw`\bneedless to say\b`, "needless to say"],
      [String.raw`\bin today['’]s(?: fast-paced)? world\b`, "in today's world"],
      [String.raw`\bin the digital age\b`, "in the digital age"],
      [String.raw`\bwhen it comes to\b`, "when it comes to"],
      [String.raw`\bat the end of the day\b`, "at the end of the day"],
      [String.raw`\bthe fact of the matter is\b`, "the fact of the matter is"],
      [String.raw`\bfirst and foremost\b`, "first and foremost"],
      [String.raw`\blast but not least\b`, "last but not least"],
      [String.raw`\bin conclusion\b`, "in conclusion"],
      [String.raw`\bto sum up\b`, "to sum up"],
      [String.raw`\ball in all\b`, "all in all"]
    ]],
    ["promo", "P4", [
      [String.raw`\bboasts\b`, "boasts"],
      [String.raw`\bin the heart of\b`, "in the heart of"],
      [String.raw`\bnestled in\b`, "nestled in"],
      [String.raw`\ba must-see\b`, "a must-see"],
      [String.raw`\blook no further\b`, "look no further"],
      [String.raw`\btake it to the next level\b`, "take it to the next level"],
      [String.raw`\bwhether you['’]re \w+ or \w+\b`, "whether you're X or Y"],
      [String.raw`\bwe['’]ve got you covered\b`, "we've got you covered"],
      [String.raw`\bthe perfect solution\b`, "the perfect solution"]
    ]],
    ["inflation", "P5", [
      [String.raw`\bpivotal moment\b`, "pivotal moment"],
      [String.raw`\bis a testament to\b`, "is a testament to"],
      [String.raw`\bmarks a turning point\b`, "marks a turning point"],
      [String.raw`\bplays a (?:vital|crucial) role\b`, "plays a vital/crucial role"],
      [String.raw`\bstands as a\b`, "stands as a"],
      [String.raw`\bserves as a reminder\b`, "serves as a reminder"]
    ]],
    ["vague", "P6", [
      [String.raw`\bexperts say\b`, "experts say"],
      [String.raw`\bstudies show\b`, "studies show"],
      [String.raw`\bresearch suggests\b`, "research suggests"],
      [String.raw`\bmany believe\b`, "many believe"],
      [String.raw`\bit is widely known\b`, "it is widely known"]
    ]],
    ["upbeat", "P7", [
      [String.raw`\bthe future looks bright\b`, "the future looks bright"],
      [String.raw`\bthe possibilities are endless\b`, "the possibilities are endless"],
      [String.raw`\bexciting times ahead\b`, "exciting times ahead"],
      [String.raw`\bhere['’]s to\b`, "here's to"],
      [String.raw`\bonward and upward\b`, "onward and upward"],
      [String.raw`\bstay tuned\b`, "stay tuned"]
    ]],
    ["hedge", "P8", [
      [String.raw`\bcould potentially\b`, "could potentially"],
      [String.raw`\bmay possibly\b`, "may possibly"],
      [String.raw`\bmight be able to\b`, "might be able to"],
      [String.raw`\bit seems that\b`, "it seems that"],
      [String.raw`\bgenerally speaking\b`, "generally speaking"],
      [String.raw`\bto some extent\b`, "to some extent"],
      [String.raw`\bin some ways\b`, "in some ways"]
    ]],
    ["copula", "P9", [
      [String.raw`\bserves as\b`, "serves as"],
      [String.raw`\bstands as\b`, "stands as"],
      [String.raw`\bacts as\b`, "acts as"],
      [String.raw`\bfunctions as\b`, "functions as"]
    ]],
    ["false_range", "P10", [
      [String.raw`\bfrom startups to enterprises\b`, "from startups to enterprises"],
      [String.raw`\bfrom beginners to (?:pros|experts|professionals)\b`, "from beginners to pros"]
    ]],
    ["signpost", "P11", [
      [String.raw`\bKey takeaway:`, "Key takeaway:"],
      [String.raw`\bTL;DR:`, "TL;DR:"],
      [String.raw`\bFirst,\s+.+\bSecond,\s+.+\bFinally,`, "First... Second... Finally..."]
    ]]
  ];
  PHRASES.forEach(function (g) {
    g[2] = g[2].map(function (p) { return [re(p[0], "i"), p[1]]; });
  });

  var OPENERS = [
    [String.raw`\bHere['’]s the thing\b`, "Here's the thing"],
    [String.raw`\bLet['’]s dive in\b`, "Let's dive in"],
    [String.raw`\bLet['’]s break it down\b`, "Let's break it down"],
    [String.raw`\bIn this post, we['’]ll\b`, "In this post, we'll"],
    [String.raw`\bEver wondered\b`, "Ever wondered"],
    [String.raw`\bPicture this\b`, "Picture this"],
    [String.raw`\bImagine a world\b`, "Imagine a world"],
    [String.raw`\bSo, you want to\b`, "So, you want to"]
  ].map(function (p) { return [re(p[0], "i"), p[1]]; });

  var CLOSERS = [
    [String.raw`\bThoughts\?\s*$`, "Thoughts?"],
    [String.raw`\bWhat do you think\?\s*$`, "What do you think?"]
  ].map(function (p) { return [re(p[0], "im"), p[1]]; });

  var NEG_PAR_RE = re(
    String.raw`\b(?:it['’]s not just|this isn['’]t(?: just| about)?|isn['’]t (?:just|about)|not just)\b[^.!?]{0,80}\b(?:it['’]s|it is|but)\b`, "i");
  var ING_TAIL_RE = re(String.raw`,\s+(?:highlighting|ensuring|showcasing|underscoring|making it)\b[^.]*\.`, "i");
  var STACCATO_RE = re(String.raw`\b[A-Z][A-Za-z]{1,12}\.\s+[A-Z][A-Za-z]{1,12}\.\s+[A-Z][A-Za-z]{1,12}\.`);
  var TRIAD_RE = re(String.raw`(?<!, )(?<!,)\b[A-Za-z][A-Za-z'-]*, [A-Za-z][A-Za-z'-]*, and [A-Za-z][A-Za-z'-]*\b`);
  var CURLY_RE = re(String.raw`[“”‘’]`);
  var BOLD_HEADER_RE = re(String.raw`^\s*[-*]\s+\*\*[^*]+:\*\*`, "m");
  var EMOJI_LINE_RE = re(String.raw`^[\s]*[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U0001F600-\U0001F64F]`, "m");
  var HASHTAG_RE = re(String.raw`(?<!\w)#\w+`);
  var URL_RE = re(String.raw`https?://\S+`);
  var GREETING_RE = re(String.raw`^Hi\s+\w+,\s*`, "m");

  function globalize(rx) { return new RegExp(rx.source, rx.flags + "g"); }
  var G = {
    VOCAB: globalize(VOCAB_RE), COMPOUND: globalize(COMPOUND_RE), ADV: globalize(SENTENCE_ADVERB_RE),
    SIMPLY: globalize(SIMPLY_PUT_RE), ING: globalize(ING_TAIL_RE), TRIAD: globalize(TRIAD_RE),
    HASH: globalize(HASHTAG_RE), URL: globalize(URL_RE), GREET: globalize(GREETING_RE)
  };

  var SP_END = new RegExp("^[" + SP + "]+|[" + SP + "]+$", "gu");
  function pyStrip(s) { return s.replace(SP_END, ""); }
  function first(s, n) { return Array.from(s).slice(0, n).join(""); } // Python slices by code point

  function normalizeNewlines(t) { return String(t).replace(/\r\n?/g, "\n"); }

  function stripRequired(text) {
    var out = text.replace(G.URL, "URL");
    out = out.replace(G.GREET, "");
    return out;
  }

  function all(rx, s) { rx.lastIndex = 0; return Array.from(s.matchAll(rx)); }

  function scan(text) {
    var body = stripRequired(text), rows = [], m, i, j;
    function rec(level, id, msg) { rows.push({ level: level, id: id, msg: msg }); }

    all(G.VOCAB, body).forEach(function (m) { rec("FAIL", "V1", "banned word '" + m[0] + "'"); });
    all(G.COMPOUND, body).forEach(function (m) { rec("FAIL", "V2", "banned compound '" + m[0] + "'"); });
    all(G.ADV, body).forEach(function (m) { rec("FAIL", "V3", "sentence-initial adverb '" + pyStrip(m[0]) + "'"); });
    all(G.SIMPLY, body).forEach(function () { rec("FAIL", "V3", "banned phrase 'simply put'"); });

    PHRASES.forEach(function (g) {
      g[2].forEach(function (p) {
        if (p[0].test(body)) rec("FAIL", g[1], g[0] + ": '" + p[1] + "'");
      });
    });
    OPENERS.forEach(function (p) { if (p[0].test(body)) rec("FAIL", "O1", "stock opener '" + p[1] + "'"); });
    CLOSERS.forEach(function (p) { if (p[0].test(body)) rec("FAIL", "C1", "stock closer '" + p[1] + "'"); });

    if (NEG_PAR_RE.test(body)) rec("FAIL", "S1", "negative parallelism (not X, it's Y)");
    all(G.ING, body).forEach(function (m) { rec("FAIL", "S2", "-ing tail '" + first(m[0], 40) + "'"); });
    if (STACCATO_RE.test(body)) rec("FAIL", "S3", "staccato triad fragments (X. Y. Z.)");

    var triads = all(G.TRIAD, body);
    if (triads.length === 1) rec("FLAG", "S4", "possible forced triad '" + triads[0][0] + "'");
    else if (triads.length > 1) rec("FAIL", "S4", triads.length + " forced triads, e.g. '" + triads[0][0] + "'");

    if (CURLY_RE.test(body)) rec("FAIL", "T1", "curly quotes");
    if (BOLD_HEADER_RE.test(body)) rec("FAIL", "T2", "bold-header bullet list");
    if (EMOJI_LINE_RE.test(body)) rec("FAIL", "T3", "decorative emoji at a line start");
    var tags = all(G.HASH, body).length;
    if (tags > 2) rec("FAIL", "T4", tags + " hashtags (limit 2)");
    var bangs = (body.match(/!/g) || []).length;
    if (bangs > 1) rec("FAIL", "T5", bangs + " exclamation marks (limit 1)");
    return { rows: rows, body: body };
  }

  function pad(str, n) {
    str = String(str);
    while (str.length < n) str += " ";
    return str;
  }

  // Mirrors slop_check.py main()/flush(): empty results print
  // "RESULT: PASS (0 fail, 0 flag)"; otherwise rows, then
  // "RESULT: PASS|FAIL (N clean rows, N fail, N flag)". FLAG does not fail the run.
  function check(text) {
    var t = normalizeNewlines(text);
    var rows = scan(t).rows;
    var fails = 0, flags = 0;
    rows.forEach(function (r) {
      if (r.level === "FAIL") fails++;
      else if (r.level === "FLAG") flags++;
    });
    var n = rows.length;
    var result = fails ? "FAIL" : "PASS";
    var resultLine = n === 0
      ? "RESULT: PASS (0 fail, 0 flag)"
      : "RESULT: " + result + " (" + (n - fails - flags) + " clean rows, " + fails + " fail, " + flags + " flag)";
    var lines = rows.map(function (r) {
      return pad(r.level, 4) + " " + pad(r.id, 3) + " text: " + r.msg;
    });
    return {
      result: result,
      resultLine: resultLine,
      fails: fails,
      flags: flags,
      rows: rows.map(function (r) { return [r.level, r.id, r.msg]; }),
      lines: lines
    };
  }

  var api = { check: check, scan: scan, normalizeNewlines: normalizeNewlines };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SlopCheck = api;
})(typeof window !== "undefined" ? window : globalThis);
