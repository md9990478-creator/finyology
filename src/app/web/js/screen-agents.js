/* Screen 03: the agents, each compared only with similar agents, and one agent's page. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;

  V.agents = (q) => {
    const show = q.get("show") || "review", type = q.get("type") || "", area = q.get("area") || "";
    const list = D.agents.filter((a) => (show === "all" || a.needsReview) && (!type || a.type === type) && (!area || a.area === area))
      .sort((a, b) => (b.needsReview - a.needsReview) || AW.ratio(b) - AW.ratio(a));
    const types = [...new Set(D.agents.map((a) => a.type))], areas = [...new Set(D.agents.map((a) => a.area))];
    const link = (k, v) => { const p = new URLSearchParams(q); v ? p.set(k, v) : p.delete(k); return "#/agents?" + p.toString(); };
    const opt = (all, cur) => ["", ...all].map((t) => `<option value="${esc(t)}" ${t === cur ? "selected" : ""}>${t || "الكل"}</option>`).join("");
    return `
    ${AW.ph({ sec: "03", kicker: "الوكلاء", title: "من يحتاج مراجعة، ولماذا",
      lede: "كل وكيل يُقارن بوكلاء من النوع نفسه في المنطقة نفسها، فلا يُظلم وكيل الريف أو المنفذ المزدحم. التوصية تحتاج تأكدًا بنسبة 95% وملفات كافية." })}
    ${show !== "all" && !type && !area ? `<section class="grid g3">${AW.needs.slice(0, 3).map((a, i) => `
      <a class="panel glow ${i ? "" : "gilt"}" href="#/agent/${a.id}" style="padding:18px 20px;gap:10px">
        <div class="spread"><span class="row" style="gap:8px"><span class="id" style="color:var(--gold-text)">${a.id}</span><span class="small muted">${esc(a.group)}</span></span><span class="tag plain">الأعلى ${i + 1}</span></div>
        <div class="row" style="align-items:baseline;gap:12px"><span style="font-family:var(--f-display);font-size:38px;font-weight:600;line-height:1.2;color:var(--risk-text)">${AW.times(a)}</span>
          <span class="small soft">نسبة تنبيهاته ${AW.pct(a.estimate)}<br>مقابل ${AW.pct(a.peerRate)} عند المماثلين</span></div>
        ${AW.peerBar(a)}
        <div class="small soft">${esc(a.why)}</div></a>`).join("")}</section>` : ""}
    <div class="spread">
      <div class="filters">
        <div class="seg" role="group" aria-label="العرض">
          <a href="${link("show", "review")}" class="${show !== "all" ? "on" : ""}">يحتاجون مراجعة<span class="c">${AW.needs.length}</span></a>
          <a href="${link("show", "all")}" class="${show === "all" ? "on" : ""}">كل الوكلاء<span class="c">${D.agents.length}</span></a></div>
        <label>النوع <select data-nav="type">${opt(types, type)}</select></label>
        <label>المنطقة <select data-nav="area">${opt(areas, area)}</select></label>
      </div>
      <div class="legend"><span><i style="background:var(--risk);border-radius:50%"></i>تقدير الوكيل</span><span><i style="background:var(--risk-wash);border:1px solid var(--risk-line)"></i>نطاق الثقة 90%</span><span><i style="background:var(--text);width:3px"></i>المماثلون</span></div>
    </div>
    ${AW.panel("", `<div class="scroll-x"><table>
      <thead><tr><th>الوكيل</th><th>النوع والمنطقة</th><th>الملفات</th><th>نسبة التنبيهات</th><th>المماثلون</th><th>الفرق</th><th style="min-width:220px">المقارنة</th><th>التوصية</th></tr></thead>
      <tbody>${list.map((a) => `
        <tr class="row-link" data-href="#/agent/${a.id}">
          <td>${AW.agentLink(a.id)}</td><td class="nowrap soft">${esc(a.group)}</td>
          <td class="num">${AW.n(a.files)}</td><td class="num nowrap" style="${a.needsReview ? "color:var(--risk-text);font-weight:600" : ""}">${AW.pct(a.estimate)}</td>
          <td class="num muted">${AW.pct(a.peerRate)}</td><td><span class="times">${a.needsReview ? AW.times(a) : ""}</span></td>
          <td>${AW.peerBar(a)}</td>
          <td>${a.needsReview ? `<span class="tag risk">${esc(a.why)}</span>` : a.enough ? '<span class="tag ok">ضمن المماثلين</span>' : '<span class="tag plain">ملفاته قليلة</span>'}</td></tr>`).join("")
        || `<tr><td colspan="8" class="muted" style="padding:28px;text-align:center">لا يوجد وكلاء بهذه الشروط.</td></tr>`}</tbody></table></div>`,
      { flush: true, foot: `${AW.count(list.length, AW.W.agent)} في هذا العرض. التوصية ليست عقوبة: هي اقتراح بمراجعة ملفات الوكيل.` })}`;
  };

  V.agent = (id) => {
    const a = AW.agents[id];
    if (!a) return V.missing("الوكيل");
    const files = Object.values(D.files).filter((f) => f.agent === id && f.score > 0).sort((x, y) => y.score - x.score || x.when.localeCompare(y.when));
    const cases = AW.allCases().filter((c) => c.agent === id);
    const total = a.checks.reduce((s, c) => s + c.n, 0) || 1;
    const stamp = a.needsReview ? AW.stamp("يحتاج مراجعة", "", "توصية") : a.enough ? AW.stamp("ضمن المماثلين", "ok") : AW.stamp("ملفاته قليلة", "ink");
    return `
    ${AW.ph({ crumbs: [["الوكلاء", "#/agents"], [id]], sec: "03", kicker: `${esc(a.group)}<span class="dot"></span><span class="mute">${a.outlets.length === 1 ? "منفذ واحد" : AW.count(a.outlets.length, AW.W.outlet)}</span>`,
      title: `${esc(a.type)} <span class="id gold-text" style="font-size:28px">${id}</span>`,
      lede: a.needsReview ? `ننصح بمراجعة ملفاته: <span class="hl">${esc(a.why)}</span>، بنسبة ${AW.pct(a.estimate)} مقابل ${AW.pct(a.peerRate)} عند ${AW.count(a.peers, AW.W.agent)} مماثلين. هذه توصية وليست عقوبة.`
        : "لا يحتاج مراجعة الآن: نسبته قريبة من الوكلاء المماثلين.", aside: stamp })}
    ${AW.ledger([
      AW.fig("ملفات الوكيل", a.files, `منذ اعتماده في ${AW.date(a.approved)}`),
      AW.fig("عليها تنبيه", a.flagged, `من ${AW.count(a.files, AW.W.file)}`, { tone: a.needsReview ? "risk" : "" }),
      AW.fig("نسبة التنبيهات عنده", AW.pct(a.estimate), `المماثلون ${AW.pct(a.peerRate)} · الفرق ${a.needsReview ? AW.times(a) : "—"}`),
      AW.fig("درجة التأكد أنه أعلى", a.enough ? AW.pct(a.probWorse, 0) : "—", a.enough ? "ننصح بالمراجعة من 95% فأكثر" : "ملفاته قليلة، فلا نحكم عليه"),
    ])}
    <div class="split">
      <div class="main">
        ${AW.panel("مقارنته بالوكلاء المماثلين", `<div style="padding:26px 10px 22px">${AW.peerBar(a, Math.max(a.high, a.peerRate) * 1.25, true)}</div>
          <p class="small muted">النقطة تقدير نسبة التنبيهات عند الوكيل، والشريط حولها نطاق الثقة 90%، والخط الأسود نسبة ${AW.count(a.peers, AW.W.agent)} من النوع والمنطقة نفسيهما.</p>`)}
        ${AW.afterActionCard(a)}
        ${AW.panel("ملفاته شهريًا", `<div class="legend"><span><i style="background:var(--col)"></i>كل الملفات</span><span><i style="background:var(--risk)"></i>عليها تنبيه</span></div>${AW.chart.monthly(a.monthly)}`)}
        ${AW.panel("ما وجدته الفحوص في ملفاته", `<table>
          <thead><tr><th>الفحص</th><th>البند</th><th>الملفات</th><th style="width:28%"></th></tr></thead>
          <tbody>${a.checks.map((c) => `<tr><td>${esc(AW.checks[c.code].title)} ${a.repeated.includes(c.code) ? '<span class="tag risk">متكررة</span>' : ""}</td>
            <td>${AW.clauses(AW.checks[c.code].clause)}</td><td class="num">${c.n}</td>
            <td><div class="bar-row" style="grid-template-columns:1fr"><div class="b"><span style="width:${(c.n / total) * 100}%;background:var(--risk)"></span></div></div></td></tr>`).join("")
            || '<tr><td colspan="4" class="muted">لم تجد الفحوص شيئًا في ملفاته.</td></tr>'}</tbody></table>`, { flush: true })}
        ${AW.panel("ملفات عليها تنبيه", `<div class="scroll-x"><table>
          <thead><tr><th>الملف</th><th>التاريخ</th><th>الخدمة</th><th>السبب الأول</th><th>النقاط</th><th>المراجعة</th></tr></thead>
          <tbody>${files.slice(0, 25).map((f) => `<tr class="row-link" data-href="#/file/${f.id}"><td>${AW.fileLink(f.id)}</td><td class="nowrap small">${AW.date(f.when)}</td>
            <td class="small soft">${esc(f.product)}</td><td>${esc(f.alerts[0].title)}</td><td>${AW.pts(f.score)}</td>
            <td>${f.review ? AW.outcomeTag(f.review.code) : '<span class="muted small">لم يُراجَع</span>'}</td></tr>`).join("")
            || '<tr><td colspan="6" class="muted">لا ملفات عليها تنبيه.</td></tr>'}</tbody></table></div>`,
          { flush: true, n: AW.count(files.length, AW.W.file), foot: files.length > 25 ? `أعلى 25 ملفًا نقاطًا من ${files.length}.` : "" })}
      </div>
      <aside class="side">
        ${AW.panel("العقد والخدمات", `<dl class="facts">
          <dt>النوع والمنطقة</dt><dd>${esc(a.group)}</dd><dt>تاريخ الاعتماد</dt><dd>${AW.date(a.approved)}</dd>
          <dt>نهاية العقد</dt><dd>${AW.date(a.contractEnd)}</dd><dt>شكاوى</dt><dd class="num">${a.complaints}</dd>
          <dt>حسابات ثبت احتيالها لاحقًا</dt><dd class="num" style="${a.laterFraud ? "color:var(--risk-text);font-weight:700" : ""}">${a.laterFraud}</dd></dl>
          <div class="stack" style="gap:6px"><span class="small muted">الخدمات المسموح بها ${AW.clauses("7-4")}</span><div class="row" style="gap:6px">${a.allowed.map((s) => `<span class="tag plain">${esc(s)}</span>`).join("")}</div></div>`)}
        ${AW.panel("المنافذ وساعات العمل", a.outlets.map((o) => `<div class="stack" style="gap:2px;padding-bottom:10px;border-bottom:1px solid var(--line)">
            <div class="spread"><span class="id">${o.id}</span><span class="small">${esc(o.gov)} · ${esc(o.area)}${o.mobile ? " · وحدة متنقلة" : ""}</span></div>
            <div class="small muted">${o.days.join("، ")} · <span class="ltr">${o.open}–${o.close}</span></div></div>`).join(""), { aside: AW.clauses("10-16") })}
        ${AW.panel("حالات المتابعة", cases.length ? cases.slice(0, 8).map((c) => `<a href="#/case/${c.id}" class="spread small" style="padding:4px 0">
            <span class="id">${c.id}</span><span class="soft">${esc(AW.ACTIONS[c.action]).split(" ")[0]}</span><span class="tag ${c.status === "closed" ? "plain" : c.status === "second_review" ? "amber" : "risk"}">${AW.STATUS[c.status]}</span></a>`).join("")
            + (cases.length > 8 ? `<a class="more" href="#/cases">و${AW.count(cases.length - 8, AW.W.case)} أخرى</a>` : "") : '<p class="small muted">لا حالات.</p>', { n: cases.length ? String(cases.length) : "" })}
      </aside>
    </div>`;
  };
})();
