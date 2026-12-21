// No API key is stored in this file. When this runs in Node, the key is read from the
// PSI_API_KEY environment variable (kept in the Vault). If PSI_API_KEY is not set, the key
// stays empty and the PageSpeed request is sent without a key. A browser page cannot read
// environment variables, so the public page calls PageSpeed without a key; if Google refuses
// or limits that request, the page shows its Open in Google PageSpeed Insights button.
const PSI_API_KEY = (typeof process !== "undefined" && process.env && typeof process.env.PSI_API_KEY === "string")
  ? process.env.PSI_API_KEY.trim()
  : "";

/* Site checkup core: URL cleanup, local address checks, the PageSpeed Insights link,
 * and (only when PSI_API_KEY is set) the Google PageSpeed Insights v5 request plus the plain-word issue list.
 * Pure functions, no DOM, no network. The page script does any fetch. Runs in the browser and in Node. */
(function (root) {
  "use strict";

  var ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed";

  // Lighthouse accessibility audit id -> plain words. "why" is one line on what it costs a small business.
  var PLAIN = {
    "image-alt": ["Some images have no text description", "Visitors who use a screen reader cannot tell what your photos or logo show, and search engines cannot read them either."],
    "input-image-alt": ["Some image buttons have no text description", "A visitor who cannot see the picture will not know what the button does."],
    "color-contrast": ["Some text is hard to read against its background", "Visitors with weak eyesight, or anyone on a phone in sunlight, may skip a price or phone number they cannot read."],
    "label": ["Some form fields have no label", "People using a screen reader do not know what to type, so quote and contact forms go unfilled."],
    "select-name": ["Some drop-down menus have no label", "A visitor who cannot see the menu has no way to know what it asks for."],
    "link-name": ["Some links have no readable name", "A link with no words, such as a bare icon, leaves some visitors guessing where it goes."],
    "button-name": ["Some buttons have no readable name", "A button that says nothing is a button some visitors will not press."],
    "html-has-lang": ["The page does not say what language it is in", "Screen readers may pronounce your words in the wrong language, which makes the page hard to follow."],
    "html-lang-valid": ["The page language code is not valid", "Screen readers may pronounce your words in the wrong language, which makes the page hard to follow."],
    "document-title": ["The page has no title", "The title shows in browser tabs and search results, so a missing one makes you harder to find and recognize."],
    "meta-viewport": ["Zooming is blocked on phones", "Many visitors enlarge text on a phone to read it. Blocking zoom shuts them out."],
    "heading-order": ["Headings skip levels", "Visitors who jump through the page by headings get lost, and the page reads out of order."],
    "target-size": ["Some buttons and links are too small or too close together", "On a phone, small tap targets cause missed taps, and some visitors give up."],
    "bypass": ["There is no way to skip past the menu", "Keyboard users have to tab through your whole menu on every page before they reach the content."],
    "frame-title": ["Some embedded frames have no title", "Visitors using a screen reader cannot tell what a map or video frame is for."],
    "video-caption": ["Some videos have no captions", "Visitors who are deaf or watching with the sound off miss what you say."],
    "tabindex": ["Some items are set to jump the tab order", "Keyboard visitors may move through your page in a confusing order."],
    "list": ["Some lists are built in a way screen readers cannot follow", "A list that is not marked up as one reads as loose lines of text."],
    "listitem": ["Some list items sit outside a list", "A list that is not marked up as one reads as loose lines of text."],
    "duplicate-id-aria": ["Some elements share the same ID", "Assistive tools can attach a label to the wrong element."],
    "label-content-name-mismatch": ["Some button names do not match what shows on screen", "Visitors who use voice control say the words they see and the button does not respond."],
    "link-in-text-block": ["Some links are hard to tell apart from the text around them", "Visitors who cannot see color well may not know a link is there."],
    "landmark-one-main": ["The page has no main area marked", "Screen reader users cannot jump straight to your content."],
    "identical-links-same-purpose": ["Different links share the same name", "A visitor who hears only link names cannot tell where each one goes."],
    "aria-allowed-attr": ["Some parts are marked up incorrectly for assistive tools", "Screen readers may announce those parts wrongly or skip them."],
    "aria-required-attr": ["Some parts are marked up incorrectly for assistive tools", "Screen readers may announce those parts wrongly or skip them."],
    "aria-valid-attr": ["Some parts are marked up incorrectly for assistive tools", "Screen readers may announce those parts wrongly or skip them."],
    "aria-valid-attr-value": ["Some parts are marked up incorrectly for assistive tools", "Screen readers may announce those parts wrongly or skip them."],
    "aria-roles": ["Some parts are marked up incorrectly for assistive tools", "Screen readers may announce those parts wrongly or skip them."],
    "aria-hidden-focus": ["Some hidden items can still be reached with the keyboard", "A keyboard visitor can land on something they cannot see or hear."],
    "aria-input-field-name": ["Some input fields have no accessible name", "People using a screen reader do not know what to type."],
    "aria-command-name": ["Some controls have no accessible name", "A control with no name is one some visitors will not use."]
  };
  var FALLBACK_WHY = "This can trip up visitors who use a screen reader or a keyboard.";

  function normalizeUrl(input) {
    var s = String(input || "").trim();
    if (!s) return { ok: false, error: "Type your web address first, for example yourbusiness.com." };
    if (s.length > 2000) return { ok: false, error: "That address is too long." };
    if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(s)) s = "https://" + s;
    var u;
    try { u = new URL(s); } catch (e) { return { ok: false, error: "That does not look like a web address. Try yourbusiness.com." }; }
    if (u.protocol !== "http:" && u.protocol !== "https:") return { ok: false, error: "Only web addresses that start with http or https can be checked." };
    var host = u.hostname;
    if (host.indexOf(".") < 1 || /^\d+\.\d+\.\d+\.\d+$/.test(host) || host === "localhost") {
      return { ok: false, error: "Use a public web address with a name, like yourbusiness.com." };
    }
    return { ok: true, url: u.href };
  }

  function hasApiKey() {
    return String(PSI_API_KEY || "").length > 0;
  }

  // Includes a key parameter only when PSI_API_KEY is set.
  function buildApiUrl(url) {
    var u = ENDPOINT + "?url=" + encodeURIComponent(url) + "&strategy=mobile&category=accessibility&locale=en";
    if (hasApiKey()) u += "&key=" + encodeURIComponent(PSI_API_KEY);
    return u;
  }

  // Google's public PageSpeed Insights page, with the visitor's URL already filled in.
  function buildInsightsUrl(url) {
    return "https://pagespeed.web.dev/analysis?url=" + encodeURIComponent(url);
  }

  // Checks that can run in the visitor's browser without fetching the remote site.
  // Browsers block that fetch (CORS), so this cannot read the page or list accessibility issues.
  function localChecks(url) {
    var u = new URL(url);
    var items = [];
    items.push({
      ok: true,
      title: "The address is a public web address",
      why: "It has a public host name and uses http or https, so it can be opened in a browser."
    });
    if (u.protocol === "https:") {
      items.push({
        ok: true,
        title: "The address uses https",
        why: "As typed, the site is reached over an encrypted connection."
      });
    } else {
      items.push({
        ok: false,
        title: "The address uses http, not https",
        why: "As typed, the connection is not encrypted. Most public sites should use https."
      });
    }
    return { url: url, items: items };
  }

  function pickIssues(psi, max) {
    max = max || 5;
    var lh = psi && psi.lighthouseResult;
    var cat = lh && lh.categories && lh.categories.accessibility;
    if (!cat) return { ok: false };
    var audits = lh.audits || {};
    var weights = {};
    (cat.auditRefs || []).forEach(function (r) { weights[r.id] = r.weight || 0; });
    var failed = [];
    Object.keys(audits).forEach(function (id) {
      var a = audits[id];
      if (!a || a.score === null || a.score === undefined || a.score >= 1) return;
      if (a.scoreDisplayMode !== "binary" && a.scoreDisplayMode !== "numeric") return;
      if (!(id in weights)) return; // only the accessibility category
      var items = (a.details && a.details.items) || [];
      var p = PLAIN[id];
      failed.push({
        id: id, weight: weights[id], count: items.length,
        title: p ? p[0] : "The scan flagged: " + (a.title || id),
        why: p ? p[1] : FALLBACK_WHY
      });
    });
    failed.sort(function (x, y) { return (y.weight - x.weight) || (y.count - x.count) || (x.id < y.id ? -1 : 1); });
    // one plain-words line per kind of problem (several ARIA ids share one line)
    var seen = {}, unique = [];
    failed.forEach(function (f) { if (!seen[f.title]) { seen[f.title] = 1; unique.push(f); } });
    return {
      ok: true,
      score: typeof cat.score === "number" ? Math.round(cat.score * 100) : null,
      flaggedChecks: failed.length,
      issues: unique.slice(0, max),
      moreCount: Math.max(0, unique.length - max),
      finalUrl: lh.finalUrl || lh.finalDisplayedUrl || ""
    };
  }

  function explainError(status, body) {
    var msg = body && body.error && body.error.message ? String(body.error.message) : "";
    if (status === 429) return "Google's free scan service has used up its shared daily allowance, so the check could not run. This is a limit on Google's side, not a problem with your site. Try again later.";
    if (status === 400 || status === 500) {
      if (/FAILED_DOCUMENT_REQUEST|ERRORED_DOCUMENT_REQUEST|DNS_FAILURE|NO_FCP|NOT_HTML/i.test(msg) || /unable to load|could not load|dns/i.test(msg)) {
        return "Google could not load that address. Check the spelling and that the site is open to the public.";
      }
      return "Google could not run the check on that address. Check the spelling and that the site is open to the public, then try again.";
    }
    if (status === 403) return "Google refused the request, so the check could not run. Try again later.";
    return "The check could not finish (Google sent back error " + status + "). Try again later.";
  }

  var api = { PSI_API_KEY: PSI_API_KEY, hasApiKey: hasApiKey, normalizeUrl: normalizeUrl, buildApiUrl: buildApiUrl, buildInsightsUrl: buildInsightsUrl, localChecks: localChecks, pickIssues: pickIssues, explainError: explainError, PLAIN: PLAIN };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SiteCheckup = api;
})(typeof window !== "undefined" ? window : globalThis);
