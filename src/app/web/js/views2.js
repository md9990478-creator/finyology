/* Screens: follow-up cases, one case, the quarterly report (clause 9), the audit trail. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const statusTag = (s) => `<span class="tag ${s === "closed" ? "plain" : s === "second_review" ? "amber" : "risk"}">${AW.STATUS[s]}</span>`;

  V.cases = (q) => {
    const action = q.get("action") || "";
    const all = AW.allCases();
    const list = all.filter((c) => !action || (action === "recurring" ? (c.recheckResult || {}).status === "recurring" : c.action === action))
      .sort((a, b) => b.opened.localeCompare(a.opened));
    const lane = (s, limit) => {
      const items = list.filter((c) => c.status === s);
      return `<div class="lane"><div class="lane-head"><h3>${AW.STATUS[s]}</h3><span class="num muted">${items.length}</span></div>
        ${items.slice(0, limit).map((c) => `<a class="case" href="#/case/${c.id}">
          <div class="spread"><span class="id">${c.id}</span><span class="row" style="gap:6px">${AW.recheckTag(c)}${AW.outcomeTag(c.outcome)}</span></div>
          <div class="small">${esc(AW.ACTIONS[c.action])}</div>
          <div class="spread small muted"><span>${AW.id(c.file)} · ${AW.id(c.agent)}</span><span>${AW.date(c.opened)}</span></div></a>`).join("")}
        ${items.length > limit ? `<p class="small muted">و${AW.count(items.length - limit, AW.W.case)} أخرى</p>` : ""}</div>`;
    };
    const count = (s) => all.filter((c) => c.status === s).length;
    const link = (v) => "#/cases" + (v ? "?action=" + v : "");
    return `
    <div class="head"><div>
      <div class="kicker">المتابعة · بند 7-11</div>
      <h1>من المراجعة إلى الإجراء</h1>
      <p class="lede">كل مشكلة يجدها المراجع تفتح حالة متابعة. التصعيد لا يُغلق إلا بموافقة مراجع ثانٍ.</p></div></div>
    <section class="figures">
      ${AW.figure("حالات مفتوحة", count("open"), "تنتظر إجراء أو إعادة فحص")}
      ${AW.figure("بانتظار المراجع الثاني", count("second_review"), "تصعيد يحتاج اعتمادًا ثانيًا")}
      ${AW.figure("حالات مغلقة", count("closed"), "أُغلقت بعد إعادة الفحص")}
      ${AW.figure("تكررت بعد الإجراء", all.filter((c) => (c.recheckResult || {}).status === "recurring").length, "المخالفة رجعت أعلى من المماثلين (بند 7-11)")}
    </section>
    <div class="row">
      <div class="seg" role="group" aria-label="نوع الإجراء">${[["", "كل الإجراءات"], ["coaching", "توجيه"], ["correction", "تصحيح"], ["escalation", "تصعيد"], ["recurring", "تكررت بعد الإجراء"]]
        .map(([v, t]) => `<a href="${link(v)}" class="${v === action ? "on" : ""}">${t}</a>`).join("")}</div>
      <span class="small muted" style="margin-right:auto">الحالات مبنية على قرارات مراجعين محاكاة. ما تفعله هنا يُحفظ في هذا المتصفح فقط.</span>
    </div>
    <div class="board">${lane("open", 12)}${lane("second_review", 12)}${lane("closed", 8)}</div>`;
  };

  V.case = (id) => {
    const c = AW.allCases().find((x) => x.id === id);
    if (!c) return V.missing("الحالة");
    const f = D.files[c.file], a = AW.agents[c.agent];
    const h = c.history || [];
    const steps = [
      c.simulated === false
        ? { done: true, t: `فتحتها يدويًا من صفحة الملف (${AW.date(c.opened)})`, s: "أنت، في هذه الجلسة" }
        : { done: true, t: `فُتحت الحالة من مراجعة الأسبوع (${AW.date(c.opened)})`, s: `${AW.outcomeTag(c.outcome)} · مراجِع (محاكاة)` },
      { done: true, t: `الإجراء: ${esc(AW.ACTIONS[c.action])}`, s: c.action === "escalation" ? "التصعيد قد ينتهي بإجراء ضد الوكيل، فلا يُعتمد إلا بمراجع ثانٍ" : "إجراء تصحيحي، لا يمس عقد الوكيل" },
      ...h.map((x) => ({ done: true, t: esc(x.text), s: `${esc(x.who)} · ${AW.date(x.at)}` })),
      c.status === "closed" ? { done: true, t: "أُغلقت الحالة", s: c.closedBy ? `اعتمدها ${esc(c.closedBy)}` : (c.recheckResult || {}).status === "stopped" ? "بعد إعادة الفحص: رجعت المخالفة لمستوى المماثلين" : `بعد إعادة الفحص في ${AW.date(c.recheck)}` }
        : c.status === "second_review" ? { wait: true, t: "بانتظار اعتماد المراجع الثاني", s: "لا يُعتمد التصعيد بقرار شخص واحد" }
        : (c.recheckResult || {}).status === "recurring" ? { wait: true, t: "إعادة الفحص: المخالفة تكررت بعد الإجراء", s: "يُقترح التصعيد (بند 7-11)" }
        : { wait: true, t: `إعادة الفحص في ${AW.date(c.recheck)}`, s: "تفحص المنصة ملفات الوكيل الجديدة لتتأكد أن المخالفة لم تتكرر" },
    ];
    const controls = c.status === "closed" ? "" : c.status === "second_review" ? `
      <div class="card stack"><h3>اعتماد المراجع الثاني</h3>
        <label class="small">اسم المراجع الثاني <input id="second-name" style="width:100%;font:inherit;border:1px solid var(--rule);border-radius:6px;padding:8px;background:var(--sheet)" placeholder="مثال: مراجِع 2"></label>
        <div class="row"><button class="btn" type="button" data-action="approve" data-case="${c.id}">${AW.icon("check", 16)} اعتماد وإغلاق</button>
        <button class="btn ghost" type="button" data-action="return" data-case="${c.id}">إعادة إلى المراجع الأول</button></div>
        <p class="small muted">يجب أن يختلف عن المراجع الأول (${esc(c.firstReviewer || "مراجِع 1")}).</p></div>` : `
      <div class="card stack"><h3>قرار المراجع الأول</h3>
        <label class="small">الإجراء <select id="case-action" style="width:100%">${Object.entries(AW.ACTIONS).map(([k, v]) => `<option value="${k}" ${k === c.action ? "selected" : ""}>${v}</option>`).join("")}</select></label>
        <div class="row"><button class="btn" type="button" data-action="decide" data-case="${c.id}">حفظ القرار</button>
        <button class="btn ghost" type="button" data-action="close-case" data-case="${c.id}">إغلاق بعد إعادة الفحص</button></div>
        <p class="small muted">اختيار «تصعيد» يرسل الحالة إلى مراجع ثانٍ بدل إغلاقها.</p></div>`;
    return `
    <div class="crumbs"><a href="#/cases">الحالات</a><span>‹</span><span class="id">${c.id}</span></div>
    <div class="head"><div><div class="kicker">حالة متابعة ${c.simulated ? "· مبنية على قرار محاكاة" : "· فُتحت في هذه الجلسة"}</div>
      <h1>${esc(AW.ACTIONS[c.action])}</h1>
      <p class="lede">الملف ${AW.fileLink(c.file)} لدى الوكيل ${AW.agentLink(c.agent)} (${esc(a.group)}). ${f && f.alerts[0] ? "السبب: " + esc(f.alerts[0].title) + "." : ""}</p></div>${statusTag(c.status)}</div>
    <div class="cols">
      <section class="col-main"><div class="card"><h3>المسار</h3><div class="timeline" style="margin-top:12px">
        ${steps.map((s) => `<div class="tl ${s.done ? "done" : s.wait ? "wait" : ""}"><div>${s.t}</div><div class="small muted">${s.s}</div></div>`).join("")}</div></div>
        ${AW.recheckCard(c)}
        ${f ? `<div class="card"><h3>أسباب الملف</h3>${f.alerts.map((x) => `<div class="alert"><div class="score ${AW.ptsClass(x.points)}">${x.points}</div><div class="stack" style="gap:2px"><div class="title">${esc(x.title)}</div><div class="detail">${AW.linkIds(esc(x.detail))}</div></div><div>${AW.clauses(x.clause)}</div></div>`).join("") || '<p class="muted small">لا تنبيهات: وصل الملف عبر التغطية أو الاختيار العشوائي.</p>'}</div>` : ""}
      </section>
      <aside class="col-side">${controls}
        <div class="card"><h3>البيانات</h3><dl class="facts"><dt>فُتحت</dt><dd>${AW.date(c.opened)}</dd><dt>إعادة الفحص</dt><dd>${AW.date(c.recheck)}</dd>
          <dt>نتيجة المراجعة</dt><dd>${AW.outcomeTag(c.outcome)}</dd><dt>المسؤول</dt><dd>${esc(c.owner || "فريق الالتزام")}</dd></dl></div>
      </aside>
    </div>`;
  };

  V.report = (q) => {
    const qi = Math.min(+(q.get("q") || D.quarters.length) - 1, D.quarters.length - 1);
    const Q = D.quarters[qi], items = D.reportItems;
    const bars = (obj, limit = 12) => {
      const e = Object.entries(obj).slice(0, limit), max = Math.max(...e.map(([, v]) => v), 1);
      return `<div class="bars">${e.map(([k, v]) => `<div class="bar-row"><span>${esc(k)}</span><div class="b"><span style="width:${(v / max) * 100}%"></span></div><span class="num">${AW.n(v)}</span></div>`).join("")}</div>`;
    };
    const item = (no, body) => `<div class="report-item"><div class="no">${no}</div><div><blockquote>${esc(items[no])}</blockquote>${body}</div></div>`;
    const na = (why) => `<p class="missing">غير متوفر في البيانات الاصطناعية: ${why}. يُستكمل من بيانات البنك.</p>`;
    return `
    <div class="head no-print"><div><div class="kicker">التقرير الربع سنوي · بند 9</div><h1>مسودة تقرير الوكلاء المصرفيين</h1>
      <p class="lede">مسودة التقرير الذي يرسله البنك كل ثلاثة أشهر للبنك المركزي (بند 9). يملؤها النظام، ويراجعها فريق الالتزام.</p></div>
      <div class="row"><div class="seg">${D.quarters.map((x, i) => `<a href="#/report?q=${i + 1}" class="${i === qi ? "on" : ""}">${esc(x.name)}</a>`).join("")}</div>
      <button class="btn ghost" type="button" data-action="print">${AW.icon("print", 16)} طباعة أو PDF</button></div></div>
    <article class="report">
      <header class="spread" style="align-items:flex-start;border-bottom:1px solid var(--rule);padding-bottom:16px">
        <div class="stack" style="gap:4px"><div class="kicker">مسودة · بيانات اصطناعية · لا تُرسل</div><h2 style="font-size:26px">تقرير الوكلاء المصرفيين · ${esc(Q.name)}</h2>
          <div class="small muted">الفترة من ${AW.date(Q.start)} إلى ${AW.date(Q.end)} · أعدّه نظام رقيب الوكلاء في ${AW.date(D.meta.dataDate)}</div></div>
        <div class="stack small" style="text-align:left;gap:2px"><span>بند ${AW.clauses("9")}</span></div>
      </header>
      ${item("9-1", `<p><span class="num" style="font-size:22px">${Q.agents}</span> ${AW.noun(Q.agents, AW.W.agent)} عملوا في الربع، من ${D.meta.agents} متعاقدًا معهم، عبر ${AW.count(Q.outlets, AW.W.outlet)}. التوزيع الجغرافي للملفات:</p><div style="margin-top:10px">${bars(Q.byGov)}</div>`)}
      ${item("9-2", `<p class="small muted" style="margin-bottom:10px">البيانات الاصطناعية فيها ملفات العملاء لا المعاملات، فالأرقام هنا عدد الملفات.</p>
        <div class="grid-2"><div><h3>بحسب الخدمة</h3>${bars(Q.byProduct)}</div><div><h3>بحسب النوع</h3>${bars(Q.byGender)}<h3 style="margin-top:14px">بحسب الشريحة العمرية</h3>${bars(Q.byAge)}</div></div>
        <h3 style="margin-top:14px">أعلى الوكلاء ملفاتٍ</h3>${bars(Q.byAgent, 8)}<p class="small muted">الجدول الكامل لكل وكيل يُرفق بالتقرير.</p>`)}
      ${item("9-3", `<p><span class="num" style="font-size:22px">${Q.complaints}</span> ${AW.noun(Q.complaints, AW.W.complaint)} في الربع.</p><div style="margin-top:10px">${bars(Q.complaintTypes)}</div>${na("موقف التعامل مع كل شكوى")}`)}
      ${item("9-4", `<p><span class="num" style="font-size:22px">${Q.outlets}</span> ${AW.noun(Q.outlets, AW.W.outlet)} قدّمت ملفات في الربع.</p>${na("العناوين وأرقام الهواتف")}`)}
      ${item("9-5", na("المنافذ التي أُغلقت"))}
      ${item("9-6", na("أيام التوقف ومدة توقف الأنظمة"))}
      ${item("9-7", `<p><span class="num" style="font-size:22px">${Q.fraud}</span> ${AW.noun(Q.fraud, AW.W.file)} فُتحت في الربع ثبت لاحقًا أنها حسابات احتيال، لدى الوكلاء: ${Q.fraudAgents.map(AW.agentLink).join("، ") || "—"}.</p>
        <p class="small" style="margin-top:6px">الإجراءات: ${Q.fraudSuspected} حالة اشتباه احتيال صُعّدت من المراجعات.</p>`)}
      <div class="report-item" style="border-top:1px solid var(--rule)"><div class="no" style="color:var(--teal)">ملحق</div><div>
        <h3>جودة إجراءات اعرف عميلك لدى الوكلاء (بنود 7-3، 7-7، 7-11)</h3>
        <p class="small muted" style="margin:4px 0 12px">ليس من بنود الحد الأدنى، ويقترحه النظام لإظهار المتابعة.</p>
        <div class="grid-3" style="margin-bottom:14px"><div><div class="num" style="font-size:26px">${Q.reviews}</div><div class="small muted">${AW.noun(Q.reviews, AW.W.file)} روجعت</div></div>
          <div><div class="num" style="font-size:26px">${Q.problemsFound}</div><div class="small muted">مشكلة وجدها المراجعون (محاكاة)</div></div>
          <div><div class="num" style="font-size:26px">${AW.n(Q.files)}</div><div class="small muted">${AW.noun(Q.files, AW.W.file)} في الربع</div></div></div>
        <h3>التنبيهات بحسب نوعها</h3>${bars(Q.alerts)}</div></div>
    </article>`;
  };

  V.audit = (q) => {
    const kind = q.get("kind") || "";
    const local = AW.store.state.events;
    const all = local.concat(D.events);
    const list = all.filter((e) => !kind || e.kind === kind);
    const n = +(q.get("n") || 120);
    const KIND = { rules: "الفحوص", plan: "خطة المراجعة", review: "قرار مراجعة", session: "هذه الجلسة" };
    const link = (v) => "#/audit" + (v ? "?kind=" + v : "");
    return `
    <div class="head"><div><div class="kicker">سجل التدقيق</div><h1>كل ما فعله النظام ومن راجعه</h1>
      <p class="lede">كل ما فعله النظام والمراجعون، بالوقت والاسم. لا يُمسح منه شيء.</p></div>
</div>
    <div class="row"><div class="seg">${[["", "الكل"], ["session", "هذه الجلسة"], ["review", "قرارات المراجعة"], ["plan", "الخطط"], ["rules", "الفحوص"]]
      .map(([v, t]) => `<a href="${link(v)}" class="${v === kind ? "on" : ""}">${t}</a>`).join("")}</div>
      <span class="small muted" style="margin-right:auto">${AW.count(list.length, AW.W.event)}</span></div>
    <div class="card">${list.slice(0, n).map((e) => `<div class="event"><span class="num small muted ltr" style="text-align:right">${esc(e.at)}</span><span class="small">${esc(e.who)}<br><span class="muted">${KIND[e.kind] || ""}</span></span>
      <span>${e.file ? esc(e.text).replace(e.file, `<a class="id" href="#/file/${e.file}">${e.file}</a>`) : esc(e.text)}</span></div>`).join("") || '<p class="muted">لا أحداث.</p>'}
      ${list.length > n ? `<p style="margin-top:12px"><a class="more" style="color:var(--teal)" href="#/audit?${new URLSearchParams({ ...(kind ? { kind } : {}), n: n + 200 })}">عرض المزيد</a></p>` : ""}</div>`;
  };
})();
