/* Governance screens. 06: the checks and their weights (decision 8: a model learns from the auditors'
   decisions and advises; the compliance team proposes, its head approves; the model never changes the points
   or ranks the files by itself). 07: the draft quarterly report for the CBE (clause 9). 08: the audit trail. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  AW._draft = AW._draft || {};
  const ADVICE = {
    "confirmed by the auditors": ["ok", "أكّده المراجعون"],
    "mostly not confirmed: consider fewer points": ["risk", "نادرًا ما يتأكد: قلّل نقاطه"],
    "mixed: keep and watch": ["amber", "نتائج مختلطة: راقبه"],
  };
  const advice = (a) => ADVICE[a] || ["plain", "مراجعات قليلة (أقل من 30)"];

  V.checks = () => {
    const props = AW.store.state.proposals || {};
    const ev = D.meta.evaluation || {};
    const pending = Object.entries(props).filter(([, p]) => p.status === "pending");
    const rows = D.checks.map((c) => {
      const [cls, label] = advice(c.advice);
      const p = props[c.code], draft = AW._draft[c.code];
      const shown = draft ?? (p ? p.to : c.points);
      const bar = c.confirmed == null ? '<span class="muted">—</span>'
        : `<div class="bar-row" style="grid-template-columns:1fr 46px;gap:8px"><div class="b"><span style="width:${c.confirmed * 100}%;background:${c.confirmed >= 0.8 ? "var(--ok)" : c.confirmed >= 0.5 ? "var(--amber-2)" : "var(--risk)"}"></span></div><span class="v small">${Math.round(c.confirmed * 100)}%</span></div>`;
      const state = p && p.status === "pending" ? '<span class="tag amber">بانتظار الاعتماد</span>' : p && p.status === "approved" ? '<span class="tag ok">اعتُمد</span>' : "";
      return `<tr>
        <td><div style="font-weight:600;line-height:1.5">${esc(c.title)}</div><div class="tiny muted">${c.known === "later" ? "يُعرف بعد مرور 30 يوم عمل" : "يُعرف عند تقديم الملف"}</div></td>
        <td>${AW.clauses(c.clause)}</td><td>${AW.pts(c.points)}</td><td class="num">${c.reviewed}</td>
        <td style="min-width:150px">${bar}</td>
        <td class="num muted">${c.weight == null || !c.reviewed ? "—" : c.weight.toFixed(2)}</td>
        <td><span class="tag ${cls}">${label}</span></td>
        <td class="no-print"><div class="stepper">
          <button class="icon-btn sm" type="button" data-action="pt" data-code="${c.code}" data-step="-1" aria-label="تقليل نقاط ${esc(c.title)}">−</button>
          ${AW.pts(shown) === '<span class="muted">—</span>' ? '<span class="pts">0</span>' : AW.pts(shown)}
          <button class="icon-btn sm" type="button" data-action="pt" data-code="${c.code}" data-step="1" aria-label="زيادة نقاط ${esc(c.title)}">+</button>
          ${draft != null && draft !== c.points ? `<button class="btn sm" type="button" data-action="propose" data-code="${c.code}">اقترح</button>` : state}
        </div></td></tr>`;
    }).join("");
    const mr = ev.modelRanking || [];
    return `
    ${AW.ph({ sec: "06", kicker: "الحوكمة · القرار 8", title: "الفحوص وأوزانها",
      lede: "كل فحص مربوط ببند. نقاطه يحددها فريق الالتزام. الموديل يتعلّم من قرارات المراجعين <span class=\"hl\">وينصح فقط</span>، والإنسان يقرر." })}
    <section class="flow">
      <div><span class="step-no">1</span><h3>المراجعون يقررون</h3><p class="small soft">${AW.count(D.meta.reviews, AW.W.review)} على ${AW.count(D.plans.length, AW.W.week)}: في كل ملف، هل وجد المراجع مشكلة فعلًا؟ <span class="muted">(قرارات محاكاة)</span></p></div>
      <div><span class="step-no">2</span><h3>الموديل يتعلّم</h3><p class="small soft">انحدار لوجستي (logistic regression) يقيس: لما يظهر هذا الفحص في ملف، كم مرة يؤكد المراجع المشكلة؟ ولا ينصح في فحص له أقل من 30 مراجعة.</p></div>
      <div><span class="step-no">3</span><h3>الإنسان يقرر</h3><p class="small soft">فريق الالتزام يقترح تعديل النقاط، ومدير الالتزام يعتمده، ويُطبَّق في التشغيل الأسبوعي التالي. الموديل لا يغيّر شيئًا وحده.</p></div>
    </section>
    ${pending.length ? AW.panel("اقتراحات بانتظار اعتماد مدير الالتزام", pending.map(([code, p]) => `<div class="spread" style="padding:6px 0;border-bottom:1px dashed var(--rule-2)">
        <span>«${esc(AW.checks[code].title)}»: من ${AW.pts(p.from)} إلى ${AW.pts(p.to)}</span>
        <span class="row" style="gap:8px"><button class="btn sm" type="button" data-action="approve-pt" data-code="${code}">${AW.icon("check", 15)} اعتماد</button><button class="btn ghost sm" type="button" data-action="reject-pt" data-code="${code}">رفض</button></span></div>`).join(""), { cls: "tint-amber" }) : ""}
    ${AW.panel("", `<div class="scroll-x"><table>
      <thead><tr><th>الفحص</th><th>البند</th><th>النقاط</th><th>ملفات روجعت</th><th>أكّدها المراجعون</th><th>وزن الموديل</th><th>نصيحة الموديل</th><th class="no-print">اقتراح تعديل</th></tr></thead>
      <tbody>${rows}</tbody></table></div>`,
      { flush: true, foot: "«وزن الموديل»: كلما كبر، زاد ارتباط الفحص بتأكيد المراجعين، مع حساب الفحوص التي تظهر معًا. على هذه البيانات الاصطناعية يؤكد المراجعون كل فحص له مراجعات كافية، كما هو متوقع؛ على بيانات البنك يظهر هنا الفحص الضعيف." })}
    ${mr.length ? AW.panel("لماذا لا يرتّب الموديل الملفات وحده؟", `
      <p class="soft">جرّبنا أن يرتّب الموديل الملفات بدل النقاط: وجد العدد نفسه من المشكلات (338)، لكنه <span class="hl red">أهمل المشكلات النادرة الخطيرة</span> لأنه رآها قليلًا. النسبة: كم من ملفات كل مشكلة وصل إلى المراجعة.</p>
      <div class="legend"><span><i style="background:var(--navy-2)"></i>بالنقاط (المنصة)</span><span><i style="background:var(--risk)"></i>الموديل وحده</span></div>
      <div class="stack" style="gap:12px">${mr.map((r, i) => `
        <div class="bar-row" style="grid-template-columns:210px 1fr 110px"><span>${esc(r.scenario)}</span>
          <div class="stack" style="gap:3px"><div class="b"><span style="width:${r.points * 100}%;background:var(--navy-2);animation-delay:${i * 60}ms"></span></div><div class="b"><span style="width:${r.model * 100}%;background:var(--risk);animation-delay:${i * 60 + 30}ms"></span></div></div>
          <span class="v small"><span style="color:var(--navy-2)">${Math.round(r.points * 100)}%</span> · <span style="color:var(--risk)">${Math.round(r.model * 100)}%</span></span></div>`).join("")}</div>`,
      { aside: '<span class="tag plain">اختبار على سيناريوهات مزروعة</span>' }) : ""}`;
  };

  V.report = (q) => {
    const qi = Math.min(+(q.get("q") || D.quarters.length) - 1, D.quarters.length - 1);
    const Q = D.quarters[qi], items = D.reportItems;
    const bars = (obj, limit = 12) => {
      const e = Object.entries(obj).slice(0, limit), max = Math.max(...e.map(([, v]) => v), 1);
      return `<div class="bars">${e.map(([k, v]) => `<div class="bar-row"><span>${esc(k)}</span><div class="b"><span style="width:${(v / max) * 100}%"></span></div><span class="v">${AW.n(v)}</span></div>`).join("")}</div>`;
    };
    const item = (no, body) => `<div class="report-item"><div class="no">${no}</div><div><blockquote>${esc(items[no])}</blockquote>${body}</div></div>`;
    const na = (why) => `<p class="missing">غير متوفر في البيانات الاصطناعية: ${why}. يُستكمل من بيانات البنك.</p>`;
    return `
    <div class="no-print">${AW.ph({ sec: "07", kicker: "التقرير الربع سنوي · بند 9", title: "مسودة تقرير الوكلاء المصرفيين",
      lede: "مسودة التقرير الذي يرسله البنك كل ثلاثة أشهر للبنك المركزي (بند 9). يملؤها النظام من بياناته، ويراجعها فريق الالتزام قبل الإرسال.",
      aside: `<div class="seg">${D.quarters.map((x, i) => `<a href="#/report?q=${i + 1}" class="${i === qi ? "on" : ""}">${esc(x.name)}</a>`).join("")}</div>
        <button class="btn ghost" type="button" data-action="print">${AW.icon("print", 16)} طباعة أو PDF</button>` })}</div>
    <div class="report-wrap"><article class="report">
      ${AW.stamp("مسودة", "", "لا تُرسل")}
      <header class="report-head"><span class="small" style="color:var(--risk);font-weight:600">بيانات اصطناعية · عرض تجريبي</span>
        <h2>تقرير الوكلاء المصرفيين · ${esc(Q.name)}</h2>
        <div class="small muted">الفترة من ${AW.date(Q.start)} إلى ${AW.date(Q.end)} · أعدّه نظام رقيب الوكلاء في ${AW.date(D.meta.dataDate)} · ${AW.clauses("9")}</div></header>
      ${item("9-1", `<p><span class="big">${Q.agents}</span> ${AW.noun(Q.agents, AW.W.agent)} عملوا في الربع، من ${D.meta.agents} متعاقدًا معهم، عبر ${AW.count(Q.outlets, AW.W.outlet)}. التوزيع الجغرافي للملفات:</p><div style="margin-top:12px">${bars(Q.byGov)}</div>`)}
      ${item("9-2", `<p class="small muted" style="margin-bottom:10px">البيانات الاصطناعية فيها ملفات العملاء لا المعاملات، فالأرقام هنا عدد الملفات.</p>
        <div class="grid g2"><div class="stack"><h4>بحسب الخدمة</h4>${bars(Q.byProduct)}</div><div class="stack"><h4>بحسب النوع</h4>${bars(Q.byGender)}<h4 style="margin-top:8px">بحسب الشريحة العمرية</h4>${bars(Q.byAge)}</div></div>
        <h4 style="margin:16px 0 8px">أعلى الوكلاء ملفاتٍ</h4>${bars(Q.byAgent, 8)}<p class="tiny muted" style="margin-top:6px">الجدول الكامل لكل وكيل يُرفق بالتقرير.</p>`)}
      ${item("9-3", `<p><span class="big">${Q.complaints}</span> ${AW.noun(Q.complaints, AW.W.complaint)} في الربع.</p><div style="margin-top:12px">${bars(Q.complaintTypes)}</div>${na("موقف التعامل مع كل شكوى")}`)}
      ${item("9-4", `<p><span class="big">${Q.outlets}</span> ${AW.noun(Q.outlets, AW.W.outlet)} قدّمت ملفات في الربع.</p>${na("العناوين وأرقام الهواتف")}`)}
      ${item("9-5", na("المنافذ التي أُغلقت"))}
      ${item("9-6", na("أيام التوقف ومدة توقف الأنظمة"))}
      ${item("9-7", `<p><span class="big" style="color:var(--risk)">${Q.fraud}</span> ${AW.noun(Q.fraud, AW.W.file)} فُتحت في الربع ثبت لاحقًا أنها حسابات احتيال، لدى الوكلاء: ${Q.fraudAgents.map(AW.agentLink).join("، ") || "—"}.</p>
        <p class="small" style="margin-top:6px">الإجراءات: ${Q.fraudSuspected} حالة اشتباه احتيال صُعّدت من المراجعات.</p>`)}
      <div class="report-item" style="border-top:1.5px solid var(--ink);margin-top:6px"><div class="no" style="color:var(--ok);font-size:15px">ملحق</div><div class="stack">
        <h3>جودة إجراءات «اعرف عميلك» لدى الوكلاء ${AW.clauses("7-3, 7-7, 7-11")}</h3>
        <p class="small muted">ليس من بنود الحد الأدنى، ويقترحه النظام لإظهار المتابعة.</p>
        <div class="grid g3" style="gap:0;border-block:1px solid var(--rule-2);padding:10px 0">
          <div><div class="big">${Q.reviews}</div><div class="small muted">${AW.noun(Q.reviews, AW.W.file)} روجعت</div></div>
          <div style="border-inline-start:1px solid var(--rule-2);padding-inline-start:14px"><div class="big">${Q.problemsFound}</div><div class="small muted">مشكلة وجدها المراجعون (محاكاة)</div></div>
          <div style="border-inline-start:1px solid var(--rule-2);padding-inline-start:14px"><div class="big">${AW.n(Q.files)}</div><div class="small muted">${AW.noun(Q.files, AW.W.file)} في الربع</div></div></div>
        <h4>التنبيهات بحسب نوعها</h4>${bars(Q.alerts)}</div></div>
    </article></div>`;
  };

  V.audit = (q) => {
    const kind = q.get("kind") || "";
    const all = AW.store.state.events.concat(D.events);
    const list = all.filter((e) => !kind || e.kind === kind);
    const n = +(q.get("n") || 120);
    const KIND = { rules: "الفحوص", plan: "خطة المراجعة", review: "قرار مراجعة", session: "هذه الجلسة" };
    const link = (v) => "#/audit" + (v ? "?kind=" + v : "");
    let day = "";
    const rows = list.slice(0, n).map((e) => {
      const d = String(e.at).slice(0, 10), head = d !== day ? `<div class="day-head">${AW.date(d)}</div>` : "";
      day = d;
      return `${head}<div class="event ${e.kind === "session" ? "session" : ""}"><span class="at">${esc(String(e.at).slice(11) || e.at)}</span>
        <span class="who">${esc(e.who)}<span class="kind">${KIND[e.kind] || ""}</span></span>
        <span>${e.file ? esc(e.text).replace(e.file, `<a class="id" href="#/file/${e.file}">${e.file}</a>`) : AW.linkIds(esc(e.text))}</span></div>`;
    }).join("");
    return `
    ${AW.ph({ sec: "08", kicker: "سجل التدقيق", title: "كل ما فعله النظام، ومن راجعه",
      lede: "كل تشغيل للفحوص، وكل خطة، وكل قرار مراجعة، بالوقت والاسم. يُضاف إليه ولا يُمسح منه شيء. ما تفعله في هذه الجلسة يظهر مظلّلًا." })}
    <div class="spread"><div class="seg">${[["", "الكل"], ["session", "هذه الجلسة"], ["review", "قرارات المراجعة"], ["plan", "الخطط"], ["rules", "الفحوص"]]
      .map(([v, t]) => `<a href="${link(v)}" class="${v === kind ? "on" : ""}">${t}</a>`).join("")}</div>
      <span class="small muted">${AW.count(list.length, AW.W.event)}</span></div>
    ${AW.panel("", `<div class="events">${rows || '<p class="muted" style="padding:24px">لا أحداث.</p>'}</div>`,
      { flush: true, foot: list.length > n ? `<a class="more" href="#/audit?${new URLSearchParams({ ...(kind ? { kind } : {}), n: n + 200 })}">عرض المزيد</a>` : "" })}`;
  };
})();
