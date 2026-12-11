/* Core: data lookups, Arabic formatting, icons, the engraved rosette, the small components every screen uses,
   the session store, and the page motion (GSAP: staggered entry, counting figures, charts that wait for the
   reader to scroll to them). */
(function () {
  const D = window.AW_DATA;
  const AW = (window.AW = { D });
  const T = window.AW_I18N, EN = T.en;
  AW.en = EN; AW.t = T.t;

  AW.agents = Object.fromEntries(D.agents.map((a) => [a.id, a]));
  AW.checks = Object.fromEntries(D.checks.map((c) => [c.code, c]));
  AW.links = Object.fromEntries(D.links.map((g) => [g.id, g]));
  AW.lastWeek = D.plans[D.plans.length - 1].week;
  AW.lastPlan = D.plans[D.plans.length - 1];
  AW.needs = D.agents.filter((a) => a.needsReview).sort((a, b) => b.estimate / (b.peerRate || 0.002) - a.estimate / (a.peerRate || 0.002));

  /* ---------- formatting ---------- */
  const MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
  if (EN) MONTHS.splice(0, 12, "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December");
  AW.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  AW.n = (v) => Number(v).toLocaleString("en-US");
  AW.pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
  /* Arabic counted nouns: 1, 2, 3-10, 11-99, then by the last two digits */
  AW.W = { file: ["ملف", "ملفان", "ملفات", "ملفًا"], agent: ["وكيل", "وكيلان", "وكلاء", "وكيلًا"], outlet: ["منفذ", "منفذان", "منافذ", "منفذًا"],
    family: ["عائلة", "عائلتان", "عائلات", "عائلة"], alert: ["تنبيه", "تنبيهان", "تنبيهات", "تنبيهًا"], review: ["مراجعة", "مراجعتان", "مراجعات", "مراجعة"],
    week: ["أسبوع", "أسبوعان", "أسابيع", "أسبوعًا"], case: ["حالة", "حالتان", "حالات", "حالة"], complaint: ["شكوى", "شكويان", "شكاوى", "شكوى"],
    event: ["حدث", "حدثان", "أحداث", "حدثًا"], year: ["سنة", "سنتان", "سنوات", "سنة"], problem: ["مشكلة", "مشكلتان", "مشكلات", "مشكلة"],
    day: ["يوم", "يومان", "أيام", "يومًا"], workday: ["يوم عمل", "يوما عمل", "أيام عمل", "يوم عمل"], point: ["نقطة", "نقطتان", "نقاط", "نقطة"],
    hour: ["ساعة", "ساعتان", "ساعات", "ساعة"], check: ["فحص", "فحصان", "فحوص", "فحصًا"], group: ["مجموعة", "مجموعتان", "مجموعات", "مجموعة"],
    slot: ["خانة", "خانتان", "خانات", "خانة"] };
  if (EN) Object.keys(AW.W).forEach((k) => { const w = k === "workday" ? "working day" : k; AW.W[k] = [w, k === "family" ? "families" : w + "s"]; });
  AW.noun = (n, f) => { if (EN) return f[n === 1 ? 0 : 1]; const k = n % 100; if (n <= 2) return f[n === 2 ? 1 : 0]; if (n < 100) return n <= 10 ? f[2] : f[3];
    return k <= 2 ? f[0] : k <= 10 ? f[2] : f[3]; };
  AW.count = (n, f) => (n === 2 && !EN ? f[1] : `${AW.n(n)} ${AW.noun(n, f)}`);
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
  /* A hover note for the shared tooltip: the first line is the value, the rest the label. The tooltip
     puts it on screen with textContent, never as HTML. */
  AW.tip = (text) => `data-tip="${AW.esc(text)}"`;

  /* ---------- icons: one line weight, drawn for this demo ---------- */
  const I = {
    overview: '<rect x="3.5" y="3.5" width="7" height="8" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="5" rx="1.5"/><rect x="13.5" y="11.5" width="7" height="9" rx="1.5"/><rect x="3.5" y="14.5" width="7" height="6" rx="1.5"/>',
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
    menu: '<path d="M4 7h16M4 12h16M4 17h10"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    reset: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
    shield: '<path d="M12 3l7.5 3v5.6c0 4.4-3.1 8.2-7.5 9.4-4.4-1.2-7.5-5-7.5-9.4V6z"/><path d="M9 12l2 2 4-4"/>',
    group: '<circle cx="12" cy="5" r="2.4"/><circle cx="5" cy="18" r="2.4"/><circle cx="19" cy="18" r="2.4"/><path d="M10.8 7.1L6.2 15.9M13.2 7.1l4.6 8.8M7.4 18h9.2"/>',
  };
  if (EN) { [I.back, I.next] = [I.next, I.back]; I.arrow = '<path d="M5 12h14M13 6l6 6-6 6"/>'; } // the page runs left to right
  AW.icon = (name, size = 18, sw = 1.7) =>
    `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[name] || ""}</svg>`;

  /* ---------- the rosette: guilloché lines like the security printing on a banknote or a cheque ----------
     Each band is a ring whose radius waves k times around; many copies, each shifted a little, weave the mesh.
     [radius, wave, waves, copies, opacity, slow wave, its size], on a -100..100 square. It is painted on a
     canvas (thousands of fine lines would be heavy as SVG) in the element's CSS colour, so it follows the theme. */
  const ROSETTES = {
    hero: { lw: 0.6, rings: [[88, 5.5, 36, 12, 0.5, 0, 0], [70, 7.5, 24, 12, 0.5, 0, 0], [51, 8.5, 16, 12, 0.55, 0, 0], [31, 8, 10, 10, 0.6, 0, 0], [13, 5.5, 6, 8, 0.65, 0, 0]], rims: [97, 95.5, 79.5, 60.5, 41] },
    small: { lw: 0.6, rings: [[80, 10, 12, 8, 0.6, 0, 0], [50, 10, 8, 6, 0.7, 0, 0]], rims: [94] },
  };
  AW.rosette = (kind = "hero") => `<canvas class="rosette" data-rosette="${kind}" aria-hidden="true"></canvas>`;
  AW.paintRosettes = (root = document, again = false) => root.querySelectorAll("canvas[data-rosette]").forEach((cv) => {
    if (cv.dataset.painted && !again) return;
    const spec = ROSETTES[cv.dataset.rosette], size = cv.clientWidth;
    if (!spec || !size) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2), px = Math.round(size * dpr), u = px / 200;
    cv.width = cv.height = px;
    const ctx = cv.getContext("2d");
    ctx.setTransform(u, 0, 0, u, px / 2, px / 2);
    ctx.strokeStyle = getComputedStyle(cv).color;
    ctx.lineWidth = (spec.lw * dpr) / u;
    spec.rings.forEach(([R, A, k, n, op, k2, B]) => {
      const steps = Math.max(240, k * 24);
      ctx.globalAlpha = op;
      for (let j = 0; j < n; j++) {
        const ph = (j * 2 * Math.PI) / n;
        ctx.beginPath();
        for (let s = 0; s <= steps; s++) {
          const t = (s / steps) * 2 * Math.PI, r = R + A * Math.sin(k * t + ph) + (B ? B * Math.sin(k2 * t + j * 0.02) : 0);
          s ? ctx.lineTo(r * Math.cos(t), r * Math.sin(t)) : ctx.moveTo(r * Math.cos(t), r * Math.sin(t));
        }
        ctx.stroke();
      }
    });
    ctx.globalAlpha = 0.45;
    spec.rims.forEach((r) => { ctx.beginPath(); ctx.arc(0, 0, r, 0, 2 * Math.PI); ctx.stroke(); });
    cv.dataset.painted = "1";
  });

  /* The mark: a gold-rimmed seal with a ring of guilloché and a watching eye */
  let mk = 0;
  AW.mark = (size = 46) => {
    const id = "mk" + mk++;
    let ring = "";
    for (let j = 0; j < 4; j++) {
      let d = "";
      for (let s = 0; s <= 120; s++) { const t = (s / 120) * 2 * Math.PI, r = 19 + 1.6 * Math.sin(12 * t + (j * Math.PI) / 24);
        d += (s ? "L" : "M") + (24 + r * Math.cos(t)).toFixed(2) + " " + (24 + r * Math.sin(t)).toFixed(2); }
      ring += `<path d="${d}Z" fill="none" stroke="url(#${id})" stroke-width=".45" opacity=".8"/>`;
    }
    return `<svg class="mark" width="${size}" height="${size}" viewBox="0 0 48 48" aria-hidden="true">
      <defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6E5B5"/><stop offset=".5" stop-color="#D6B46A"/><stop offset="1" stop-color="#8E6A2C"/></linearGradient></defs>
      <circle cx="24" cy="24" r="23" fill="#16171B"/><circle cx="24" cy="24" r="22.2" fill="none" stroke="url(#${id})" stroke-width="1.3"/>${ring}
      <path d="M11.5 24c3.3-5.2 7.5-7.8 12.5-7.8s9.2 2.6 12.5 7.8c-3.3 5.2-7.5 7.8-12.5 7.8s-9.2-2.6-12.5-7.8z" fill="#16171B" stroke="url(#${id})" stroke-width="1.8" stroke-linejoin="round"/>
      <circle cx="24" cy="24" r="4.6" fill="url(#${id})"/><circle cx="25.6" cy="22.5" r="1.2" fill="#FFF8E6"/></svg>`;
  };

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

  /* Page header: crumbs, a kicker with the section number, the headline, the lede, and actions on the side */
  AW.ph = ({ sec, kicker, title, lede, aside = "", crumbs }) => `
    ${crumbs ? `<nav class="crumbs" aria-label="المسار">${crumbs.map((c, i) => (i ? '<span class="sep">/</span>' : "") + (c[1] ? `<a href="${c[1]}">${c[0]}</a>` : `<span>${c[0]}</span>`)).join("")}</nav>` : ""}
    <header class="ph"><div class="ph-main">
      <div class="kicker">${sec ? `<span class="sec">${sec}</span>` : ""}${kicker}</div>
      <h1>${title}</h1>${lede ? `<p class="lede">${lede}</p>` : ""}</div>
      ${aside ? `<div class="ph-aside">${aside}</div>` : ""}</header>`;
  AW.panel = (title, body, { aside = "", cls = "", flush = false, foot = "", n = "" } = {}) => `
    <section class="panel ${cls}">${title ? `<header class="panel-head"><h3>${title}${n ? ` <span class="n">${n}</span>` : ""}</h3>${aside}</header>` : ""}
      ${flush ? body : `<div class="panel-body">${body}</div>`}${foot ? `<div class="panel-foot">${foot}</div>` : ""}</section>`;

  /* A small trend line under a figure: the series in grey, the latest complete week in gold. The last
     `fresh` weeks are dashed: they are not complete yet (document checks wait 30 working days). */
  AW.spark = (values, { fresh = 0, label = "" } = {}) => {
    const W = 200, H = 34, n = values.length, max = Math.max(...values) * 1.08 || 1;
    const x = (i) => (EN ? 4 + (i / (n - 1)) * (W - 8) : (W - 4) - (i / (n - 1)) * (W - 8)), y = (v) => 3 + (H - 6) * (1 - v / max); // right to left, like the page
    const pts = values.map((v, i) => [x(i), y(v)]);
    const cut = n - fresh;
    const line = (a) => a.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
    const solid = pts.slice(0, cut), dashed = pts.slice(Math.max(cut - 1, 0));
    const area = line(solid) + `L${solid[solid.length - 1][0].toFixed(1)} ${H}L${solid[0][0].toFixed(1)} ${H}Z`;
    const last = pts[cut - 1], peak = Math.max(...values.slice(0, cut));
    return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${esc(label)}" ${AW.tip(`${AW.n(values[cut - 1])} في آخر أسبوع مكتمل\n${label}. أعلى أسبوع: ${AW.n(peak)}`)}>
      <path d="${area}" style="fill:var(--gold);opacity:.09"/>
      <path d="${line(solid)}" fill="none" style="stroke:var(--text-3)" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>
      ${fresh ? `<path d="${line(dashed)}" fill="none" style="stroke:var(--text-4)" stroke-width="1.5" stroke-dasharray="3 3" vector-effect="non-scaling-stroke"/>` : ""}
      <circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="3" style="fill:var(--gold)"/></svg>`;
  };
  /* A figure tile; a number in data-count counts up when the page opens */
  AW.fig = (label, value, note, { tone = "", suffix = "", extra = "", spark = "" } = {}) => {
    const plain = typeof value === "number";
    return `<div class="fig glow ${tone}"><div class="fig-label">${label}</div>
      <div class="fig-value">${plain ? `<span data-count="${value}" data-suffix="${esc(suffix)}">${AW.n(value)}${suffix}</span>` : `<span>${value}</span>`}${extra}</div>
      <div class="fig-note">${note}</div>${spark}</div>`;
  };
  AW.ledger = (figs) => `<section class="ledger" style="--n:${figs.length}">${figs.join("")}</section>`;

  /* A ring gauge with a ring of fine ticks, for a file's score and a batch's share */
  AW.gauge = (value, max, { label = "", tone = "var(--gold)", text } = {}) => {
    const r = 50, C = 2 * Math.PI * r, f = Math.max(0, Math.min(1, value / max));
    let ticks = "";
    for (let i = 0; i < 60; i++) { const a = (i / 60) * 2 * Math.PI - Math.PI / 2, r1 = 57, r2 = i % 5 ? 59 : 60.5;
      ticks += `<line x1="${(60 + r1 * Math.cos(a)).toFixed(1)}" y1="${(60 + r1 * Math.sin(a)).toFixed(1)}" x2="${(60 + r2 * Math.cos(a)).toFixed(1)}" y2="${(60 + r2 * Math.sin(a)).toFixed(1)}" style="stroke:var(--line-3)" stroke-width="1"/>`; }
    return `<div class="gauge"><svg viewBox="0 0 120 120" aria-hidden="true">${ticks}
      <circle cx="60" cy="60" r="${r}" fill="none" style="stroke:var(--s3)" stroke-width="8"/>
      ${f > 0 ? `<circle class="arc" cx="60" cy="60" r="${r}" fill="none" stroke-width="8" stroke-linecap="round" transform="rotate(-90 60 60)"
        style="stroke:${tone};stroke-dasharray:${C.toFixed(1)};stroke-dashoffset:${(C * (1 - f)).toFixed(1)};--full:${C.toFixed(1)}"/>` : ""}</svg>
      <div class="val"><b>${text ?? value}</b><span>${label}</span></div></div>`;
  };

  /* Peer comparison: dot = estimate, band = 90% range, bright mark = similar agents' rate */
  AW.maxRate = Math.max(...D.agents.map((a) => a.high)) * 1.05;
  AW.peerBar = (a, max = AW.maxRate, big = false) => {
    const p = (v) => Math.min(100, (v / max) * 100).toFixed(2) + "%";
    const calm = a.needsReview ? "" : " calm";
    const labels = big ? `<span class="lbl" style="inset-inline-start:${p(a.estimate)};color:${a.needsReview ? "var(--risk-text)" : "var(--text)"}">الوكيل ${AW.pct(a.estimate)}</span>
      <span class="lbl down" style="inset-inline-start:${p(a.peerRate)}">المماثلون ${AW.pct(a.peerRate)}</span>` : "";
    return `<div class="peer${big ? " big" : ""}" role="img" aria-label="تقدير ${AW.pct(a.estimate)} ونطاقه ${AW.pct(a.low)} إلى ${AW.pct(a.high)}، والمماثلون ${AW.pct(a.peerRate)}"
      ${AW.tip(`${AW.pct(a.estimate)} نسبة التنبيهات عند ${a.id}\nنطاق الثقة 90%: ${AW.pct(a.low)} إلى ${AW.pct(a.high)}\nالمماثلون: ${AW.pct(a.peerRate)}`)}>
      <div class="track"></div><div class="span${calm}" style="inset-inline-start:${p(a.low)};width:calc(${p(a.high)} - ${p(a.low)})"></div>
      <div class="mark" style="inset-inline-start:${p(a.peerRate)}"></div><div class="dot${calm}" style="inset-inline-start:${p(a.estimate)}"></div>${labels}</div>`;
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
      ${rateBars([["بعد الإجراء", r.rate, bad ? "var(--risk)" : "var(--ok)"], ["الوكلاء المماثلون", r.peer, "var(--steel)"]])}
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
      ${rateBars([["قبل أول إجراء", x.before, "var(--warn)", AW.count(x.beforeFiles, AW.W.file)], ["بعده", x.after, worse ? "var(--risk)" : "var(--ok)", AW.count(x.afterFiles, AW.W.file)], ["الوكلاء المماثلون", x.peer, "var(--steel)"]])}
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

  /* ---------- motion (GSAP) ----------
     On a new screen, what is in view rises in a short stagger; what is further down waits, and its charts
     start drawing when the reader scrolls to it. A quiet render (after a decision on the page) moves nothing. */
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const G = window.gsap, ST = window.ScrollTrigger;
  if (G && ST) G.registerPlugin(ST);
  AW.countUp = (root) => {
    if (!G || still) return;
    root.querySelectorAll("[data-count]").forEach((el) => {
      const to = +el.dataset.count, suffix = el.dataset.suffix || "";
      if (!isFinite(to) || to < 10) return;
      const o = { v: 0 };
      G.to(o, { v: to, duration: 1.5, ease: "power3.out", delay: 0.15, onUpdate: () => { if (el.isConnected) el.textContent = AW.n(Math.round(o.v)) + suffix; } });
    });
  };
  AW.drawLines = (root) => root.querySelectorAll("path.draw").forEach((p) => { const len = Math.ceil(p.getTotalLength()); p.style.strokeDasharray = len; p.style.setProperty("--len", len); });
  AW.animate = (root, quiet = false) => {
    AW.drawLines(root);
    if (ST && root.id === "page") ST.getAll().forEach((t) => t.kill());
    if (quiet || still || !G) return;
    const kids = [...root.children], fold = window.innerHeight * 0.92;
    const near = kids.filter((el) => el.getBoundingClientRect().top < fold), far = kids.filter((el) => !near.includes(el));
    G.fromTo(near, { y: 26, opacity: 0 }, { y: 0, opacity: 1, duration: 0.9, ease: "expo.out", stagger: 0.07, clearProps: "transform,opacity" });
    AW.countUp(root);
    far.forEach((el) => {
      if (!ST) return;
      el.classList.add("wait-view");
      G.set(el, { opacity: 0, y: 34 });
      ST.create({ trigger: el, start: "top 92%", once: true, onEnter: () => {
        el.classList.remove("wait-view");
        G.to(el, { opacity: 1, y: 0, duration: 0.9, ease: "expo.out", clearProps: "transform,opacity" });
      } });
    });
  };
  /* everything visible at once, for print and for a full-page capture */
  AW.revealAll = () => document.querySelectorAll(".wait-view").forEach((el) => { el.classList.remove("wait-view"); el.style.opacity = ""; el.style.transform = ""; });
  window.addEventListener("beforeprint", () => AW.revealAll());
})();
