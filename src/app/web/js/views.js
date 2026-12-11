/* Screens: overview, agents, one agent, one file, a link group, the weekly audit plan. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = (AW.views = {});
  const MAXRATE = Math.max(...D.agents.map((a) => a.high)) * 1.05;
  const needs = D.agents.filter((a) => a.needsReview);
  const planRows = (rows, short) => rows.map((r, i) => `
    <tr class="row-link" data-href="#/file/${r.file}">
      <td class="muted num">${i + 1}</td><td>${AW.routeTag(r.route)}</td><td>${AW.fileLink(r.file)}</td>
      <td>${AW.agentLink(r.agent)}</td><td style="min-width:240px">${esc(short ? r.why.split(" | ")[0] : r.why)}</td>
      <td class="nowrap">${r.points ? `<span class="pts ${AW.ptsClass(r.points)}">${r.points}</span>` : '<span class="muted">—</span>'}</td>
      <td>${AW.outcomeTag(r.outcome)}</td></tr>`).join("");
  const planHead = `<tr><th>#</th><th>المسار</th><th>الملف</th><th>الوكيل</th><th>السبب</th><th>النقاط</th><th>قرار المراجِع <span class="muted">(محاكاة)</span></th></tr>`;
  const shortHead = `<tr><th>الملف</th><th>السبب</th><th>النقاط</th><th>قرار المراجِع</th></tr>`;
  const shortRows = (rows) => rows.map((r) => `
    <tr class="row-link" data-href="#/file/${r.file}">
      <td class="nowrap">${AW.fileLink(r.file)}<div class="small muted">${AW.id(r.agent)}</div></td>
      <td>${esc(r.why.split(" | ")[0])}</td>
      <td>${r.points ? `<span class="pts ${AW.ptsClass(r.points)}">${r.points}</span>` : '<span class="muted">—</span>'}</td>
      <td>${AW.outcomeTag(r.outcome)}</td></tr>`).join("");

  V.overview = () => {
    const m = D.meta, plan = D.plans[D.plans.length - 1];
    const ranked = plan.rows.filter((r) => r.route === "ranked");
    const ev = m.evaluation || {};
    const saved = (ev.hoursSaved || []).find((r) => +r["minutes per review (assumption)"] === 20);
    const lv = m.levels, flaggedAll = lv.low + lv.mid + lv.high;
    const C = 2 * Math.PI * 44;
    let acc = 0;
    const parts = [["منخفضة · نقطة واحدة", lv.low, "#4F8CFF"], ["متوسطة · 2 إلى 3 نقاط", lv.mid, "#FBBF24"], ["عالية · 4 نقاط فأكثر", lv.high, "#F87171"]];
    const arcs = parts.map(([, v, c]) => { const len = (v / flaggedAll) * C; const s = `<circle cx="60" cy="60" r="44" fill="none" stroke="${c}" stroke-width="16" stroke-dasharray="${len.toFixed(1)} ${(C - len).toFixed(1)}" stroke-dashoffset="${(-acc).toFixed(1)}" transform="rotate(-90 60 60)"/>`; acc += len; return s; }).join("");
    const openCases = AW.allCases().filter((c) => c.status !== "closed").length;
    return `
    <section class="hero">
      ${AW.heroArt()}
      <div class="kicker">مركز المراقبة · الأسبوع ${plan.week} · ${AW.weekRange(plan.end)}</div>
      <h1>جودة «اعرف عميلك» لدى الوكلاء المصرفيين</h1>
      <p class="lede">تفحص المنصة كل ملف يرسله الوكلاء وفق بنود منشور البنك المركزي، وترتّب ما يستحق المراجعة، وتشرح السبب. القرار للمراجِع.</p>
      <div class="status"><span class="pill"><i></i>آخر تشغيل للفحوص ${AW.date(plan.end)} · 18:00</span><span class="pill">${AW.count(m.reviews, AW.W.review)} على ${AW.count(D.plans.length, AW.W.week)}</span><span class="pill">بيانات اصطناعية</span></div>
      <div class="row" style="margin-top:6px"><a class="btn gold" href="#/upload">${AW.icon("upload", 18)} رفع دفعة ملفات جديدة</a>
        <a class="btn ghost" href="#/plan/${plan.week}">${AW.icon("plan", 18)} خطة مراجعة هذا الأسبوع</a></div>
    </section>
    <section class="figures">
      ${AW.figureSpark("ملفات استلمها البنك", AW.n(m.files), "من يناير إلى يونيو 2027", "#4F8CFF", D.weekly.map((w) => w.files))}
      ${AW.figureSpark("ملفات عليها تنبيه", AW.n(m.flaggedFiles), "لكل تنبيه سببه وبنده من المنشور", "#FBBF24", D.weekly.map((w) => w.flagged))}
      ${AW.figureSpark("وكلاء يحتاجون مراجعة", m.needReview, "مقارنة بوكلاء من نفس النوع والمنطقة", "#F87171", needs.map((a) => a.estimate).sort(), `<small>من ${m.agents}</small>`)}
      ${AW.figureSpark("مشكلات اكتشفها المراجعون", m.problemsFound, `من ${AW.count(m.reviews, AW.W.review)} (قرارات محاكاة)`, "#34D399", D.weekly.map((w) => w.found))}
    </section>
    <section class="actions">
      <a class="action" href="#/plan/${plan.week}"><span class="ic" style="background:var(--brand-soft);color:#7FA8FF">${AW.icon("plan", 22)}</span>
        <span class="stack" style="gap:0"><span class="t">راجع خطة هذا الأسبوع</span><span class="d">${AW.count(plan.rows.length, AW.W.file)} مختارة للمراجعة</span></span><span class="go">←</span></a>
      <a class="action" href="#/agents"><span class="ic" style="background:var(--risk-soft);color:var(--risk)">${AW.icon("agents", 22)}</span>
        <span class="stack" style="gap:0"><span class="t">وكلاء يحتاجون مراجعة</span><span class="d">${needs.length} من ${AW.count(m.agents, AW.W.agent)}</span></span><span class="go">←</span></a>
      <a class="action" href="#/cases"><span class="ic" style="background:var(--amber-soft);color:var(--amber)">${AW.icon("cases", 22)}</span>
        <span class="stack" style="gap:0"><span class="t">حالات المتابعة المفتوحة</span><span class="d">${AW.count(openCases, AW.W.case)} تنتظر إجراءً</span></span><span class="go">←</span></a>
    </section>
    <section class="grid-3">
      <div class="card stack" style="gap:14px"><h3 style="margin:0">خطورة الملفات التي عليها تنبيه</h3>
        <div class="donut-row"><svg viewBox="0 0 120 120" width="150" height="150" role="img" aria-label="توزيع الملفات حسب الخطورة"><circle cx="60" cy="60" r="44" fill="none" stroke="#17243F" stroke-width="16"/>${arcs}
          <text x="60" y="58" text-anchor="middle" font-family="Alexandria" font-size="22" fill="#fff" font-weight="600">${AW.n(flaggedAll)}</text><text x="60" y="76" text-anchor="middle" font-size="10" fill="#8C9BB8">${AW.noun(flaggedAll, AW.W.file)}</text></svg>
          <div class="legend-list">${parts.map(([l, v, c]) => `<div><i style="background:${c}"></i><span>${l}</span><b>${AW.n(v)}</b></div>`).join("")}</div></div>
        <span class="small muted">و${AW.count(lv.clean, AW.W.file)} سليمًا بلا أي تنبيه.</span></div>
      <div class="card stack" style="gap:4px"><div class="spread"><h3 style="margin:0">وكلاء يحتاجون مراجعة</h3><a class="more" href="#/agents">الكل (${needs.length})</a></div>
        ${needs.slice(0, 5).map((a) => `<a href="#/agent/${a.id}" class="stack" style="gap:6px;padding:9px 0;border-bottom:1px solid var(--rule-2)">
          <span class="spread"><span>${AW.id(a.id)} <span class="small muted">${esc(a.group)}</span></span><span class="times">${AW.times(a)}</span></span>
          <span style="position:relative;height:6px;background:#17243F;border-radius:4px;display:block"><span style="position:absolute;right:0;top:0;bottom:0;width:${Math.min(100, (a.estimate / needs[0].estimate) * 100)}%;background:linear-gradient(90deg,#F87171,#FBBF24);border-radius:4px"></span>
          <span style="position:absolute;top:-3px;bottom:-3px;width:2px;background:#34D399;right:${Math.min(100, (a.peerRate / needs[0].estimate) * 100)}%"></span></span></a>`).join("")}
        <span class="small muted" style="margin-top:6px">«×13»: نسبة التنبيهات 13 ضعف الوكلاء المماثلين (الخط الأخضر).</span></div>
      <div class="card stack" style="gap:12px"><h3 style="margin:0">التوزيع الجغرافي</h3>${AW.chart.tiles(D.governorates)}</div>
    </section>
    <div class="cols">
      <section class="col-main">
        <div class="section-head"><h2>أهم ملفات هذا الأسبوع</h2><a class="more" href="#/plan/${plan.week}">كل الخانات الـ${plan.rows.length} ←</a></div>
        <div class="card flush scroll-x"><table><thead>${shortHead}</thead><tbody>${shortRows(ranked.slice(0, 7))}</tbody></table></div>
        <div class="card">
          <div class="spread"><h3>التنبيهات والمشكلات المكتشفة كل أسبوع</h3>
            <div class="legend"><span><i style="background:#4F8CFF"></i>ملفات عليها تنبيه</span><span><i style="background:#E2C277"></i>مشكلات اكتشفها المراجعون (محاكاة)</span></div></div>
          ${AW.chart.weekly(D.weekly)}
          <p class="small muted">تنبيهات المستندات لا تظهر إلا بعد مرور 30 يوم عمل (بند 10-11)، لذلك تبدو الأسابيع الأخيرة أهدأ.</p>
        </div>
      </section>
    </div>
    ${ev.methods ? `
    <section class="card" style="display:flex;flex-wrap:wrap;gap:36px;align-items:flex-start">
      <div style="flex:1 1 300px" class="stack">
        <div class="kicker" style="color:var(--teal)">هل تنفع المنصة؟</div>
        <h2>بنفس عدد المراجعات (625)، كم مشكلة اكتشفت كل طريقة؟</h2>
        <p class="small muted">اختبار على بيانات اصطناعية فيها مشكلات مزروعة، وليس دقة حقيقية.</p>
      </div>
      <div style="flex:2 1 420px">${AW.chart.methods(ev.methods)}</div>
      ${saved ? `<div style="flex:1 1 200px" class="stack"><div class="value num" style="font-size:38px">≈${AW.n(Math.round(saved["hours saved"] / 100) * 100)}</div>
        <div class="small muted">ساعة مراجعة موفَّرة في ستة أشهر مقارنة بالمراجعة العشوائية. تقدير بفرض 20 دقيقة للمراجعة الواحدة.</div></div>` : ""}
    </section>` : ""}
    <section class="stack">
      <div class="section-head"><h2>ملفات مرتبطة ببعضها</h2><span class="small muted">عملاء لا صلة بينهم يشتركون في هاتف أو عنوان أو رقم قومي</span></div>
      <div class="grid-3">${D.links.map((g) => `
        <a class="card stack" href="#/group/${g.id}" style="gap:6px">
          <div class="spread"><span class="id" style="font-size:14px">${g.id}</span>${g.nodes.some((n) => n.kind === "fraud" || n.fraud) ? '<span class="tag risk">فيها حسابات ثبت احتيالها</span>' : ""}</div>
          <div class="small">${AW.count(g.files, AW.W.file)} · ${AW.count(g.families, AW.W.family)} · ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}</div>
          <div class="small muted">${g.agents.join("، ")}</div></a>`).join("")}</div>
    </section>`;
  };

  V.agents = (q) => {
    const show = q.get("show") || "review", type = q.get("type") || "", area = q.get("area") || "";
    let list = D.agents.filter((a) => (show === "all" || a.needsReview) && (!type || a.type === type) && (!area || a.area === area));
    const types = [...new Set(D.agents.map((a) => a.type))], areas = [...new Set(D.agents.map((a) => a.area))];
    const link = (k, v) => { const p = new URLSearchParams(q); v ? p.set(k, v) : p.delete(k); return "#/agents?" + p.toString(); };
    return `
    <div class="head"><div>
      <div class="kicker">الوكلاء</div>
      <h1>من يحتاج مراجعة، ولماذا</h1>
      <p class="lede">كل وكيل يُقارن بوكلاء من نفس النوع في نفس المنطقة، فلا يُظلم وكيل الريف أو المنفذ المزدحم.</p></div></div>
    <div class="row">
      <div class="seg" role="group" aria-label="العرض">
        <a href="${link("show", "review")}" class="${show !== "all" ? "on" : ""}">يحتاجون مراجعة (${needs.length})</a>
        <a href="${link("show", "all")}" class="${show === "all" ? "on" : ""}">كل الوكلاء (${D.agents.length})</a>
      </div>
      <label class="small muted">النوع <select data-nav="type">${["", ...types].map((t) => `<option value="${esc(t)}" ${t === type ? "selected" : ""}>${t || "الكل"}</option>`).join("")}</select></label>
      <label class="small muted">المنطقة <select data-nav="area">${["", ...areas].map((t) => `<option value="${esc(t)}" ${t === area ? "selected" : ""}>${t || "الكل"}</option>`).join("")}</select></label>
      <span class="legend" style="margin-right:auto"><span><i style="background:#F87171;border-radius:50%"></i>الوكيل</span><span><i style="background:rgba(248,113,113,.35)"></i>نطاق الثقة</span><span><i style="background:#34D399;width:3px"></i>المماثلون</span></span>
    </div>
    <div class="card flush scroll-x"><table>
      <thead><tr><th>الوكيل</th><th>النوع والمنطقة</th><th>الملفات</th><th>نسبة التنبيهات</th><th>المماثلون</th><th>الفرق</th><th style="min-width:200px">المقارنة</th><th>السبب</th></tr></thead>
      <tbody>${list.map((a) => `
        <tr class="row-link" data-href="#/agent/${a.id}">
          <td>${AW.agentLink(a.id)}</td><td class="nowrap">${esc(a.group)}</td>
          <td class="num">${AW.n(a.files)}</td><td class="num nowrap" style="${a.needsReview ? "color:var(--risk)" : ""}">${AW.pct(a.estimate)}</td>
          <td class="num muted">${AW.pct(a.peerRate)}</td><td><span class="times">${a.needsReview ? AW.times(a) : ""}</span></td>
          <td>${AW.peerBar(a, MAXRATE)}</td>
          <td>${a.needsReview ? `<span class="tag risk">${esc(a.why)}</span>` : '<span class="tag ok">ضمن المماثلين</span>'}</td></tr>`).join("") || `<tr><td colspan="8" class="muted">لا يوجد وكلاء بهذه الشروط.</td></tr>`}</tbody></table></div>`;
  };

  V.agent = (id) => {
    const a = AW.agents[id];
    if (!a) return V.missing("الوكيل");
    const files = Object.values(D.files).filter((f) => f.agent === id && f.score > 0).sort((x, y) => y.score - x.score || x.when.localeCompare(y.when));
    const cases = AW.allCases().filter((c) => c.agent === id);
    const total = a.checks.reduce((s, c) => s + c.n, 0) || 1;
    return `
    <div class="crumbs"><a href="#/agents">الوكلاء</a><span>‹</span><span class="id">${id}</span></div>
    <div class="head"><div>
      <div class="kicker">${esc(a.group)} · ${a.outlets.length === 1 ? "منفذ واحد" : AW.count(a.outlets.length, AW.W.outlet)}</div>
      <h1>${esc(a.type)} <span class="id" style="font-size:28px">${id}</span></h1>
      <p class="lede">${a.needsReview ? `ننصح بمراجعته: ${esc(a.why)}. هذه توصية وليست عقوبة.` : "لا يحتاج مراجعة الآن: نسبته قريبة من الوكلاء المماثلين."}</p></div>
      ${a.needsReview ? '<span class="tag risk" style="font-size:13px;padding:4px 12px">يحتاج مراجعة</span>' : '<span class="tag ok" style="font-size:13px;padding:4px 12px">ضمن المماثلين</span>'}
    </div>
    <section class="figures">
      ${AW.figure("ملفات الوكيل", AW.n(a.files), `منذ اعتماده في ${AW.date(a.approved)}`)}
      ${AW.figure("عليها تنبيه", a.flagged, `من ${AW.count(a.files, AW.W.file)}`)}
      ${AW.figure("نسبة التنبيهات عنده", AW.pct(a.estimate), `المماثلون: ${AW.pct(a.peerRate)} · عدد المماثلين ${a.peers}`)}
      ${AW.figure("درجة التأكد أنه أعلى", a.enough ? AW.pct(a.probWorse, 0) : "—", a.enough ? "ننصح بالمراجعة من 95% فأكثر" : "ملفاته قليلة، فلا نحكم عليه")}
    </section>
    <div class="cols">
      <section class="col-main">
        <div class="card stack">
          <h3>مقارنته بالوكلاء المماثلين</h3>
          <div style="padding:8px 0">${AW.peerBar(a, MAXRATE)}</div>
          <div class="legend"><span><i style="background:#F87171;border-radius:50%"></i>الوكيل: ${AW.pct(a.estimate)}</span><span><i style="background:rgba(248,113,113,.35)"></i>بين ${AW.pct(a.low)} و${AW.pct(a.high)}</span><span><i style="background:#34D399;width:3px"></i>المماثلون: ${AW.pct(a.peerRate)}</span></div>
        </div>
        ${AW.afterActionCard(a)}
        <div class="card"><div class="spread"><h3>ملفاته شهريًا</h3><div class="legend"><span><i style="background:#24365C"></i>كل الملفات</span><span><i style="background:#F87171"></i>عليها تنبيه</span></div></div>${AW.chart.monthly(a.monthly)}</div>
        <div class="card flush scroll-x"><table>
          <thead><tr><th>ما وجدته الفحوص</th><th>البند</th><th>الملفات</th><th style="width:30%"></th></tr></thead>
          <tbody>${a.checks.map((c) => `<tr><td>${esc(AW.checks[c.code].title)} ${a.repeated.includes(c.code) ? '<span class="tag risk">متكررة</span>' : ""}</td>
            <td>${AW.clauses(AW.checks[c.code].clause)}</td><td class="num">${c.n}</td>
            <td><div class="bar-row" style="grid-template-columns:1fr"><div class="b"><span style="width:${(c.n / total) * 100}%;background:var(--risk)"></span></div></div></td></tr>`).join("") || '<tr><td colspan="4" class="muted">لم تجد الفحوص شيئًا في ملفاته.</td></tr>'}</tbody></table></div>
        <div class="section-head"><h2>ملفات عليها تنبيه</h2><span class="small muted">${AW.count(files.length, AW.W.file)}، الأعلى نقاطًا أولًا</span></div>
        <div class="card flush scroll-x"><table>
          <thead><tr><th>الملف</th><th>التاريخ</th><th>الخدمة</th><th>السبب الأول</th><th>النقاط</th><th>المراجعة</th></tr></thead>
          <tbody>${files.slice(0, 25).map((f) => `<tr class="row-link" data-href="#/file/${f.id}"><td>${AW.fileLink(f.id)}</td><td class="nowrap small">${AW.date(f.when)}</td>
            <td class="small">${esc(f.product)}</td><td>${esc(f.alerts[0].title)}</td><td><span class="pts ${AW.ptsClass(f.score)}">${f.score}</span></td>
            <td>${f.review ? AW.outcomeTag(f.review.code) : '<span class="muted small">لم يُراجَع</span>'}</td></tr>`).join("") || '<tr><td colspan="6" class="muted">لا ملفات عليها تنبيه.</td></tr>'}</tbody></table></div>
      </section>
      <aside class="col-side">
        <div class="card"><h3>العقد والخدمات</h3><dl class="facts">
          <dt>النوع والمنطقة</dt><dd>${esc(a.group)}</dd><dt>تاريخ الاعتماد</dt><dd>${AW.date(a.approved)}</dd>
          <dt>نهاية العقد</dt><dd>${AW.date(a.contractEnd)}</dd><dt>الخدمات المسموح بها (بند 7-4)</dt><dd>${a.allowed.map(esc).join("، ")}</dd>
          <dt>شكاوى</dt><dd class="num">${a.complaints}</dd><dt>حسابات ثبت احتيالها لاحقًا</dt><dd class="num">${a.laterFraud}</dd></dl></div>
        <div class="card stack"><h3>المنافذ وساعات العمل (بند 10-16)</h3>
          ${a.outlets.map((o) => `<div class="stack" style="gap:2px;padding-bottom:8px;border-bottom:1px solid var(--rule-2)"><div class="spread"><span class="id">${o.id}</span><span class="small">${esc(o.gov)} · ${esc(o.area)}${o.mobile ? " · وحدة متنقلة" : ""}</span></div>
            <div class="small muted">${o.days.join("، ")} · <span class="ltr">${o.open}–${o.close}</span></div></div>`).join("")}</div>
        <div class="card stack"><h3>حالات المتابعة</h3>
          ${cases.length ? cases.slice(0, 8).map((c) => `<a href="#/case/${c.id}" class="spread small"><span class="id">${c.id}</span><span>${esc(AW.ACTIONS[c.action])}</span><span class="tag ${c.status === "closed" ? "plain" : c.status === "second_review" ? "amber" : "risk"}">${AW.STATUS[c.status]}</span></a>`).join("") : '<p class="small muted">لا حالات.</p>'}</div>
      </aside>
    </div>`;
  };

  V.file = (id) => {
    const f = D.files[id];
    if (!f) return V.missing("الملف");
    const a = AW.agents[f.agent], g = f.group ? AW.links[f.group] : null;
    const c = AW.allCases().find((x) => x.file === id);
    const docs = f.docs.map((d) => {
      const max = Math.max(d.days, 30) * 1.15, w = (d.days / max) * 100;
      const tone = d.status === "ok" ? "var(--teal)" : d.status === "waiting" ? "var(--ink-3)" : "var(--risk)";
      const label = { ok: "وصل في الموعد", late: "وصل متأخرًا", overdue: "لم يصل وتجاوز الموعد", waiting: "لم يصل، والموعد لم يحن" }[d.status];
      return `<div class="doc"><span>${esc(d.type)}</span><span class="small" style="color:${tone}">${label}</span>
        <div class="bar"><span style="width:${w}%;background:${tone}"></span><em style="left:${(30 / max) * 100}%" title="الحد: 30 يوم عمل"></em></div>
        <span class="small muted">${d.received ? `وصل ${AW.date(d.received)} بعد ${AW.count(d.days, AW.W.workday)}` : `${AW.count(d.days, AW.W.workday)} حتى ${AW.date(D.meta.dataDate)}`}</span><span class="small muted">الموعد ${AW.date(d.due)}</span></div>`;
    }).join("");
    return `
    <div class="crumbs"><a href="#/agents">الوكلاء</a><span>‹</span>${AW.agentLink(f.agent)}<span>‹</span><span class="id">${id}</span></div>
    <div class="head"><div>
      <div class="kicker">ملف عميل · ${esc(f.product)}${f.batch ? ` · من الدفعة <span class="ltr">${esc(f.batch)}</span>` : ""}</div>
      <h1>${f.alerts.length ? esc(f.alerts[0].title) : "لا تنبيهات على هذا الملف"}</h1>
      <p class="lede">قدّمه الوكيل ${AW.agentLink(f.agent)} (${esc(a.group)}) في المنفذ ${AW.id(f.outlet)}، ${esc(f.gov)}، يوم ${f.day} ${AW.date(f.when)} الساعة <span class="ltr">${f.when.slice(11)}</span>.</p></div>
      <div class="stack" style="align-items:center;gap:0"><div class="num" style="font-size:52px;line-height:1;font-weight:600;color:${f.score >= 4 ? "var(--risk)" : "var(--ink)"}">${f.score}</div><div class="small muted">نقاط الأدلة</div></div>
    </div>
    <div class="cols">
      <section class="col-main">
        <div class="card"><div class="spread"><h3>لماذا هذا الملف</h3><span class="small muted">كل سبب مربوط ببند من المنشور. النقاط أوزان تجريبية يتفق عليها البنك.</span></div>
          ${f.alerts.map((x) => `<div class="alert"><div class="score ${AW.ptsClass(x.points)}">${x.points}</div>
            <div class="stack" style="gap:2px"><div class="title">${esc(x.title)}</div><div class="detail">${AW.linkIds(esc(x.detail))}</div></div><div>${AW.clauses(x.clause)}</div></div>`).join("") ||
            '<p class="muted">لم تجد الفحوص شيئًا. وصل هذا الملف إلى خطة المراجعة عبر التغطية أو الاختيار العشوائي.</p>'}
        </div>
        <div class="card"><div class="spread"><h3>المستندات المطلوبة لهذه الخدمة</h3>${AW.clauses("10-11")}</div>${docs}</div>
        ${g ? `<div class="card"><div class="spread"><h3>روابط هذا الملف · المجموعة ${g.id.replace("B:", "")}</h3><a class="more small" href="#/group/${g.id}">فتح المجموعة ←</a></div>
          <p class="small muted">${AW.count(g.files, AW.W.file)} لـ${AW.count(g.families, AW.W.family)} لدى ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}. اضغط على ملف لفتحه.</p>${AW.chart.graph(g, id)}</div>` : ""}
      </section>
      <aside class="col-side">
        <div class="card"><h3>العميل</h3><dl class="facts">
          <dt>رقم العميل</dt><dd class="id">${f.customer}</dd><dt>الرقم القومي</dt><dd class="id">${f.nid}</dd>
          <dt>النوع والعمر</dt><dd>${f.gender} · ${f.age ? AW.count(f.age, AW.W.year) : "العمر غير معروف"}</dd><dt>الهاتف</dt><dd class="ltr">${f.phone}</dd>
          <dt>من قدّم الملف</dt><dd>${f.proxy ? '<span class="tag risk">وكيل بتوكيل</span>' : "صاحب الحساب"}</dd></dl>
          <p class="small muted" style="margin-top:10px">بيانات اصطناعية. لا يُعرض الرقم القومي كاملًا أبدًا.</p></div>
        <div class="card"><h3>التحقق من الهوية</h3><dl class="facts"><dt>الطريقة</dt><dd>${esc(f.route)}</dd><dt>النتيجة</dt><dd>${esc(f.result)}</dd></dl></div>
        <div class="card"><h3>المنفذ</h3><dl class="facts"><dt>المنفذ</dt><dd class="id">${f.outlet}</dd><dt>المكان</dt><dd>${esc(f.gov)} · ${esc(f.area)}${f.mobile ? " · وحدة متنقلة" : ""}</dd><dt>أيام العقد وساعاته</dt><dd>${esc(f.hours.split(" · ")[0])} · <span class="ltr">${esc(f.hours.split(" · ")[1] || "")}</span></dd></dl></div>
        <div class="card stack"><h3>المراجعة</h3>
          ${f.review ? `<div class="spread"><span>الأسبوع ${f.review.week} · ${esc(f.review.route)}</span>${AW.outcomeTag(f.review.code)}</div><p class="small muted">قرار مراجِع محاكى من البيانات الاصطناعية.</p>` : '<p class="small muted">لم يُراجَع هذا الملف بعد.</p>'}
          ${c ? `<a class="btn ghost" href="#/case/${c.id}">حالة المتابعة ${c.id}</a>` : `<button class="btn ghost" type="button" data-action="open-case" data-file="${id}">فتح حالة متابعة</button>`}
        </div>
      </aside>
    </div>`;
  };

  V.group = (id) => {
    const g = AW.links[id];
    if (!g) return V.missing("المجموعة");
    const files = g.nodes.filter((n) => n.kind === "file");
    return `
    <div class="crumbs"><a href="#/">نظرة عامة</a><span>‹</span><span class="id">${id}</span></div>
    <div class="head"><div><div class="kicker">روابط بين الملفات · بند 7-7</div><h1>المجموعة <span class="id" style="font-size:28px">${id.replace("B:", "")}</span></h1>
      <p class="lede">${AW.count(g.files, AW.W.file)} لـ${AW.count(g.families, AW.W.family)} لا صلة بينها، يجمعها هاتف أو عنوان أو رقم قومي مشترك، لدى ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}. الروابط داخل العائلة الواحدة مستبعدة، وجهاز الوكيل نفسه ليس علامة خطر.</p></div></div>
    <div class="card">${AW.chart.graph(g, null)}</div>
    <div class="card flush scroll-x"><table><thead><tr><th>الملف</th><th>الوكيل</th><th>العائلة</th><th>النقاط</th><th>السبب الأول</th></tr></thead>
      <tbody>${files.map((n) => { const f = D.files[n.id]; return `<tr class="row-link" data-href="#/file/${n.id}"><td>${AW.fileLink(n.id)}</td><td>${AW.agentLink(n.agent)}</td><td class="id">${esc(n.family)}</td>
        <td><span class="pts ${AW.ptsClass(n.score)}">${n.score}</span></td><td>${f && f.alerts[0] ? esc(f.alerts[0].title) : "—"}</td></tr>`; }).join("")}</tbody></table></div>`;
  };

  V.plan = (week) => {
    const w = Math.min(Math.max(+week || AW.lastWeek, 1), AW.lastWeek);
    const plan = D.plans.find((p) => p.week === w);
    const by = (r) => plan.rows.filter((x) => x.route === r);
    const share = (r, colour) => by(r).length ? `<span style="flex:${by(r).length};background:${colour}" title="${D.meta.routes[r]}: ${by(r).length}"></span>` : "";
    const found = plan.rows.filter((r) => r.outcome !== "no_problem").length;
    return `
    <div class="head"><div>
      <div class="kicker">خطة المراجعة الأسبوعية · ${D.meta.slots} خانة</div>
      <h1>الأسبوع ${w} · ${AW.weekRange(plan.end)}</h1>
      <p class="lede">من ${AW.count(plan.files, AW.W.file)} وصلت هذا الأسبوع، اخترنا ${plan.rows.length} للمراجعة. وجد المراجعون (محاكاة) مشكلة في ${found} منها.</p></div>
      <div class="row no-print">
        <a class="icon-btn" href="#/plan/${w - 1}" aria-label="الأسبوع السابق" ${w <= 1 ? 'style="visibility:hidden"' : ""}>${AW.icon("back")}</a>
        <select data-week aria-label="اختر الأسبوع">${D.plans.map((p) => `<option value="${p.week}" ${p.week === w ? "selected" : ""}>الأسبوع ${p.week} · ${AW.date(p.end)}</option>`).join("")}</select>
        <a class="icon-btn" href="#/plan/${w + 1}" aria-label="الأسبوع التالي" ${w >= AW.lastWeek ? 'style="visibility:hidden"' : ""}>${AW.icon("next")}</a>
        <button class="btn ghost" type="button" data-action="csv" data-week="${w}">${AW.icon("download", 16)} CSV</button>
      </div>
    </div>
    <div class="grid-3">
      <div class="card stack" style="gap:6px">${AW.routeTag("ranked")}<div class="num" style="font-size:30px">${by("ranked").length}</div><p class="small muted">الملفات صاحبة أكثر النقاط من آخر ثمانية أسابيع ولم تُراجَع بعد. الأوزان يتفق عليها البنك.</p></div>
      <div class="card stack" style="gap:6px">${AW.routeTag("coverage")}<div class="num" style="font-size:30px">${by("coverage").length}</div><p class="small muted">ملف من كل منفذ لم يراجعه أحد منذ أربعة أسابيع، حتى لا يبقى منفذ بلا نظر.</p></div>
      <div class="card stack" style="gap:6px">${AW.routeTag("random")}<div class="num" style="font-size:30px">${by("random").length + by("spare").length}</div><p class="small muted">تُسحب أولًا من ملفات الأسبوع كلها، فتعطي تقديرًا منصفًا لنسبة المشكلات وتكشف ما يفوته الترتيب.${by("spare").length ? ` منها ${by("spare").length} خانات إضافية لم تكفها الملفات المرتّبة.` : ""}</p></div>
    </div>
    <div style="display:flex;height:8px;border-radius:4px;overflow:hidden;gap:2px" aria-hidden="true">${share("ranked", "#4F8CFF")}${share("coverage", "#A78BFA")}${share("random", "#5B6B8C")}${share("spare", "#34405A")}</div>
    <div class="card flush scroll-x"><table><thead>${planHead}</thead><tbody>${planRows(plan.rows)}</tbody></table></div>`;
  };

  V.missing = (what) => `<div class="head"><div><div class="kicker">غير موجود</div><h1>لم نجد ${what}</h1><p class="lede">تأكد من الرقم، أو ابدأ من <a href="#/" style="color:var(--teal)">النظرة العامة</a>.</p></div></div>`;
})();
