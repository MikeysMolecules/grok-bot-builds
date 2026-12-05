(function () {
  "use strict";
  var S = window.SlopCheck;
  var box = document.getElementById("text");
  var out = document.getElementById("result");
  var SAMPLE = "Here's the thing. In today's fast-paced world, we leverage a seamless, robust, and transformative platform in order to unlock actionable insights.\n\nIt's not just a tool, it's a game-changer, highlighting our commitment to excellence.\n\nCertainly! I hope this helps. Experts say studies show the future looks bright.\n\nSimple. Fast. Done.\n\nThoughts?\n";

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function render(text) {
    out.textContent = "";
    var r = S.check(text);
    var row = el("div", "score-row");
    row.appendChild(el("div", "score", r.result));
    row.appendChild(el("div", "band", r.resultLine.replace(/^RESULT:\s*/, "")));
    out.appendChild(row);
    var pre = el("pre", "report");
    pre.textContent = (r.lines.length ? r.lines.join("\n") + "\n" : "") + r.resultLine;
    out.appendChild(pre);
  }

  document.getElementById("check").addEventListener("click", function () { render(box.value); });
  document.getElementById("sample").addEventListener("click", function () { box.value = SAMPLE; render(box.value); box.focus(); });
  document.getElementById("clear").addEventListener("click", function () {
    box.value = "";
    out.textContent = "";
    out.appendChild(el("p", "empty", "Paste a draft above and press Check text."));
    box.focus();
  });
})();
