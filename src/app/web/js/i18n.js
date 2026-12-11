/* English version of the demo. The pages are written in Arabic; with ?lang=en or the EN button this file turns every
   Arabic phrase into English: first the data, then whatever each screen puts on the page. Numbers, dates, file numbers
   and names inside a phrase are kept: "{0} من {1}" matches "15 من 72". The phrases are in js/i18n-en.js; anything without
   a translation stays in Arabic and is listed in AW_I18N.missing (check it after changing a screen). */
(function () {
  const T = (window.AW_I18N = { en: document.documentElement.lang === "en", missing: new Map() });
  T.setLang = (lang) => { try { localStorage.setItem("agentwatch-lang", lang); } catch (e) { /* not kept */ }
    const u = new URL(location.href); u.searchParams.delete("lang"); history.replaceState(null, "", u); location.reload(); };
  if (!T.en) { T.t = (s) => s; T.data = (x) => x; T.dom = () => {}; return; }
  const AR = /[\u0621-\u064A]/, DICT = window.AW_EN || {};
  const TOKEN = /[A-Za-z0-9×](?:[^\u0600-\u06FF«»\n]*[A-Za-z0-9%])?/g;
  const EDGE = /^([^\u0600-\u06FFA-Za-z0-9×]*)([\s\S]*?)([^\u0600-\u06FFA-Za-z0-9×%]*)$/;
  const SEP = /(\)?، | · | \| |؛ |: |\. | \()/;
  const punct = (s) => s.replace(/،/g, ",").replace(/؛/g, ";").replace(/؟/g, "?").replace(/[«»]/g, (c) => (c === "«" ? "“" : "”"));
  function line(s, part = false) {
    if (!AR.test(s)) return punct(s);
    const tail = s.match(/[\s،؛؟.:]*$/)[0];
    let [, a, core, b] = s.slice(0, s.length - tail.length).match(EDGE);
    const parts = [];
    const key = core.replace(/\s+/g, " ").replace(TOKEN, (m) => `{${parts.push(m) - 1}}`);
    const hit = DICT[key];
    if (hit === undefined) { // a list or a compound: translate its parts, if every part is known
      const bits = s.split(SEP), done = bits.length > 1 && bits.map((x, i) => (i % 2 || !AR.test(x) ? punct(x) : line(x, true)));
      if (done && !done.some((x) => AR.test(x))) return done.join("");
      if (!part) T.missing.set(key, s);
      return s;
    }
    return punct(a) + hit.replace(/\{(\d+)\}/g, (_, i) => parts[+i]) + punct(b + tail);
  }
  T.t = (s) => (typeof s === "string" ? s.split("\n").map(line).join("\n") : s);
  T.data = (x) => {
    if (typeof x === "string") return T.t(x);
    if (Array.isArray(x)) return x.map(T.data);
    if (x && typeof x === "object") { for (const k in x) x[k] = T.data(x[k]); }
    return x;
  };
  const ATTRS = ["title", "aria-label", "placeholder", "data-tip"];
  const attr = (el, k) => { const v = el.getAttribute(k); if (!v || !AR.test(v)) return; const t = T.t(v); if (t !== v) el.setAttribute(k, t); };
  T.dom = (root) => {
    if (root.nodeType === 3) { if (!(root.parentElement && root.parentElement.closest("[lang=ar], script, style"))) { const v = T.t(root.data); if (v !== root.data) root.data = v; } return; }
    if (root.nodeType !== 1) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), texts = [];
    while (w.nextNode()) texts.push(w.currentNode);
    texts.forEach((n) => T.dom(n));
    [root, ...root.querySelectorAll("*")].forEach((el) => ATTRS.forEach((k) => attr(el, k)));
  };
  if (window.AW_DATA) {
    Object.values(window.AW_DATA.clauses).forEach((c) => { c.official = c.text; }); // the Arabic text stays one click away
    const keep = Object.entries(window.AW_DATA.clauses).map(([k, c]) => [k, c.official]);
    T.data(window.AW_DATA);
    keep.forEach(([k, text]) => { window.AW_DATA.clauses[k].official = text; });
  }
  T.dom(document.body);
  new MutationObserver((list) => list.forEach((m) => {
    if (m.type === "childList") m.addedNodes.forEach((n) => T.dom(n)); else if (m.type === "characterData") T.dom(m.target);
    else attr(m.target, m.attributeName);
  })).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
})();
