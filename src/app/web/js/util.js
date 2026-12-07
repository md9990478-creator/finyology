/* Shared helpers: data lookups, formatting, icons, small components, and the session store. */
(function () {
  const D = window.AW_DATA;
  const AW = (window.AW = { D });

  AW.agents = Object.fromEntries(D.agents.map((a) => [a.id, a]));
  AW.checks = Object.fromEntries(D.checks.map((c) => [c.code, c]));
  AW.links = Object.fromEntries(D.links.map((g) => [g.id, g]));
  AW.lastWeek = D.plans[D.plans.length - 1].week;

  const MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
  AW.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  AW.n = (v) => Number(v).toLocaleString("en-US");
  AW.pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
  /* Arabic counted nouns: 1, 2, 3-10, 11-99, then by the last two digits */
  AW.W = { file: ["ملف", "ملفان", "ملفات", "ملفًا"], agent: ["وكيل", "وكيلان", "وكلاء", "وكيلًا"], outlet: ["منفذ", "منفذان", "منافذ", "منفذًا"],
    family: ["عائلة", "عائلتان", "عائلات", "عائلة"], alert: ["تنبيه", "تنبيهان", "تنبيهات", "تنبيهًا"], review: ["مراجعة", "مراجعتان", "مراجعات", "مراجعة"],
    week: ["أسبوع", "أسبوعان", "أسابيع", "أسبوعًا"], case: ["حالة", "حالتان", "حالات", "حالة"], complaint: ["شكوى", "شكويان", "شكاوى", "شكوى"],
    event: ["حدث", "حدثان", "أحداث", "حدثًا"], year: ["سنة", "سنتان", "سنوات", "سنة"], problem: ["مشكلة", "مشكلتان", "مشكلات", "مشكلة"],
    day: ["يوم", "يومان", "أيام", "يومًا"], workday: ["يوم عمل", "يوما عمل", "أيام عمل", "يوم عمل"], point: ["نقطة", "نقطتان", "نقاط", "نقطة"] };
  AW.noun = (n, f) => { const k = n % 100; if (n <= 2) return f[n === 2 ? 1 : 0]; if (n < 100) return n <= 10 ? f[2] : f[3];
    return k <= 2 ? f[0] : k <= 10 ? f[2] : f[3]; };
  AW.count = (n, f) => (n === 2 ? f[1] : `${AW.n(n)} ${AW.noun(n, f)}`);
  AW.date = (s) => { const [y, m, d] = String(s).slice(0, 10).split("-"); return `${+d} ${MONTHS[+m - 1]} ${y}`; };
  AW.month = (s) => { const [y, m] = s.split("-"); return `${MONTHS[+m - 1]} ${y}`; };
  AW.shortMonth = (s) => MONTHS[+s.split("-")[1] - 1];
  AW.weekRange = (end) => {
    const e = new Date(end + "T00:00:00"); const s = new Date(e); s.setDate(e.getDate() - 6);
    const f = (d) => `${d.getDate()} ${MONTHS[d.getMonth()]}`;
    return `${f(s)} – ${f(e)} ${e.getFullYear()}`;
  };

  const I = {
    overview: '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
    agents: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    plan: '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    cases: '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>',
    report: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
    audit: '<path d="M3 3v5h5"/><path d="M3.05 13A9 9 0 1 0 6 5.3L3 8"/><path d="M12 7v5l4 2"/>',
    links: '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><circle cx="18" cy="6" r="3"/><path d="M8.6 7.4l6.8 9.2"/><path d="M9 6h6"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
    close: '<path d="M18 6L6 18"/><path d="M6 6l12 12"/>',
    back: '<path d="M9 18l6-6-6-6"/>',
    next: '<path d="M15 18l-6-6 6-6"/>',
    print: '<path d="M6 9V2h12v7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
    download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M7 10l5 5 5-5"/><path d="M12 15V3"/>',
    shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    check: '<path d="M20 6L9 17l-5-5"/>',
  };
  AW.icon = (name, size = 18) =>
    `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[name] || ""}</svg>`;

  AW.id = (s) => `<span class="id">${AW.esc(s)}</span>`;
  /* File numbers inside an escaped sentence become links to the file */
  AW.linkIds = (html) => html.replace(/(F-\d{6})/g, (m) => (D.files[m] ? `<a class="id" href="#/file/${m}">${m}</a>` : m));
  AW.fileLink = (id) => `<a href="#/file/${id}" class="id">${AW.esc(id)}</a>`;
  AW.agentLink = (id) => `<a href="#/agent/${id}" class="id">${AW.esc(id)}</a>`;
  AW.clauses = (str) =>
    String(str || "").split(",").map((c) => c.trim()).filter(Boolean)
      .map((c) => `<button type="button" class="clause" data-clause="${AW.esc(c)}" title="عرض نص البند">بند <span class="ltr">${AW.esc(c)}</span></button>`).join(" ");
  AW.ptsClass = (p) => (p >= 4 ? "hi" : p >= 2 ? "mid" : "");
  AW.routeTag = (route) => `<span class="tag ${route}">${AW.esc(D.meta.routes[route] || route)}</span>`;
  AW.outcomeTag = (code) => {
    const cls = code === "fraud_suspected" ? "risk" : code === "defect_escalated" ? "amber" : "ok";
    return `<span class="tag ${cls}">${AW.esc(D.meta.outcomes[code] || code)}</span>`;
  };

  /* Peer comparison: dot = estimate, band = 90% range, black mark = similar agents' rate */
  AW.peerBar = (a, max) => {
    const p = (v) => Math.min(100, (v / max) * 100).toFixed(2) + "%";
    const calm = a.needsReview ? "" : " calm";
    return `<div class="peer" role="img" aria-label="تقدير ${AW.pct(a.estimate)} ونطاقه ${AW.pct(a.low)} إلى ${AW.pct(a.high)}، والمماثلون ${AW.pct(a.peerRate)}">
      <div class="track"></div>
      <div class="span${calm}" style="right:${p(a.low)};width:calc(${p(a.high)} - ${p(a.low)})"></div>
      <div class="dot${calm}" style="right:${p(a.estimate)}"></div>
      <div class="mark" style="right:${p(a.peerRate)}"></div></div>`;
  };

  /* How many times the agent's rate is above its peers', for plain reading */
  AW.times = (a) => { const v = a.peerRate > 0 ? a.estimate / a.peerRate : 1; return v >= 1.5 ? `<span class="ltr">×${v >= 10 ? Math.round(v) : v.toFixed(1)}</span>` : "—"; };

  AW.figure = (label, value, note, extra = "") =>
    `<div class="figure"><div class="label">${label}</div><div class="value">${value}${extra}</div><div class="note">${note}</div></div>`;

  /* Session store: decisions taken in this demo are kept in the browser only */
  const KEY = "agentwatch-demo-v1";
  const empty = () => ({ cases: {}, events: [], newCases: [] });
  const load = () => { try { return { ...empty(), ...(JSON.parse(localStorage.getItem(KEY)) || {}) }; } catch (e) { return empty(); } };
  AW.store = {
    state: load(),
    save() { localStorage.setItem(KEY, JSON.stringify(this.state)); },
    event(text, extra = {}) {
      const now = new Date();
      const at = `${D.meta.dataDate} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
      this.state.events.unshift({ at, who: extra.who || "أنت (هذه الجلسة)", kind: "session", text, ...extra });
      this.save();
    },
    reset() { this.state = empty(); this.save(); },
  };

  AW.allCases = () => {
    const base = D.cases.concat(AW.store.state.newCases);
    return base.map((c) => ({ ...c, ...(AW.store.state.cases[c.id] || {}) }));
  };
  AW.ACTIONS = { coaching: "توجيه الوكيل وتدريبه", correction: "تصحيح الملف واستكمال المستندات", escalation: "تصعيد إلى الالتزام بمراجع ثانٍ" };
  AW.STATUS = { open: "مفتوحة", second_review: "بانتظار المراجع الثاني", closed: "مغلقة" };

  AW.toast = (text) => {
    const t = document.getElementById("toast");
    t.textContent = text; t.classList.add("show");
    clearTimeout(AW._t); AW._t = setTimeout(() => t.classList.remove("show"), 2600);
  };
})();
