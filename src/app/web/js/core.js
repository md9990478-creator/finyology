/* Core: data lookups, Arabic formatting, icons, the small components every screen uses, the session store,
   and the page motion (staggered entry, counting figures, lines that draw themselves). */
(function () {
  const D = window.AW_DATA;
  const AW = (window.AW = { D });

  AW.agents = Object.fromEntries(D.agents.map((a) => [a.id, a]));
  AW.checks = Object.fromEntries(D.checks.map((c) => [c.code, c]));
  AW.links = Object.fromEntries(D.links.map((g) => [g.id, g]));
  AW.lastWeek = D.plans[D.plans.length - 1].week;
  AW.lastPlan = D.plans[D.plans.length - 1];
  AW.needs = D.agents.filter((a) => a.needsReview).sort((a, b) => b.estimate / (b.peerRate || 0.002) - a.estimate / (a.peerRate || 0.002));

  /* ---------- formatting ---------- */
  const MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
  AW.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  AW.n = (v) => Number(v).toLocaleString("en-US");
  AW.pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
  /* Arabic counted nouns: 1, 2, 3-10, 11-99, then by the last two digits */
  AW.W = { file: ["ملف", "ملفان", "ملفات", "ملفًا"], agent: ["وكيل", "وكيلان", "وكلاء", "وكيلًا"], outlet: ["منفذ", "منفذان", "منافذ", "منفذًا"],
    family: ["عائلة", "عائلتان", "عائلات", "عائلة"], alert: ["تنبيه", "تنبيهان", "تنبيهات", "تنبيهًا"], review: ["مراجعة", "مراجعتان", "مراجعات", "مراجعة"],
    week: ["أسبوع", "أسبوعان", "أسابيع", "أسبوعًا"], case: ["حالة", "حالتان", "حالات", "حالة"], complaint: ["شكوى", "شكويان", "شكاوى", "شكوى"],
    event: ["حدث", "حدثان", "أحداث", "حدثًا"], year: ["سنة", "سنتان", "سنوات", "سنة"], problem: ["مشكلة", "مشكلتان", "مشكلات", "مشكلة"],
    day: ["يوم", "يومان", "أيام", "يومًا"], workday: ["يوم عمل", "يوما عمل", "أيام عمل", "يوم عمل"], point: ["نقطة", "نقطتان", "نقاط", "نقطة"],
    hour: ["ساعة", "ساعتان", "ساعات", "ساعة"] };
  AW.noun = (n, f) => { const k = n % 100; if (n <= 2) return f[n === 2 ? 1 : 0]; if (n < 100) return n <= 10 ? f[2] : f[3];
    return k <= 2 ? f[0] : k <= 10 ? f[2] : f[3]; };
  AW.count = (n, f) => (n === 2 ? f[1] : `${AW.n(n)} ${AW.noun(n, f)}`);
  AW.date = (s) => { const [y, m, d] = String(s).slice(0, 10).split("-"); return `${+d} ${MONTHS[+m - 1]} ${y}`; };
  AW.dayMonth = (s) => { const [, m, d] = String(s).slice(0, 10).split("-"); return `${+d} ${MONTHS[+m - 1]}`; };
  AW.month = (s) => { const [y, m] = s.split("-"); return `${MONTHS[+m - 1]} ${y}`; };
  AW.shortMonth = (s) => MONTHS[+s.split("-")[1] - 1];
  AW.weekRange = (end) => {
    const e = new Date(end + "T00:00:00"), s = new Date(e); s.setDate(e.getDate() - 6);
    const same = s.getMonth() === e.getMonth();
    return same ? `${s.getDate()}–${e.getDate()} ${MONTHS[e.getMonth()]} ${e.getFullYear()}`
      : `${s.getDate()} ${MONTHS[s.getMonth()]} – ${e.getDate()} ${MONTHS[e.getMonth()]} ${e.getFullYear()}`;
  };
  AW.ratio = (a) => a.estimate / Math.max(a.peerRate, 0.002);

  /* ---------- icons: one line weight, drawn for this demo ---------- */
  const I = {
    overview: '<path d="M4 5h16M4 12h10M4 19h16"/><circle cx="18" cy="12" r="2"/>',
    agents: '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.6-3.4 3-5.4 6-5.4s5.4 2 6 5.4"/><path d="M16 4.6a3.2 3.2 0 0 1 0 6.3M18 14.8c1.7.7 2.7 2.4 3 5.2"/>',
    plan: '<path d="M8 4h8M9 2.8h6a1 1 0 0 1 1 1V5H8V3.8a1 1 0 0 1 1-1z"/><path d="M8 4H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2h-2"/><path d="M8 12l2.5 2.5L16 9"/>',
    cases: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2.5h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    report: '<path d="M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    audit: '<path d="M4 4v5h5"/><path d="M4.6 14a8 8 0 1 0 1.6-7.6L4 9"/><path d="M12 8v4.5l3 1.8"/>',
    sliders: '<path d="M5 4v16M12 4v16M19 4v16"/><circle cx="5" cy="15" r="2.2" fill="currentColor"/><circle cx="12" cy="8" r="2.2" fill="currentColor"/><circle cx="19" cy="13" r="2.2" fill="currentColor"/>',
    upload: '<path d="M12 15V4M7.5 8.5L12 4l4.5 4.5"/><path d="M4 14v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
    search: '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    close: '<path d="M18 6L6 18M6 6l12 12"/>',
    back: '<path d="M9 18l6-6-6-6"/>',
    next: '<path d="M15 18l-6-6 6-6"/>',
    arrow: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    print: '<path d="M7 8V3h10v5"/><rect x="3" y="8" width="18" height="9" rx="1.5"/><path d="M7 14h10v7H7z"/>',
    download: '<path d="M12 4v11M7.5 10.5L12 15l4.5-4.5"/><path d="M4 18v1a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-1"/>',
    check: '<path d="M20 6L9 17l-5-5"/>',
    link: '<circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="6" r="2.6"/><circle cx="18" cy="18" r="2.6"/><path d="M8.4 10.8l7.2-3.6M8.4 13.2l7.2 3.6"/>',
    flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    file: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
  };
  AW.icon = (name, size = 18, sw = 1.7) =>
    `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[name] || ""}</svg>`;

  /* The mark: a dossier with a folded corner and a watching eye whose pupil is the stamp red */
  AW.mark = (size = 46) => `<svg width="${size}" height="${size}" viewBox="0 0 48 48" aria-hidden="true">
    <path d="M6 4h26l10 10v30H6z" fill="#F3EFE6"/><path d="M32 4v10h10z" fill="#C9C0AC"/>
    <path d="M12 27c3.4-5.4 7.4-8 12-8s8.6 2.6 12 8c-3.4 5.4-7.4 8-12 8s-8.6-2.6-12-8z" fill="none" stroke="#11223F" stroke-width="2.6" stroke-linejoin="round"/>
    <circle cx="24" cy="27" r="4.6" fill="#D2452A"/><circle cx="25.6" cy="25.4" r="1.3" fill="#FFFDF8"/>
    <path d="M12 40h24" stroke="#11223F" stroke-width="2" stroke-linecap="round" opacity=".35"/></svg>`;

  /* ---------- small components ---------- */
  const esc = AW.esc;
  AW.id = (s) => `<span class="id">${esc(s)}</span>`;
  AW.linkIds = (html) => html.replace(/(F-\d{6})/g, (m) => (D.files[m] ? `<a class="id" href="#/file/${m}">${m}</a>` : m));
  AW.fileLink = (id) => `<a href="#/file/${id}" class="id">${esc(id)}</a>`;
  AW.agentLink = (id) => `<a href="#/agent/${id}" class="id">${esc(id)}</a>`;
  AW.clauses = (str) => `<span class="clauses">${String(str || "").split(",").map((c) => c.trim()).filter(Boolean)
    .map((c) => `<button type="button" class="clause" data-clause="${esc(c)}" title="اقرأ نص البند">بند <span class="ltr">${esc(c)}</span></button>`).join("")}</span>`;
  AW.lvl = (p) => (p >= 4 ? "hi" : p >= 2 ? "mid" : "");
  AW.pts = (p, extra = "") => (p ? `<span class="pts ${AW.lvl(p)} ${extra}" title="${AW.count(p, AW.W.point)}">${p}</span>` : '<span class="muted">—</span>');
  AW.routeTag = (route) => `<span class="tag ${route}">${esc(D.meta.routes[route] || route)}</span>`;
  AW.outcomeTag = (code) => {
    const cls = code === "fraud_suspected" ? "risk" : code === "defect_escalated" ? "amber" : "ok";
    return `<span class="tag ${cls}">${esc(D.meta.outcomes[code] || code)}</span>`;
  };
  AW.stamp = (text, tone = "", sm = "") => `<span class="stamp ${tone} thump">${text}${sm ? `<span class="sm">${sm}</span>` : ""}</span>`;
  AW.redact = (nid) => { const s = String(nid); const shown = s.replace(/\*/g, ""); const hidden = s.length - shown.length;
    return `<span class="redact" title="لا يُعرض الرقم القومي كاملًا">${'<span class="x">0</span>'.repeat(Math.min(hidden, 10))}${esc(shown)}</span>`; };

  /* Page header: kicker with a section number, the headline, the lede, and actions on the side */
  AW.ph = ({ sec, kicker, title, lede, aside = "", crumbs }) => `
    ${crumbs ? `<nav class="crumbs" aria-label="المسار">${crumbs.map((c, i) => (i ? '<span class="sep">/</span>' : "") + (c[1] ? `<a href="${c[1]}">${c[0]}</a>` : `<span>${c[0]}</span>`)).join("")}</nav>` : ""}
    <header class="ph"><div class="ph-main">
      <div class="kicker">${sec ? `<span class="sec">${sec}</span>` : ""}${kicker}</div>
      <h1>${title}</h1>${lede ? `<p class="lede">${lede}</p>` : ""}</div>
      ${aside ? `<div class="ph-aside">${aside}</div>` : ""}</header>`;
  AW.panel = (title, body, { aside = "", cls = "", flush = false, foot = "", n = "" } = {}) => `
    <section class="panel ${cls}">${title ? `<header class="panel-head"><h3>${title}${n ? ` <span class="n">${n}</span>` : ""}</h3>${aside}</header>` : ""}
      ${flush ? body : `<div class="panel-body">${body}</div>`}${foot ? `<div class="panel-foot">${foot}</div>` : ""}</section>`;
  /* A figure in the ledger strip; a number in data-count counts up when the page opens */
  AW.fig = (label, value, note, { tone = "", suffix = "", extra = "" } = {}) => {
    const plain = typeof value === "number";
    return `<div class="fig ${tone}">${tone === "risk" ? '<i class="tick"></i>' : ""}<div class="fig-label">${label}</div>
      <div class="fig-value">${plain ? `<span data-count="${value}" data-suffix="${esc(suffix)}">${AW.n(value)}${suffix}</span>` : value}${extra}</div>
      <div class="fig-note">${note}</div></div>`;
  };
  AW.ledger = (figs) => `<section class="ledger" style="--n:${figs.length}">${figs.join("")}</section>`;

  /* Peer comparison: dot = estimate, band = 90% range, black mark = similar agents' rate */
  AW.maxRate = Math.max(...D.agents.map((a) => a.high)) * 1.05;
  AW.peerBar = (a, max = AW.maxRate, big = false) => {
    const p = (v) => Math.min(100, (v / max) * 100).toFixed(2) + "%";
    const calm = a.needsReview ? "" : " calm";
    const labels = big ? `<span class="lbl" style="right:${p(a.estimate)};color:${a.needsReview ? "var(--risk)" : "var(--navy-2)"}">الوكيل ${AW.pct(a.estimate)}</span>
      <span class="lbl down" style="right:${p(a.peerRate)}">المماثلون ${AW.pct(a.peerRate)}</span>` : "";
    return `<div class="peer${big ? " big" : ""}" role="img" aria-label="تقدير ${AW.pct(a.estimate)} ونطاقه ${AW.pct(a.low)} إلى ${AW.pct(a.high)}، والمماثلون ${AW.pct(a.peerRate)}">
      <div class="track"></div><div class="span${calm}" style="right:${p(a.low)};width:calc(${p(a.high)} - ${p(a.low)})"></div>
      <div class="mark" style="right:${p(a.peerRate)}"></div><div class="dot${calm}" style="right:${p(a.estimate)}"></div>${labels}</div>`;
  };
  AW.times = (a) => { const v = AW.ratio(a); return v >= 1.5 ? `<span class="ltr">×${v >= 10 ? Math.round(v) : v.toFixed(1)}</span>` : "—"; };

  /* Two or three rates side by side, for "before and after" and "after and peers" */
  const rate = (v) => (v * 100).toFixed(1) + "%";
  const rateBars = (rows) => {
    const max = Math.max(...rows.map((r) => r[1] || 0), 0.01) * 1.15;
    return `<div class="bars">${rows.map(([label, v, colour, note]) => `
      <div class="bar-row" style="grid-template-columns:140px 1fr 60px"><span>${label}${note ? `<div class="tiny muted">${note}</div>` : ""}</span>
        <div class="b"><span style="width:${((v || 0) / max) * 100}%;background:${colour}"></span></div><span class="v">${v == null ? "—" : rate(v)}</span></div>`).join("")}</div>`;
  };
  AW.recheckTag = (c) => {
    const s = (c.recheckResult || {}).status;
    return s === "recurring" ? '<span class="tag risk">تكررت</span>' : s === "stopped" ? '<span class="tag ok">رجعت لطبيعتها</span>' : s === "early" ? '<span class="tag plain">بدري نحكم</span>' : "";
  };
  AW.recheckCard = (c) => {
    const r = c.recheckResult || { status: "early", after: 0 };
    if (r.status === "none")
      return AW.panel("هل اتصلّح؟", '<p class="small muted">وصل الملف عبر التغطية أو الاختيار العشوائي، فلا توجد مخالفة بعينها نتابعها.</p>', { aside: '<span class="tag plain">لا يوجد ما يُعاد فحصه</span>' });
    if (r.status === "early")
      return AW.panel("هل اتصلّح؟", `<p class="small">قدّم الوكيل ${AW.count(r.after || 0, AW.W.file)} فقط بعد فتح الحالة يمكن الحكم عليها. نحتاج 5 ملفات على الأقل، وملفات المستندات تنتظر مرور 30 يوم عمل.</p>`, { aside: '<span class="tag plain">بدري نحكم</span>' });
    const title = esc(AW.checks[r.main].title), bad = r.status === "recurring";
    const examples = (r.examples || []).map((f) => AW.fileLink(f)).join("، ");
    return AW.panel("هل اتصلّح؟", `
      <p>${bad ? "<span class=\"hl red\">المخالفة نفسها تكررت بعد الإجراء.</span>" : "رجعت المخالفة لمستوى الوكلاء المماثلين."} بعد فتح الحالة قدّم الوكيل ${AW.count(r.after, AW.W.file)}، في ${AW.count(r.repeats, AW.W.file)} منها «${title}».</p>
      ${rateBars([["بعد الإجراء", r.rate, bad ? "var(--risk)" : "var(--ok)"], ["الوكلاء المماثلون", r.peer, "var(--ink-3)"]])}
      ${bad && examples ? `<p class="small muted">أمثلة: ${examples}</p>` : ""}
      ${bad ? `<p class="small"><b>يُقترح التصعيد:</b> المخالفات المتكررة يجب منعها ${AW.clauses("7-11")}. القرار للمراجع.</p>
        ${c.status === "open" && c.action !== "escalation" ? `<div><button class="btn risk sm" type="button" data-action="escalate" data-case="${c.id}">تصعيد الحالة</button></div>` : ""}` : ""}`,
      { aside: AW.recheckTag(c), cls: bad ? "tint-risk" : "tint-ok" });
  };
  AW.afterActionCard = (a) => {
    const x = a.afterAction;
    if (!x) return "";
    const worse = x.after != null && x.after > Math.max(2 * x.peer, x.peer + 0.01);
    const verdict = x.after == null ? '<span class="tag plain">بدري نحكم</span>' : worse ? '<span class="tag risk">لسه أعلى من المماثلين</span>' : '<span class="tag ok">رجع لمستوى المماثلين</span>';
    return AW.panel("قبل الإجراءات وبعدها", `
      <p class="small soft">«${esc(AW.checks[x.check].title)}»، أكثر مخالفة في حالاته (${AW.count(x.cases, AW.W.case)}). أول إجراء ${AW.date(x.first)}.</p>
      ${rateBars([["قبل أول إجراء", x.before, "var(--amber-2)", AW.count(x.beforeFiles, AW.W.file)], ["بعده", x.after, worse ? "var(--risk)" : "var(--ok)", AW.count(x.afterFiles, AW.W.file)], ["الوكلاء المماثلون", x.peer, "var(--ink-3)"]])}
      ${worse ? `<p class="small"><b>المخالفة مستمرة رغم الإجراءات:</b> يُقترح التصعيد ${AW.clauses("7-11")}. القرار للمراجع.</p>` : ""}`,
      { aside: verdict, cls: worse ? "tint-risk" : "" });
  };

  /* ---------- session store: decisions taken in this demo are kept in the browser only ---------- */
  const KEY = "agentwatch-demo-v1";
  const empty = () => ({ cases: {}, events: [], newCases: [], proposals: {} });
  const load = () => { try { return { ...empty(), ...(JSON.parse(localStorage.getItem(KEY)) || {}) }; } catch (e) { return empty(); } };
  AW.store = {
    state: load(),
    save() { try { localStorage.setItem(KEY, JSON.stringify(this.state)); } catch (e) { /* private mode: keep in memory */ } },
    event(text, extra = {}) {
      const now = new Date();
      const at = `${D.meta.dataDate} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
      this.state.events.unshift({ at, who: extra.who || "أنت (هذه الجلسة)", kind: "session", text, ...extra });
      this.save();
    },
    reset() { this.state = empty(); this.save(); },
  };
  AW.allCases = () => D.cases.concat(AW.store.state.newCases).map((c) => ({ ...c, ...(AW.store.state.cases[c.id] || {}) }));
  AW.ACTIONS = { coaching: "توجيه الوكيل وتدريبه", correction: "تصحيح الملف واستكمال المستندات", escalation: "تصعيد إلى الالتزام بمراجع ثانٍ" };
  AW.STATUS = { open: "مفتوحة", second_review: "بانتظار المراجع الثاني", closed: "مغلقة" };

  AW.toast = (text) => {
    const t = document.getElementById("toast");
    t.textContent = text; t.classList.add("show");
    clearTimeout(AW._t); AW._t = setTimeout(() => t.classList.remove("show"), 2800);
  };

  /* ---------- motion ---------- */
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  AW.animate = (root, quiet = false) => {
    if (!quiet) [...root.children].forEach((el, i) => { el.classList.add("enter"); el.style.setProperty("--i", Math.min(i, 9)); });
    root.querySelectorAll("path.draw").forEach((p) => { const len = Math.ceil(p.getTotalLength()); p.style.strokeDasharray = len; p.style.setProperty("--len", len); });
    if (still || quiet) return;
    root.querySelectorAll("[data-count]").forEach((el) => {
      const to = +el.dataset.count, suffix = el.dataset.suffix || "", t0 = performance.now(), dur = 1100;
      if (!isFinite(to) || to < 10) return;
      const step = (t) => {
        const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 4);
        el.textContent = AW.n(Math.round(to * e)) + suffix;
        if (k < 1 && el.isConnected) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  };
})();
